"""Parameters, step 3 of 3 (read-only): the script that failed on purpose left nothing behind."""

WANT = {'size': 7.62, 'tall': 5.08, 'hole': 2.54, 'idle': 12.7, 'count': 2.0, 'bays': 2.0}


def main():
    design = scratch()
    results = [(abs(p.value - WANT[p.name]) < 1e-6, '%s | undone | %.4f' % (p.name, p.value))
               for p in design.userParameters]
    box = own_bodies_box(design.rootComponent.occurrences.item(0))
    results.append((all(abs(v - w) < 1e-3 for v, w in zip(box[3:], (3, 3, 2))), 'Block | undone | its box is 3 x 3 x 2 in'))
    tl = design.timeline
    results.append((all(tl.item(i).healthState == HEALTHY for i in range(tl.count)), 'timeline | undone | all healthy'))
    report(results)
