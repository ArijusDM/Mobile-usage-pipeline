SELECT
    sessions.usage_date,
    sites.city,
    COUNT(*) AS session_count,
    SUM(sessions.usage_mb) AS total_mb
FROM sessions
         JOIN sites ON sessions.site_id = sites.site_id
GROUP BY sessions.usage_date, sites.city
ORDER BY sessions.usage_date, sites.city;