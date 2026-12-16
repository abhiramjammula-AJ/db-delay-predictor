"""Feature SQL on a tiny hand-made ride, including a leakage check."""
from datetime import datetime, timedelta

import pandas as pd
import pytest

from dbdelay.db import load

T0 = datetime(2025, 9, 1, 8, 0)


def stop(ride, num, eva, planned_arr, arr_delay, dep_delay, canceled=False):
    arr = planned_arr
    dep = None if planned_arr is None else planned_arr + timedelta(minutes=2)
    return {
        "id": f"{ride}-{num}", "eva": eva, "station_name": f"S{eva}", "xml_station_name": f"S{eva}",
        "train_type": "ICE", "train_number": "1", "line_number": None, "final_destination_station": "End",
        "delay_in_min": arr_delay, "time": arr,
        "arrival_is_canceled": canceled, "departure_is_canceled": False,
        "is_additional_stop": False, "is_replacement_train": False,
        "replaced_train_type": None, "replaced_train_number": None, "has_plan_record": True,
        "train_line_ride_id": ride, "train_line_station_num": num,
        "arrival_planned_time": arr,
        "arrival_change_time": None if arr is None or arr_delay is None else arr + timedelta(minutes=arr_delay),
        "departure_planned_time": dep,
        "departure_change_time": None if dep is None or dep_delay is None else dep + timedelta(minutes=dep_delay),
    }


@pytest.fixture()
def con(tmp_path):
    rows = [
        stop("r1", 1, "A", T0, 0, 3),
        stop("r1", 2, "B", T0 + timedelta(minutes=30), 5, 7),
        stop("r1", 3, "C", T0 + timedelta(minutes=60), 9, 9),
        stop("r1", 4, "D", T0 + timedelta(minutes=90), 20, None),
    ]
    path = tmp_path / "data-2025-09.parquet"
    pd.DataFrame(rows).to_parquet(path)
    return load(str(path), ":memory:")


def test_first_stop_has_no_features(con):
    ids = [r[0] for r in con.execute("SELECT id FROM features ORDER BY id").fetchall()]
    assert ids == ["r1-2", "r1-3", "r1-4"]


def test_previous_stop_delay_and_label(con):
    rows = con.execute(
        "SELECT id, prev_departure_delay_min, max_delay_so_far_min, arrival_delay_min, is_late "
        "FROM features ORDER BY id"
    ).fetchall()
    assert rows == [("r1-2", 3, 3, 5, False), ("r1-3", 7, 7, 9, True), ("r1-4", 9, 9, 20, True)]


def test_features_do_not_use_current_or_future_delay(tmp_path):
    """Changing the delays at and after a stop must not change that stop's features."""
    def features_for_r1_3(arr3, dep3, arr4):
        rows = [
            stop("r1", 1, "A", T0, 0, 3),
            stop("r1", 2, "B", T0 + timedelta(minutes=30), 5, 7),
            stop("r1", 3, "C", T0 + timedelta(minutes=60), arr3, dep3),
            stop("r1", 4, "D", T0 + timedelta(minutes=90), arr4, None),
        ]
        path = tmp_path / f"data-{arr3}-{arr4}.parquet"
        pd.DataFrame(rows).to_parquet(path)
        return load(str(path), ":memory:").execute(
            "SELECT * EXCLUDE (arrival_delay_min, is_late) FROM features WHERE id = 'r1-3'"
        ).fetchone()

    assert features_for_r1_3(9, 9, 20) == features_for_r1_3(45, 50, 120)


def test_station_history_excludes_same_day(con):
    # All stops are on one day, so no station has 28-day history yet.
    assert con.execute("SELECT count(station_avg_delay_28d) FROM features").fetchone()[0] == 0
