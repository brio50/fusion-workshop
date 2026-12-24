"""Rounding (R-4): shop_size() against hand-worked sizes, for both settings and both units.

Sizes round up to the next step: 1/8" or 2 mm with coarse, 1/16" or 1 mm with standard,
1/32" or 0.5 mm with fine.
Needs no model; it runs in Fusion's Python like the other tests.
"""

CASES = [
    # inches, units, rounding, expected
    (0.75, 'in', 'standard', '3/4'),        # on a step: stays
    (1.5, 'in', 'standard', '1-1/2'),
    (17.5, 'in', 'standard', '17-1/2'),
    (18, 'in', 'standard', '18'),
    (0.7499999, 'in', 'standard', '3/4'),   # just under a step: up to it
    (0.7500001, 'in', 'standard', '3/4'),   # float noise above a step: stays
    (0.76, 'in', 'standard', '13/16'),      # just over a step: up to the next
    (3.53, 'in', 'standard', '3-9/16'),
    (0.78125, 'in', 'standard', '13/16'),   # halfway between 3/4 and 13/16
    (0.03125, 'in', 'standard', '1/16'),
    (0.75, 'in', 'coarse', '3/4'),
    (3.53, 'in', 'coarse', '3-5/8'),
    (0.76, 'in', 'coarse', '7/8'),
    (17.0625, 'in', 'coarse', '17-1/8'),
    (0.0625, 'in', 'coarse', '1/8'),
    (3.53, 'in', 'fine', '3-17/32'),
    (0.78125, 'in', 'fine', '25/32'),
    (0.765625, 'in', 'fine', '25/32'),
    (17.53, 'in', 'fine', '17-17/32'),
    (0.75, 'in', '${user_config.rounding}', '3/4'),   # unreplaced placeholder counts as standard
    (3.53, 'in', 'nonsense', '3-9/16'),
    (0.75, 'mm', 'standard', '20'),         # 19.05 mm
    (0.75, 'mm', 'fine', '19.5'),
    (0.75, 'mm', 'coarse', '20'),          # 19.05 mm
    (0.5, 'mm', 'coarse', '14'),           # 12.7 mm
    (18 / 25.4, 'mm', 'coarse', '18'),     # 18 mm, through inches: stays
    (17.53, 'mm', 'standard', '446'),       # 445.262 mm
    (17.53, 'mm', 'fine', '445.5'),
    (0.5, 'mm', 'fine', '13'),              # 12.7 mm
    (18 / 25.4, 'mm', 'standard', '18'),    # 18 mm, through inches: stays
    (18.5 / 25.4, 'mm', 'standard', '19'),
    (18.75 / 25.4, 'mm', 'fine', '19'),
]


def main():
    results = []
    for inches, units, rounding, want in CASES:
        got = shop_size(inches, units, rounding)
        results.append((got == want, '%s %s %s | got %s | expected %s' % (inches, units, rounding, got, want)))
    report(results)
