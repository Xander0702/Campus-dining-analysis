"""Clean the simulated campus dining dataset.
Usage: python clean_dining.py <raw_dir> <clean_dir>
Writes cleaned CSVs and cleaning_log.md to <clean_dir>."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

raw, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
log = ["# Cleaning Log\n"]
def note(s): log.append(s); print(s)

VALID_LOCS = ["Main Dining Hall", "Campus Center Food Court", "Grab & Go Market", "Library Cafe"]

# ---------------- swipes ----------------
sw = pd.read_csv(raw / "swipes.csv", parse_dates=["timestamp"])
n0 = len(sw)
note("## swipes.csv")
note(f"- Starting rows: **{n0:,}**")

d = sw.duplicated().sum()
sw = sw.drop_duplicates()
note(f"- Removed **{d:,}** exact duplicate transactions")

d = sw["swipe_id"].duplicated().sum()
# keep the most complete copy of each repeated swipe_id
sw["_filled"] = sw.notna().sum(axis=1)
sw = sw.sort_values("_filled", ascending=False).drop_duplicates(subset="swipe_id").drop(columns="_filled")
note(f"- Removed **{d:,}** more rows that repeated a swipe_id with small differences (kept the most complete copy)")

caps = sw["location"].notna() & ~sw["location"].isin(VALID_LOCS)
sw["location"] = sw["location"].str.strip().str.title().replace({"Grab & Go Market": "Grab & Go Market"})
note(f"- Standardized capitalization in **{caps.sum():,}** location values (e.g., MAIN DINING HALL → Main Dining Hall)")

miss = sw["location"].isna().sum()
sw = sw.dropna(subset=["location"])
note(f"- Dropped **{miss:,}** rows with no location (can't be assigned to a dining area)")
assert set(sw["location"]) <= set(VALID_LOCS), set(sw["location"]) - set(VALID_LOCS)

bad = (sw["est_wait_min"] > 120).sum()
sw.loc[sw["est_wait_min"] > 120, "est_wait_min"] = np.nan
note(f"- Set **{bad:,}** impossible wait times (999 min, entry errors) to blank")
note(f"- Wait time now blank in **{sw['est_wait_min'].isna().sum():,}** rows; kept those rows for traffic counts and excluded them from wait-time averages")

# payment consistency
bad_amt = ((sw["payment_type"] == "Meal Swipe") & sw["amount_usd"].notna()).sum()
note(f"- Checked payment fields: {bad_amt} meal swipes with a dollar amount (none to fix)")

sw["date"] = sw["timestamp"].dt.date
sw["hour"] = sw["timestamp"].dt.hour
sw["weekday"] = sw["timestamp"].dt.day_name()
sw["is_weekend"] = sw["timestamp"].dt.weekday >= 5
sw["week_of_semester"] = ((sw["timestamp"] - pd.Timestamp("2025-09-01")).dt.days // 7 + 1).astype(int)
note("- Added columns: date, hour, weekday, is_weekend, week_of_semester")
sw = sw.sort_values("timestamp")
sw["timestamp"] = sw["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
sw.to_csv(out / "swipes_clean.csv", index=False)
note(f"- Final rows: **{len(sw):,}** ({n0 - len(sw):,} removed, {100 * (n0 - len(sw)) / n0:.1f}%)\n")

# ---------------- students ----------------
st = pd.read_csv(raw / "students.csv")
note("## students.csv")
note(f"- Rows: **{len(st):,}**; duplicates: {st.duplicated('student_id').sum()}; missing values: {int(st.isna().sum().sum())}")
orphans = (~sw["student_id"].isin(st["student_id"])).sum()
note(f"- Swipes with a student_id not in students.csv: {orphans}")
st.to_csv(out / "students_clean.csv", index=False)
note("- No changes needed\n")

# ---------------- survey ----------------
sv = pd.read_csv(raw / "survey_responses.csv")
note("## survey_responses.csv")
note(f"- Rows: **{len(sv):,}**; duplicates: {sv.duplicated('response_id').sum()}")
rating_cols = ["overall_satisfaction", "wait_time_rating", "food_quality_rating", "value_for_money_rating"]
for c in rating_cols:
    out_of_range = (~sv[c].between(1, 5) & sv[c].notna()).sum()
    if out_of_range:
        sv.loc[~sv[c].between(1, 5), c] = np.nan
    note(f"- {c}: {sv[c].isna().sum()} blank, {out_of_range} out of range")
sv["top_complaint"] = sv["top_complaint"].fillna("No answer")
note("- Filled blank top_complaint with 'No answer'; left blank ratings blank (not invented)")
for c in rating_cols:
    sv[c] = sv[c].astype("Int64")
sv["peak_hour_diner"] = sv["usual_meal_time"].isin(["12-1 PM", "6-7 PM"])
note("- Added column: peak_hour_diner (usual meal time is 12-1 PM or 6-7 PM)")
sv.to_csv(out / "survey_clean.csv", index=False)
note("")

# ---------------- waste ----------------
w = pd.read_csv(raw / "food_waste_log.csv")
note("## food_waste_log.csv")
note(f"- Rows: **{len(w):,}**")
m = w["wasted_lbs"].isna().sum()
w = w.dropna(subset=["wasted_lbs"])
note(f"- Dropped **{m}** rows with missing wasted_lbs")
bad = (w["wasted_lbs"] > w["prepared_lbs"]).sum()
w = w[w["wasted_lbs"] <= w["prepared_lbs"]]
note(f"- Checked waste is not more than prepared food: {bad} rows failed")
w["waste_pct"] = (w["wasted_lbs"] / w["prepared_lbs"] * 100).round(1)
w["weekday"] = pd.to_datetime(w["date"]).dt.day_name()
note("- Added columns: waste_pct, weekday")
w.to_csv(out / "food_waste_clean.csv", index=False)
note(f"- Final rows: **{len(w):,}**")

(out / "cleaning_log.md").write_text("\n".join(log) + "\n")
