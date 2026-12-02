WITH yearly_traffic AS (
    SELECT
        STRFTIME('%Y', date_time) AS year,
        SUM(traffic_volume) AS total_volume
    FROM Metro_Interstate_Traffic_Volume
    WHERE STRFTIME('%Y', date_time)
          BETWEEN '2012' AND '2017'
    GROUP BY year
),

yearly_comparison AS (
    SELECT
        year,
        total_volume,
        LAG(total_volume) OVER (ORDER BY year)
            AS previous_year_volume
    FROM yearly_traffic
)

SELECT
    year,
    total_volume,
    previous_year_volume,

    total_volume - previous_year_volume
        AS volume_change,

    ROUND(
        100.0 * (total_volume - previous_year_volume)
        / NULLIF(previous_year_volume, 0), 2
    ) AS percentage_change,

    CASE
        WHEN previous_year_volume IS NULL THEN 'N/A'
        WHEN total_volume > previous_year_volume THEN 'Increase'
        WHEN total_volume < previous_year_volume THEN 'Decrease'
        ELSE 'No change'
    END AS trend

FROM yearly_comparison
ORDER BY year;