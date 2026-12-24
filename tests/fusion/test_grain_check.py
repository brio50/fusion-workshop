"""Grain, step 2 of 2 (read-only): measure each board the production skill's way and compare.

Expected values come from test_grain_build.py. A None expectation means the read must find no
extrusion, so the skill asks the user.
"""

TOL = 1e-4


def main():
    design = scratch()
    expect = get(design, 'grain_expect')
    results = []
    seen = set()
    for comp in design.allComponents:
        if comp.name not in expect:
            continue
        seen.add(comp.name)
        want = expect[comp.name]
        got = measure_board(comp, comp.bRepBodies.item(0))
        if want is None:
            results.append((got is None, comp.name + ' | expected no readable extrusion | got=' + str(got)))
            continue
        if got is None:
            results.append((False, comp.name + ' | expected %s | got no readable extrusion' % want))
            continue
        t, w, l = got
        ok = abs(t - want[0]) < TOL and abs(w - want[1]) < TOL and abs(l - want[2]) < TOL
        results.append((ok, comp.name + ' | T=%.4f W=%.4f L=%.4f | expected %s' % (t, w, l, want)))
    for name in expect:
        if name not in seen:
            results.append((False, name + ' | board not found'))
    report(results)
