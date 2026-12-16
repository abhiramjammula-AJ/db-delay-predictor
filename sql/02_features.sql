-- Model table: one row per non-cancelled arrival that has a previous stop.
-- Prediction moment = when the train leaves its previous stop, so every feature
-- must be known by then. tests/test_features.py checks this.
CREATE OR REPLACE TABLE features AS
WITH ordered AS (
    SELECT
        *,
        lag(departure_delay_min) OVER ride AS prev_departure_delay_min,
        lag(arrival_delay_min)   OVER ride AS prev_arrival_delay_min,
        lag(departure_planned_time) OVER ride AS prev_departure_planned_time,
        max(departure_delay_min) OVER (ride ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS max_delay_so_far_min
    FROM stops
    WHERE NOT is_canceled
    WINDOW ride AS (PARTITION BY train_line_ride_id ORDER BY train_line_station_num)
),
with_station_history AS (
    SELECT
        *,
        -- Average arrival delay at this station over the previous 28 days, excluding today.
        avg(arrival_delay_min) OVER (
            PARTITION BY eva ORDER BY arrival_planned_time
            RANGE BETWEEN INTERVAL 28 DAY PRECEDING AND INTERVAL 1 DAY PRECEDING
        ) AS station_avg_delay_28d
    FROM ordered
)
SELECT
    id,
    eva,
    station_name,
    train_type,
    train_line_station_num,
    arrival_planned_time,
    hour(arrival_planned_time)       AS hour,
    dayofweek(arrival_planned_time)  AS weekday,
    date_diff('minute', prev_departure_planned_time, arrival_planned_time) AS planned_leg_min,
    prev_departure_delay_min,
    prev_arrival_delay_min,
    max_delay_so_far_min,
    station_avg_delay_28d,
    arrival_delay_min,
    arrival_delay_min >= 6 AS is_late   -- DB counts a train as punctual below 6 minutes
FROM with_station_history
WHERE arrival_planned_time IS NOT NULL
  AND prev_departure_delay_min IS NOT NULL;
