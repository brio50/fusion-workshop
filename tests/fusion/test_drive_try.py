"""Parameters, step 2 of 3: change each parameter with try_parameters(), then fail on purpose.

The call always ends with an error. "undo on purpose" means every check passed: Fusion undoes a script that
fails, and test_drive_check.py, run next in a separate call, confirms it did.
"""

EXPECT = {('size', '+ 1 mm'): (['Block'], []),
          ('tall', '+ 1 mm'): (['Block'], []),
          ('hole', '+ 1 mm'): (['Block'], []),
          ('idle', '+ 1 mm'): ([], []),
          ('count', '+ 1'): ([], []),
          ('count', '- 1'): ([], ['Row']),
          ('bays', '+ 1'): ([], []),
          ('bays', '- 1'): ([], [])}


def main():
    design = scratch()
    results = []
    for name, step, changed, failed, back in try_parameters(design):
        results.append(((changed, failed) == EXPECT[(name, step)],
                        '%s %s | changed=%s | failed=%s' % (name, step, ','.join(changed), ','.join(failed))))
        results.append((back, '%s %s | put back' % (name, step)))
    results.append((len(results) == 2 * len(EXPECT), 'every change was tried'))
    results.append((same_bodies([[0.15874999999999773], [2.0]], [[2.0], [0.15875000000000128]]),
                    'float noise at a rounding edge, and another order, are no change'))
    results.append((not same_bodies([[0.15875]], [[0.15975]]) and not same_bodies([[1.0]], [[1.0], [1.0]]),
                    'a hundredth of a millimetre, and one body more, are changes'))
    report(results)
    design.userParameters.itemByName('size').expression = '9 in'  # left changed, for the undo to put back
    raise Exception('undo on purpose')
