-- One row per train stop with arrival and departure delays in minutes.
-- {parquet_glob} is filled in by dbdelay.db.load(); point it at data/raw/*.parquet.
-- Assumption to check in week 1: a stop with a planned time but no change time ran on time (delay 0).
CREATE OR REPLACE VIEW stops AS
SELECT
    id,
    eva,
    station_name,
    train_type,
    train_number,
    train_line_ride_id,
    train_line_station_num,
    arrival_planned_time,
    departure_planned_time,
    CASE WHEN arrival_planned_time IS NOT NULL
         THEN coalesce(date_diff('minute', arrival_planned_time, arrival_change_time), 0) END AS arrival_delay_min,
    CASE WHEN departure_planned_time IS NOT NULL
         THEN coalesce(date_diff('minute', departure_planned_time, departure_change_time), 0) END AS departure_delay_min,
    coalesce(arrival_is_canceled, false) OR coalesce(departure_is_canceled, false) AS is_canceled
FROM read_parquet('{parquet_glob}')
WHERE NOT coalesce(is_additional_stop, false)
  AND NOT coalesce(is_replacement_train, false);
