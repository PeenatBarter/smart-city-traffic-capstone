WITH holiday_data AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        holiday AS holiday_name,
        AVG(temp) AS avg_temp,
        MIN(temp) AS min_temp,
        MAX(temp) AS max_temp,
        AVG(traffic_volume) AS avg_traffic_volume
    FROM Metro_Interstate_Traffic_Volume
    WHERE holiday IN ('New Years Day', 'Labor Day')
        AND STRFTIME('%Y', date_time)
            BETWEEN '2015' AND '2017'
    GROUP BY year, holiday_name
),

comparison AS (
    SELECT *,
        LAG(avg_temp) OVER (
            PARTITION BY holiday_name
            ORDER BY year
        ) AS previous_temp,

        LAG(avg_traffic_volume) OVER (
            PARTITION BY holiday_name
            ORDER BY year
        ) AS previous_traffic
    FROM holiday_data
)

SELECT
    year,
    holiday_name,
    ROUND(avg_temp, 2) AS avg_temp_k,
   
    ROUND(avg_temp - previous_temp, 2)
        AS temp_change_k,

    ROUND(
        100.0 * (avg_temp - previous_temp)
        / NULLIF(previous_temp, 0), 2
    ) AS temp_change_pct,

    ROUND(avg_traffic_volume, 2) AS avg_traffic,

    ROUND(
        100.0 * (avg_traffic_volume - previous_traffic)
        / NULLIF(previous_traffic, 0), 2
    ) AS traffic_change_pct

FROM comparison
ORDER BY holiday_name, year;