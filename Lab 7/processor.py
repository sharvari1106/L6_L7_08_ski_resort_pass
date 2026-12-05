import math
from datetime import date


def parse_season_pass_validity(date_str):
    # Fix: None / non-string input used to crash with AttributeError
    if not isinstance(date_str, str):
        raise ValueError("Pass expiry must be a string in YYYY/MM/DD format")

    parts = date_str.strip().split('/')
    # Fix: missing or extra '/' parts used to crash with IndexError
    if len(parts) != 3:
        raise ValueError("Pass expiry must be in YYYY/MM/DD format")

    # Fix: non-numeric parts (e.g. "ab") raised a bare int() ValueError
    if not all(p.strip().isascii() and p.strip().isdigit() for p in parts):
        raise ValueError("Year, month and day must be whole numbers")

    year, month, day = (int(p) for p in parts)

    # Fix: impossible dates such as 2026/02/31 used to be reported VALID
    try:
        expiry = date(year, month, day)
    except ValueError:
        raise ValueError("Pass expiry is not a real calendar date")

    valid = expiry.year >= 2026
    return f"Pass Expiry: {expiry.year:04d}-{expiry.month:02d}-{expiry.day:02d} ({'VALID' if valid else 'EXPIRED'})"


def compute_trail_gradient(elevation_str):
    # Fix: None / non-string input used to crash with AttributeError
    if not isinstance(elevation_str, str):
        raise ValueError("Elevation must be a string in drop:distance format")

    pieces = elevation_str.split(':')
    # Fix: zero or several ':' used to raise an unpacking error
    if len(pieces) != 2:
        raise ValueError("Elevation must be in drop:distance format")

    try:
        drop = float(pieces[0])
        distance = float(pieces[1])
    except ValueError:
        raise ValueError("Drop and distance must be numbers")

    # Fix: 'nan' and 'inf' were accepted and produced nan results
    if not (math.isfinite(drop) and math.isfinite(distance)):
        raise ValueError("Drop and distance must be finite numbers")
    # Fix: distance 0 crashed with ZeroDivisionError
    if distance <= 0:
        raise ValueError("Distance must be greater than zero")
    if drop < 0:
        raise ValueError("Drop cannot be negative")

    gradient_pct = (drop / distance) * 100.0
    # Very large drops over tiny distances can overflow to infinity
    if not math.isfinite(gradient_pct):
        raise ValueError("Gradient is too large to compute")
    return round(gradient_pct, 2)


ZONE_RATES = {
    "BEG": 35.0,
    "INT": 60.0,
    "ADV": 85.0,
    "ALL": 110.0,
}


def calculate_lift_access_tier(zone_code):
    # Fix: None / non-string input used to crash with AttributeError
    if not isinstance(zone_code, str):
        raise ValueError("Zone code must be a string")

    prefix = zone_code.strip().upper()[:3]
    # Fix: unknown zone codes used to crash with KeyError
    if prefix not in ZONE_RATES:
        raise ValueError(f"Unknown zone code: {zone_code!r}")
    return ZONE_RATES[prefix]


def main():
    print("==== Running parse_season_pass_validity ====")
    d_input = input("Enter pass expiry (YYYY/MM/DD): ")
    try:
        print(parse_season_pass_validity(d_input))
    except ValueError as e:
        print("Error:", e)

    print("\n==== Running compute_trail_gradient ====")
    e_input = input("Enter drop:distance (e.g. 250:1000): ")
    try:
        print("Gradient %:", compute_trail_gradient(e_input))
    except ValueError as e:
        print("Error:", e)

    print("\n==== Running calculate_lift_access_tier ====")
    z_input = input("Enter zone code (e.g. BEG, INT, ALL): ")
    try:
        print("Lift Pass Price: $", calculate_lift_access_tier(z_input))
    except ValueError as e:
        print("Error:", e)


if __name__ == "__main__":
    main()
