# L6_L7_08 — Ski Resort Pass

Lab 7: Fuzz Testing with Hypothesis — Sharvari Naik (PES1UG24CS431)

## About

Property-based fuzz tests that feed random and malformed input into the season pass, trail gradient and lift tier functions, to find unhandled exceptions.

## Files

| File | Description |
|------|-------------|
| `processor.py` | Module under test, fixed after fuzzing |
| `test_processor.py` | Hypothesis fuzz tests |

## How to run

```bash
pip install hypothesis pytest
pytest test_processor.py -v
```

## Test approach

Each test calls the function inside `try` / `except ValueError`. A `ValueError` means the input was rejected cleanly. Any other exception is an unhandled crash, so Hypothesis reports it as a failure along with the smallest input that causes it.

Besides random text and `None`, two structured tests generate date-shaped and `drop:distance`-shaped input (including NaN and infinity) to reach deeper code paths.

## Bugs found and fixed

| Function | Failing input | Crash / wrong result | Fix |
|---|---|---|---|
| `parse_season_pass_validity` | `None` | `AttributeError` | Reject non-strings with `ValueError` |
| `parse_season_pass_validity` | `""`, `"2026"` | `IndexError` (missing `/` parts) | Require exactly 3 parts |
| `parse_season_pass_validity` | `"a/b/c"` | Bare `ValueError` from `int()` | Check digits first, clear message |
| `parse_season_pass_validity` | `"2026/02/31"` | Reported **VALID** (logic bug) | Validate with `datetime.date` |
| `compute_trail_gradient` | `None` | `AttributeError` | Reject non-strings |
| `compute_trail_gradient` | `""`, `"1:2:3"` | Unpacking error | Require exactly one `:` |
| `compute_trail_gradient` | `"5:0"` | `ZeroDivisionError` | Distance must be > 0 |
| `compute_trail_gradient` | `"nan:1"`, `"inf:inf"` | Returned `nan` | Require finite numbers |
| `compute_trail_gradient` | `"1e308:1e-308"` | Returned `inf` (overflow) | Reject non-finite result |
| `calculate_lift_access_tier` | `None` | `AttributeError` | Reject non-strings |
| `calculate_lift_access_tier` | `""`, `"XYZ"` | `KeyError` | Unknown zones raise `ValueError` |

`main()` now catches `ValueError` and prints the message instead of crashing.

## Result

Before the fixes, all three fuzz tests fail. After the fixes, all tests pass.
