-- Example SQL queries for the synthetic M&E programme database.

-- 1. Achievement rate by intervention area
SELECT i.intervention_area,
       SUM(r.actual) AS total_actual,
       SUM(r.target) AS total_target,
       ROUND(100.0 * SUM(r.actual) / NULLIF(SUM(r.target), 0), 2) AS achievement_rate
FROM indicator_results_clean r
JOIN indicators i ON r.indicator_id = i.indicator_id
GROUP BY i.intervention_area
ORDER BY achievement_rate DESC;

-- 2. Achievement rate by district
SELECT d.district_name,
       SUM(r.actual) AS total_actual,
       SUM(r.target) AS total_target,
       ROUND(100.0 * SUM(r.actual) / NULLIF(SUM(r.target), 0), 2) AS achievement_rate
FROM indicator_results_clean r
JOIN districts d ON r.district_id = d.district_id
GROUP BY d.district_name
ORDER BY achievement_rate DESC;

-- 3. Activity completion rate by facility
SELECT f.facility_name, d.district_name,
       COUNT(*) AS planned_activities,
       SUM(CASE WHEN a.status = 'Completed' THEN 1 ELSE 0 END) AS completed_activities,
       ROUND(100.0 * SUM(CASE WHEN a.status = 'Completed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS completion_rate
FROM activities_clean a
JOIN facilities f ON a.facility_id = f.facility_id
JOIN districts d ON f.district_id = d.district_id
GROUP BY f.facility_name, d.district_name
ORDER BY completion_rate DESC;

-- 4. Budget utilisation by programme area
SELECT intervention_area,
       SUM(approved_budget_cfa) AS approved_budget,
       SUM(actual_expenditure_cfa) AS expenditure,
       ROUND(100.0 * SUM(actual_expenditure_cfa) /
             NULLIF(SUM(approved_budget_cfa), 0), 2) AS utilisation_rate
FROM budgets_clean
GROUP BY intervention_area
ORDER BY utilisation_rate DESC;
