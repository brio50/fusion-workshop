"""Rounding (R-4): shop_size() against hand-worked sizes, for both settings and both units.

Needs no model; it runs in Fusion's Python like the other tests.
"""

CASES = [
    # inches, units, rounding, expected
    (0.75, 'in', 'standard', '3/4'),
    (1.5, 'in', 'standard', '1-1/2'),
    (17.5, 'in', 'standard', '17-1/2'),
    (18, 'in', 'standard', '18'),
    (0.7499999, 'in', 'standard', '3/4'),
    (3.53, 'in', 'standard', '3-1/2'),
    (0.78125, 'in', 'standard', '13/16'),   # halfway between 3/4 and 13/16: rounds up
    (0.03125, 'in', 'standard', '1/16'),    # halfway between 0 and 1/16: rounds up
    (3.53, 'in', 'fine', '3-17/32'),
    (0.78125, 'in', 'fine', '25/32'),
    (0.765625, 'in', 'fine', '25/32'),      # halfway between 3/4 and 25/32: rounds up
    (17.53, 'in', 'fine', '17-17/32'),
    (0.75, 'in', '${user_config.rounding}', '3/4'),   # unreplaced placeholder counts as standard
    (3.53, 'in', 'nonsense', '3-1/2'),
    (0.75, 'mm', 'standard', '19'),         # 19.05 mm
    (0.75, 'mm', 'fine', '19'),
    (17.53, 'mm', 'standard', '445'),       # 445.262 mm
    (17.53, 'mm', 'fine', '445.5'),
    (0.5, 'mm', 'fine', '12.5'),            # 12.7 mm
    (18.5 / 25.4, 'mm', 'standard', '19'),  # 18.5 mm: halfway, rounds up
    (18.75 / 25.4, 'mm', 'fine', '19'),     # 18.75 mm: halfway between 18.5 and 19, rounds up
]


def main():
    results = []
    for inches, units, rounding, want in CASES:
        got = shop_size(inches, units, rounding)
        results.append((got == want, '%s %s %s | got %s | expected %s' % (inches, units, rounding, got, want)))
    report(results)
