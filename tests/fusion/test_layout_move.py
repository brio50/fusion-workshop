"""Layout, step 2 of 3: record every part's position, then move the whole layout 5 in along Y.

Positions are recorded here, at the start of a call, because a box read in the same script as a
change can be stale [observed 2026-12-22]. Run test_layout_check.py next, in a separate call.
"""

SHIFT_IN = 5.0


def main():
    design = scratch()
    get(design, 'layout_expect')  # fails unless test_layout_build.py ran
    root = design.rootComponent
    before = {}
    for o in root.allOccurrences:
        box = own_bodies_box(o)
        if box is not None:
            before[o.fullPathName] = box
    put(design, 'layout_before', before)
    v = adsk.core.Vector3D.create(0, SHIFT_IN * I, 0)
    moved = 0
    for sk in root.sketches:
        for sp in list(sk.sketchPoints):
            if sp.isReference or sp.isFixed:
                continue
            sp.move(v)
            moved += 1
    design.computeAll()
    print('moved | layout_points=' + str(moved) + ' | parts_recorded=' + str(len(before)))
