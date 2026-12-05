from hypothesis import given, strategies as st
from processor import parse_season_pass_validity, compute_trail_gradient, calculate_lift_access_tier

# Each fuzz test feeds random text (or None) into a function.
# ValueError is the one *expected* way to reject bad input.
# Any other exception (AttributeError, IndexError, KeyError,
# ZeroDivisionError, ...) is an unhandled crash, so the test fails.


@given(st.text() | st.none())
def test_parse_season_pass_validity_no_crash(s):
    try:
        result = parse_season_pass_validity(s)
        assert isinstance(result, str)
        assert result.startswith("Pass Expiry: ")
        assert result.endswith("(VALID)") or result.endswith("(EXPIRED)")
    except ValueError:
        pass  # invalid input rejected cleanly


@given(st.text() | st.none())
def test_compute_trail_gradient_safe(s):
    try:
        result = compute_trail_gradient(s)
        assert isinstance(result, float)
        assert result == result          # not NaN
        assert result != float("inf")    # not infinite
        assert result >= 0
    except ValueError:
        pass  # invalid input rejected cleanly


@given(st.text() | st.none())
def test_calculate_lift_access_tier_safe(s):
    try:
        result = calculate_lift_access_tier(s)
        assert result in (35.0, 60.0, 85.0, 110.0)
    except ValueError:
        pass  # invalid input rejected cleanly


# Targeted fuzzing: inputs shaped like real data reach deeper code paths
# than purely random text does.

@given(st.integers(-5000, 99999), st.integers(-5, 20), st.integers(-5, 40))
def test_parse_season_pass_validity_structured(y, m, d):
    try:
        result = parse_season_pass_validity(f"{y}/{m}/{d}")
        assert isinstance(result, str)
    except ValueError:
        pass


@given(st.floats(allow_nan=True, allow_infinity=True),
       st.floats(allow_nan=True, allow_infinity=True))
def test_compute_trail_gradient_structured(drop, dist):
    try:
        result = compute_trail_gradient(f"{drop}:{dist}")
        assert result == result and result != float("inf") and result >= 0
    except ValueError:
        pass
