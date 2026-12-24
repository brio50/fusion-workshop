"""Layout, step 3 of 3 (read-only): compare what moved with the layout test and the expectations.

For each part (an occurrence with bodies): moved is whether its bodies moved when the layout did;
tied is what tied_occurrences() says. Each must match the expectation from test_layout_build.py.
A part expected to come apart ('rebuild_problem') must also show a rebuild warning or error.
"""

TOL = 1e-6


def main():
    design = scratch()
    expect = get(design, 'layout_expect')
    before = get(design, 'layout_before')
    root = design.rootComponent
    why = tied_occurrences(design)
    results = []
    seen = set()
    for o in root.allOccurrences:
        box = own_bodies_box(o)
        if box is None:
            continue
        name = o.component.name
        key = o.fullPathName
        if name not in expect:
            results.append((False, key + ' | no expectation for component ' + name))
            continue
        seen.add(name)
        want = expect[name]
        old = before.get(key)
        if old is None:
            results.append((False, key + ' | no recorded position'))
            continue
        moved = max(abs(box[i] - old[i]) for i in range(6)) > TOL
        tied = key in why
        line = key + ' | moved=' + str(moved) + ' | tied=' + str(tied) + ' | why=' + why.get(key, 'none')
        results.append((moved == want['moves'] and tied == want['tied'],
                        line + ' | expected moves=' + str(want['moves']) + ' tied=' + str(want['tied'])))
        if want.get('rebuild_problem'):
            problems = []
            for sk in o.component.sketches:
                if not sk.isFullyConstrained or sk.healthState != HEALTHY:
                    problems.append('sketch ' + sk.name + ' not fully constrained or unhealthy')
            for f in o.component.features.extrudeFeatures:
                if f.timelineObject.healthState != HEALTHY:
                    problems.append('feature ' + f.name + ' state ' + str(f.timelineObject.healthState))
            results.append((bool(problems), key + ' | the check reports it | ' + ('; '.join(problems) or 'nothing reported')))
    for name in expect:
        if name not in seen:
            results.append((False, name + ' | part not found'))
    report(results)
