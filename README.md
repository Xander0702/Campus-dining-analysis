# Campus Dining Analysis

**Where do campus dining lines back up, why, and what should change?**
An end-to-end analytics project: messy data → Python cleaning → SQL analysis → a 4-page Power BI dashboard → recommendations.

> **Note:** This project uses a **simulated** Fall 2025 campus dining dataset that models realistic traffic, wait-time, survey, and food-waste patterns. It contains no real student or university data.

![Traffic overview](images/page1_traffic.png)

---

## Key findings

- **71%** of all dining traffic falls in two rush windows (11 AM–2 PM and 5–8 PM). The peak is **12 PM**.
- The **Campus Center Food Court** is the bottleneck. Its average wait is **8.5 min**, rising to **13.0 min at noon**, and it has the lowest satisfaction score (**2.67 / 5**).
- Students who usually eat at peak times rate wait times **2.06 / 5**, compared with **3.23** for off-peak diners. **Long lines** are the top complaint (**34%**).
- **14.2%** of prepared food is wasted. **Soups (22.7%)** and the **salad bar (19.2%)** are the worst, and weekend waste runs higher (**16.7%** vs **13.4%** on weekdays).
- **63%** of surveyed students would use a live crowd tracker.

## Recommendations

1. **Add 1–2 Food Court staff from 11:30 AM to 1:30 PM** to cut the longest waits on campus.
2. **Launch a live crowd tracker** on the dining website to spread demand away from the 12 PM and 6 PM peaks.
3. **Cut soup and salad bar batch sizes**, especially on weekends.
4. **Promote Grab & Go at lunch.** It has the shortest wait (2.3 min) and can absorb Food Court overflow.

---

## Data

| File | Rows | What it contains |
|---|---|---|
| `swipes` | 176,110 (cleaned) | Every dining transaction: time, location, meal period, payment type, estimated wait |
| `students` | 1,800 | Class year, resident or commuter, meal plan |
| `survey_responses` | 420 | Ratings (1–5) for satisfaction, wait time, food quality, and value, plus top complaint |
| `food_waste_log` | 2,264 (cleaned) | Daily pounds prepared and wasted by food category |

Column definitions are in [`data/raw/README.md`](data/raw/README.md).

## Process

**1. Cleaning (Python, Pandas)**: [`scripts/clean_dining.py`](scripts/clean_dining.py) · [`cleaning_log.md`](data/clean/cleaning_log.md)
- Removed **1,067** duplicate transactions
- Standardized **2,646** inconsistently capitalized location names
- Dropped **1,771** rows with no location
- Blanked **40** impossible wait times (999 min). The rows stay in traffic counts but are left out of wait averages.
- Added analysis columns: `hour`, `weekday`, `is_weekend`, `week_of_semester`, `waste_pct`, `peak_hour_diner`

**2. Analysis (SQL)**: peak hours and days, wait time by location and hour, usage by meal plan (JOIN), waste rate by category, and survey ratings for peak vs. off-peak diners.

**3. Dashboard (Power BI)**: 4 pages built on a star-schema model with a date table and **25 DAX measures**, with synced slicers, cross-filtering, and page navigation.

| Page | What it shows |
|---|---|
| Traffic overview | Weekday × hour heatmap, hourly traffic by location, location share, semester trend |
| Wait times | Wait by location and hour, wait heatmap, share of waits over 10 minutes |
| Students and survey | Usage by meal plan, satisfaction by location, peak vs. off-peak ratings, top complaints |
| Food waste | Waste rate by category, weekday vs. weekend waste, recommendations |

![Wait times](images/page2_wait_times.png)
![Students and survey](images/page3_survey.png)
![Food waste](images/page4_waste.png)

## Tools

Python (Pandas) · SQL (MySQL) · Power BI (DAX, Power Query) · Excel · Git/GitHub

## Repository structure

```
campus-dining-analysis/
├── data/
│   ├── raw/          # original simulated data + data dictionary
│   └── clean/        # cleaned CSVs + cleaning log
├── scripts/          # Python cleaning script
├── sql/              # SQL analysis queries
├── powerbi/          # DAX measures + report guide
├── dashboard/        # campus_dining_dashboard.pbix
├── images/           # dashboard screenshots
└── README.md
```

## How to reproduce

1. Run the cleaning script: `python scripts/clean_dining.py data/raw data/clean`
2. Load `data/clean/` into MySQL and run `sql/analysis.sql`
3. Open `dashboard/campus_dining_dashboard.pbix` in Power BI Desktop

---

**Alexander Afolabi** · [LinkedIn](https://linkedin.com/in/alexander-afolabi0702) · [GitHub](https://github.com/xander0702)
