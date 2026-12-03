-- Campus Dining Analysis: SQL queries (MySQL)
-- Tables: swipes, students, survey, waste (loaded from data/clean/)

-- 1. Peak hours by location
SELECT location, HOUR(timestamp) AS hr, COUNT(*) AS swipes
FROM swipes
GROUP BY location, hr
ORDER BY location, swipes DESC;

-- 2. Busiest days of the week
SELECT DAYNAME(timestamp) AS day, COUNT(*) AS swipes
FROM swipes
GROUP BY day
ORDER BY swipes DESC;

-- 3. Share of traffic in the two rush windows (11 AM-2 PM, 5-8 PM)
SELECT ROUND(100 * SUM(HOUR(timestamp) IN (11,12,13,17,18,19)) / COUNT(*), 1) AS rush_share_pct
FROM swipes;

-- 4. Worst wait times: location and hour
SELECT location, HOUR(timestamp) AS hr, ROUND(AVG(est_wait_min), 1) AS avg_wait
FROM swipes
WHERE est_wait_min IS NOT NULL
GROUP BY location, hr
ORDER BY avg_wait DESC
LIMIT 10;

-- 5. Average wait by location
SELECT location, ROUND(AVG(est_wait_min), 1) AS avg_wait
FROM swipes
WHERE est_wait_min IS NOT NULL
GROUP BY location
ORDER BY avg_wait DESC;

-- 6. Usage by meal plan (swipes per student per week, 16-week semester)
SELECT st.meal_plan,
       ROUND(COUNT(*) / COUNT(DISTINCT s.student_id) / 16, 1) AS swipes_per_student_week
FROM swipes s
JOIN students st ON s.student_id = st.student_id
GROUP BY st.meal_plan
ORDER BY swipes_per_student_week DESC;

-- 7. Food waste rate by category
SELECT food_category,
       ROUND(SUM(wasted_lbs) / SUM(prepared_lbs) * 100, 1) AS waste_pct
FROM waste
GROUP BY food_category
ORDER BY waste_pct DESC;

-- 8. Weekend vs weekday waste rate
SELECT CASE WHEN DAYOFWEEK(date) IN (1, 7) THEN 'Weekend' ELSE 'Weekday' END AS day_type,
       ROUND(SUM(wasted_lbs) / SUM(prepared_lbs) * 100, 1) AS waste_pct
FROM waste
GROUP BY day_type;

-- 9. Survey: do peak-hour diners rate wait times lower?
SELECT peak_hour_diner,
       ROUND(AVG(wait_time_rating), 2) AS avg_wait_rating,
       ROUND(AVG(overall_satisfaction), 2) AS avg_satisfaction,
       COUNT(*) AS responses
FROM survey
GROUP BY peak_hour_diner;

-- 10. Satisfaction by most-used location
SELECT most_used_location, ROUND(AVG(overall_satisfaction), 2) AS avg_satisfaction
FROM survey
GROUP BY most_used_location
ORDER BY avg_satisfaction;

-- 11. Top complaints
SELECT top_complaint, COUNT(*) AS responses,
       ROUND(100 * COUNT(*) / (SELECT COUNT(*) FROM survey), 1) AS pct
FROM survey
GROUP BY top_complaint
ORDER BY responses DESC;
