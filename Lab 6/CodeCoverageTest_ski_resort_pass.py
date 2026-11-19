"""Code (line) coverage tests for ski_resort_pass.py."""
import pytest
from ski_resort_pass import process_resort_bookings, check_chairlift_anemometer


def test_single_adult_full_day():
    groups = [{"is_active": True, "duration": "full_day",
               "includes_lodge_locker": False,
               "skiers": [{"age": 30, "gear_rental": False,
                           "blackout_override": False}]}]
    result = process_resort_bookings(groups, 15.0)
    assert result == {"total_revenue": 80.0, "status": "COMPLETED"}


def test_invalid_input_raises():
    with pytest.raises(ValueError):
        process_resort_bookings("not a list", 10.0)


def test_season_child_senior_gear_locker():
    groups = [{"is_active": True, "duration": "season",
               "includes_lodge_locker": True,
               "skiers": [{"age": 8, "gear_rental": True},
                          {"age": 70}]}]
    result = process_resort_bookings(groups, 20.0)
    # 300*0.6 + 35 + 300*0.7 + 20 = 445
    assert result == {"total_revenue": 445.0, "status": "COMPLETED"}


def test_inactive_group_and_half_day_blackout_gives_zero_sales():
    groups = [{"is_active": False, "duration": "full_day",
               "skiers": [{"age": 30}]},
              {"is_active": True, "duration": "half_day",
               "skiers": [{"age": 30, "blackout_override": True},
                          {"age": 30}]}]
    result = process_resort_bookings(groups, 10.0)
    assert result == {"total_revenue": 0.0, "status": "ZERO_SALES"}


def test_many_rejections_trigger_audit_review():
    groups = [{"is_active": True, "duration": "weekly", "skiers": []},
              {"is_active": True, "duration": "full_day",
               "skiers": [{"age": 0}, {"age": -5},
                          {"age": 30, "blackout_override": True},
                          {"age": 40, "blackout_override": True}]}]
    result = process_resort_bookings(groups, 10.0)
    # 1 bad duration + 2 bad ages + 2 blackouts = 5 rejections
    # revenue = 80*0.5 + 80*0.5 = 80
    assert result == {"total_revenue": 80.0, "status": "AUDIT_REVIEW"}


def test_anemometer_no_data():
    assert check_chairlift_anemometer([]) == "NO_DATA"


def test_anemometer_two_gusts_suspend():
    assert check_chairlift_anemometer([[50, 30, 46, 47]]) == "SUSPEND_LIFT"


def test_anemometer_safe():
    assert check_chairlift_anemometer([[10, 20, 30]]) == "SAFE_OPERATION"
