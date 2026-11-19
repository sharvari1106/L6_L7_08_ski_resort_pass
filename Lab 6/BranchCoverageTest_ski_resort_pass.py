"""Branch coverage tests for ski_resort_pass.py.

Covers both the True and False side of every decision.
"""
import pytest
from ski_resort_pass import process_resort_bookings, check_chairlift_anemometer


# ---------- process_resort_bookings ----------

def test_single_adult_full_day():
    groups = [{"is_active": True, "duration": "full_day",
               "includes_lodge_locker": False,
               "skiers": [{"age": 30, "gear_rental": False,
                           "blackout_override": False}]}]
    result = process_resort_bookings(groups, 15.0)
    assert result == {"total_revenue": 80.0, "status": "COMPLETED"}


def test_groups_not_a_list_raises():
    with pytest.raises(ValueError):
        process_resort_bookings("not a list", 10.0)


def test_negative_facility_fee_raises():
    with pytest.raises(ValueError):
        process_resort_bookings([], -1.0)


def test_empty_groups_zero_sales():
    assert process_resort_bookings([], 10.0) == {
        "total_revenue": 0.0, "status": "ZERO_SALES"}


def test_inactive_and_missing_is_active_skipped():
    groups = [{"is_active": False, "skiers": [{"age": 30}]},
              {"skiers": [{"age": 30}]}]
    assert process_resort_bookings(groups, 10.0)["status"] == "ZERO_SALES"


def test_default_duration_is_full_day():
    groups = [{"is_active": True, "skiers": [{"age": 30}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 80.0


def test_season_pass_adult():
    groups = [{"is_active": True, "duration": "season",
               "skiers": [{"age": 30}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 300.0


def test_half_day_adult():
    groups = [{"is_active": True, "duration": "half_day",
               "skiers": [{"age": 30}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 50.0


def test_unknown_duration_rejected():
    groups = [{"is_active": True, "duration": "weekly",
               "skiers": [{"age": 30}]}]
    assert process_resort_bookings(groups, 0.0) == {
        "total_revenue": 0.0, "status": "ZERO_SALES"}


def test_group_with_no_skiers_and_locker():
    groups = [{"is_active": True, "duration": "full_day",
               "includes_lodge_locker": True}]
    assert process_resort_bookings(groups, 25.0) == {
        "total_revenue": 25.0, "status": "COMPLETED"}


def test_child_discount():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 11}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 48.0


def test_age_12_is_adult_boundary():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 12}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 80.0


def test_senior_discount_boundary_65():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 65}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 56.0


def test_age_64_is_adult_boundary():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 64}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 80.0


def test_gear_rental_added():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 30, "gear_rental": True}]}]
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 115.0


def test_invalid_age_rejected():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 0}, {}, {"age": -3}, {"age": 30}]}]
    assert process_resort_bookings(groups, 0.0) == {
        "total_revenue": 80.0, "status": "COMPLETED"}


def test_blackout_full_day_half_price_with_gear():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 30, "blackout_override": True,
                           "gear_rental": True}]}]
    # 80*0.5 + 35 = 75
    assert process_resort_bookings(groups, 0.0)["total_revenue"] == 75.0


def test_blackout_half_day_wipes_group_and_breaks():
    groups = [{"is_active": True, "duration": "half_day",
               "includes_lodge_locker": True,
               "skiers": [{"age": 30}, {"age": 30, "blackout_override": True},
                          {"age": 30}]}]
    # first skier 50 is wiped, loop breaks, only locker fee remains
    assert process_resort_bookings(groups, 10.0) == {
        "total_revenue": 10.0, "status": "COMPLETED"}


def test_exactly_four_rejections_not_audit():
    groups = [{"is_active": True, "duration": "full_day",
               "skiers": [{"age": 0}, {"age": 0}, {"age": 0}, {"age": 0},
                          {"age": 30}]}]
    assert process_resort_bookings(groups, 0.0)["status"] == "COMPLETED"


def test_five_rejections_audit_review():
    groups = [{"is_active": True, "duration": "weekly"},
              {"is_active": True, "duration": "full_day",
               "skiers": [{"age": 0}, {"age": -1},
                          {"age": 30, "blackout_override": True},
                          {"age": 40, "blackout_override": True}]}]
    assert process_resort_bookings(groups, 0.0) == {
        "total_revenue": 80.0, "status": "AUDIT_REVIEW"}


def test_multiple_groups_revenue_rounded():
    groups = [{"is_active": True, "duration": "season",
               "includes_lodge_locker": True,
               "skiers": [{"age": 8, "gear_rental": True}, {"age": 70}]},
              {"is_active": True, "duration": "half_day",
               "skiers": [{"age": 30}]}]
    # 180 + 35 + 210 + 20.555 + 50 = 495.555 -> 495.56 (approx)
    result = process_resort_bookings(groups, 20.555)
    assert result["status"] == "COMPLETED"
    assert result["total_revenue"] == pytest.approx(495.56, abs=0.01)


# ---------- check_chairlift_anemometer ----------

def test_anemometer_none_is_no_data():
    assert check_chairlift_anemometer(None) == "NO_DATA"


def test_anemometer_empty_list_is_no_data():
    assert check_chairlift_anemometer([]) == "NO_DATA"


def test_anemometer_all_calm_safe():
    assert check_chairlift_anemometer([[10, 20], [30]]) == "SAFE_OPERATION"


def test_anemometer_empty_lift_readings_safe():
    assert check_chairlift_anemometer([[]]) == "SAFE_OPERATION"


def test_anemometer_single_gust_then_reset_safe():
    assert check_chairlift_anemometer([[50, 30, 46, 20]]) == "SAFE_OPERATION"


def test_anemometer_45_is_not_a_gust():
    assert check_chairlift_anemometer([[45, 45, 45]]) == "SAFE_OPERATION"


def test_anemometer_two_consecutive_gusts_suspend():
    assert check_chairlift_anemometer([[46, 47]]) == "SUSPEND_LIFT"


def test_anemometer_streak_resets_between_lifts():
    # one gust at end of lift 1, one at start of lift 2 -> not consecutive
    assert check_chairlift_anemometer([[10, 50], [50, 10]]) == "SAFE_OPERATION"


def test_anemometer_second_lift_suspends():
    assert check_chairlift_anemometer([[10], [60, 70]]) == "SUSPEND_LIFT"
