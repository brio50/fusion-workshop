"""Shared code for the Fusion tests. Executed before each test file by the runner in CONTRIBUTING.md,
which also sets TEST_DIR (this folder, with a trailing slash) and TEST_NAME (the step's file name).

Every test runs in a scratch design: a new, unsaved Fusion design that `open_scratch.py` creates and tags.
Nothing here saves, closes or opens a document, and nothing touches an untagged design.
"""
import json

import adsk.core
import adsk.fusion

TAG_GROUP = 'fusion_workshop_test'
TAG_NAME = 'scratch'
I = 2.54  # centimetres per inch; the API works in centimetres
P = adsk.core.Point3D.create
V = adsk.core.ValueInput.createByString
HEALTHY = adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState


# ---------- the scratch design ----------

def app():
    return adsk.core.Application.get()


def scratch(require_empty=False):
    """Return the scratch design, or raise. It must be active, unsaved and tagged."""
    a = app()
    doc = a.activeDocument
    fd = adsk.fusion.FusionDocument.cast(doc)
    if fd is None:
        raise Exception('the active document is not a Fusion design')
    if doc.isSaved or doc.dataFile is not None:
        raise Exception('the active document is saved: tests run only in the unsaved scratch design')
    design = fd.design
    if design.attributes.itemByName(TAG_GROUP, TAG_NAME) is None:
        raise Exception('the active design is not the tagged scratch design: run open_scratch.py first')
    if require_empty and not is_empty(design):
        raise Exception('the scratch design is not empty: run cleanup.py first')
    return design


def is_empty(design):
    root = design.rootComponent
    return (design.timeline.count == 0 and root.occurrences.count == 0 and root.sketches.count == 0
            and root.bRepBodies.count == 0 and design.userParameters.count == 0)


def put(design, key, value):
    design.attributes.add(TAG_GROUP, key, json.dumps(value))


def get(design, key):
    a = design.attributes.itemByName(TAG_GROUP, key)
    if a is None:
        raise Exception('missing test data: ' + key + ' (run the steps in order)')
    return json.loads(a.value)


def drop_data(design):
    for a in list(design.attributes.itemsByGroup(TAG_GROUP)):
        if a.name != TAG_NAME:
            a.deleteMe()


def report(results):
    """results: list of (ok, line). Print every line, write them to the results folder, then raise if any failed.

    The lines go to results/<Fusion version>/<test name>.txt beside this file, sorted, so two Fusion
    versions compare with a plain diff of their folders. TEST_DIR and TEST_NAME come from the runner.
    """
    import os
    failed = [line for ok, line in results if not ok]
    lines = [('PASS | ' if ok else 'FAIL | ') + line for ok, line in results]
    for line in lines:
        print(line)
    summary = 'summary | passed=%d | failed=%d' % (len(results) - len(failed), len(failed))
    print(summary)
    version = app().version
    folder = os.path.join(TEST_DIR, 'results', version)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, os.path.splitext(TEST_NAME)[0] + '.txt')
    with open(path, 'w') as f:
        f.write('fusion=' + version + '\n' + '\n'.join(sorted(lines)) + '\n' + summary + '\n')
    print('written | ' + path)
    if failed:
        raise Exception('%d check(s) failed' % len(failed))


# ---------- building ----------

def block(comp, name, size_in):
    """A cube of size_in inches from the component's origin, one sketch and one extrude."""
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = name + ' profile'
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P(0, 0, 0), P(size_in * I, size_in * I, 0))
    ei = comp.features.extrudeFeatures.createInput(sk.profiles.item(0),
                                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setDistanceExtent(False, V(str(size_in) + ' in'))
    comp.features.extrudeFeatures.add(ei).name = name + ' extrude'


def new_part(parent_comp, name, size_in=1.0, at_in=None):
    """A new component with one block body. at_in=(x, y, z) places it by transform (fixed coordinates)."""
    m = adsk.core.Matrix3D.create()
    if at_in:
        m.translation = adsk.core.Vector3D.create(at_in[0] * I, at_in[1] * I, at_in[2] * I)
    occ = parent_comp.occurrences.addNewComponent(m)
    occ.component.name = name
    block(occ.component, name, size_in)
    return occ


def origin_geom(occ):
    """Joint geometry at an occurrence's component origin, in the occurrence's context."""
    return adsk.fusion.JointGeometry.createByPoint(occ.component.originConstructionPoint.createForAssemblyContext(occ))


def rigid_joint(owner_comp, occ, target, name):
    """A rigid joint from occ's origin to target (JointGeometry or JointOrigin)."""
    occ.isGroundToParent = False  # joints fail while grounded [observed 2026-12-20]
    ji = owner_comp.joints.createInput(origin_geom(occ), target)
    ji.setAsRigidJointMotion()
    j = owner_comp.joints.add(ji)
    j.name = name
    return j


# ---------- the layout test (plugin/skills/core/SKILL.md, "The layout test") ----------

def _layout_sketch(entity, root):
    se = adsk.fusion.SketchEntity.cast(entity)
    if se is None:
        return None
    sk = se.parentSketch
    return sk if sk.parentComponent == root else None


def _healthy(obj):
    return obj.timelineObject.healthState == HEALTHY


def tied_occurrences(design):
    """Map every occurrence's fullPathName to why it is tied to the layout. Untied ones are absent."""
    root = design.rootComponent
    occs = list(root.allOccurrences)
    key = lambda o: o.fullPathName
    why = {}

    # 3. A projection from a layout sketch in the occurrence's own component
    for o in occs:
        for sk in o.component.sketches:
            for ent in list(sk.sketchCurves) + list(sk.sketchPoints):
                if ent.isReference and ent.referencedEntity is not None:
                    lay = _layout_sketch(ent.referencedEntity, root)
                    if lay is not None:
                        why.setdefault(key(o), 'sketch ' + sk.name + ' projects from ' + lay.name)

    pattern_sets = []
    for coll in (root.features.rectangularPatternFeatures, root.features.circularPatternFeatures):
        for feat in coll:
            if not _healthy(feat):
                continue
            members = []
            for el in feat.patternElements:
                if el.isSuppressed or el.occurrences is None:
                    continue
                members += [key(x) for x in el.occurrences]
            if members:
                pattern_sets.append((feat.name, members))

    # Joints, read from the root's design-wide collection.
    # Occurrence.joints raised "object does not belong to the occurrence's component" for a part
    # inside a subassembly jointed from the root, and lists no suppressed joints [observed 2026-12-22].
    def ends(j):
        return ((j.occurrenceOne, j.geometryOrOriginTwo, j.occurrenceTwo),
                (j.occurrenceTwo, j.geometryOrOriginOne, j.occurrenceOne))

    # As-built joints and rigid groups don't count: a part held to a tied part only by a rigid
    # as-built joint or a rigid group stayed put when the layout moved [observed 2026-12-22].
    joints = [j for j in root.allJoints if _healthy(j)]

    changed = True
    while changed:
        changed = False

        def mark(o, reason):
            nonlocal changed
            if o is not None and key(o) not in why:
                why[key(o)] = reason
                changed = True

        # 1. A joint to the layout (directly or through a joint origin) or to a tied part
        for j in joints:
            for occ, geo, other in ends(j):
                if occ is None or key(occ) in why:
                    continue
                jo = adsk.fusion.JointOrigin.cast(geo)
                jg = jo.geometry if jo is not None else adsk.fusion.JointGeometry.cast(geo)
                lay = _layout_sketch(jg.entityOne, root) if jg is not None else None
                if lay is not None:
                    mark(occ, 'joint ' + j.name + ' to ' + lay.name + (' via joint origin ' + jo.name if jo else ''))
                elif other is not None and key(other) in why:
                    mark(occ, 'joint ' + j.name + ' to tied ' + other.name)
        for o in occs:
            if key(o) in why:
                continue
            # Inside a tied occurrence (a subassembly)
            parent = o.assemblyContext
            if parent is not None and key(parent) in why:
                mark(o, 'inside tied ' + parent.name)

        # 2. A pattern whose input is tied
        for name, members in pattern_sets:
            seeds = [m for m in members if m in why and not why[m].startswith('pattern ')]
            if seeds:
                for m in members:
                    if m not in why:
                        why[m] = 'pattern ' + name + ' of ' + seeds[0]
                        changed = True
    return why


def own_bodies_box(occ):
    """[minx, miny, minz, maxx, maxy, maxz] in inches over the occurrence's own bodies, or None."""
    box = None
    for b in occ.bRepBodies:
        bb = b.boundingBox
        lo, hi = bb.minPoint, bb.maxPoint
        cur = [lo.x / I, lo.y / I, lo.z / I, hi.x / I, hi.y / I, hi.z / I]
        box = cur if box is None else [min(box[i], cur[i]) for i in range(3)] + [max(box[i], cur[i]) for i in range(3, 6)]
    return box


# ---------- the parameter test (plugin/skills/core/SKILL.md, "The parameter test") ----------

def model_shape(design):
    """Every body's volume, centre of mass and box in cm, by component name. Compare two with changed_components().

    By component, not by occurrence: a pattern that shrinks and grows again names its copies anew.
    The centre of mass shows a hole that moves inside a body whose box and volume stay the same.
    """
    root = design.rootComponent
    out = {}
    for name, bodies in [(root.name, root.bRepBodies)] + [(o.component.name, o.bRepBodies) for o in root.allOccurrences]:
        for b in bodies:
            p, box = b.physicalProperties, b.boundingBox
            out.setdefault(name, []).append([p.volume, *p.centerOfMass.asArray(),
                                             *box.minPoint.asArray(), *box.maxPoint.asArray()])
    return out


def same_bodies(a, b, tolerance=1e-4):
    """Whether two lists of bodies match in any order, every number within the tolerance (cm or cm^3).

    Rounding instead of a tolerance raises a false alarm: a door edge at 1/16", 0.15875 cm, came back within
    1e-14 cm, and still rounded once to 0.1587 and once to 0.1588 [observed 2026-12-26].
    """
    left = list(b)
    for row in a:
        match = next((r for r in left if all(abs(u - v) < tolerance for u, v in zip(row, r))), None)
        if match is None:
            return False
        left.remove(match)
    return not left


def changed_components(a, b):
    """The names of the components whose bodies differ between two model_shape() results, sorted."""
    return sorted(n for n in set(a) | set(b) if not same_bodies(a.get(n, []), b.get(n, [])))


def try_parameters(design):
    """Change each user parameter a little, and put it back. The caller must raise afterwards, so Fusion undoes it all.

    Lengths and angles go up by 1 mm or 1 degree; a count goes up and down by one, but not below one.
    Returns a list of (name, change, components that changed, timeline items that failed, whether putting the
    parameter back also put the model back). After a failure it may not: a sketch can solve the other way round.
    """
    tl = design.timeline
    rows = []
    for p in design.userParameters:
        expr = p.expression
        steps = {'': ['+ 1', '- 1'] if p.value >= 2 else ['+ 1'], 'deg': ['+ 1 deg']}.get(p.unit, ['+ 1 mm'])
        for step in steps:
            base = model_shape(design)
            p.expression = '(' + expr + ') ' + step
            now = model_shape(design)
            failed = [tl.item(i).name for i in range(tl.count) if tl.item(i).healthState != HEALTHY]
            p.expression = expr
            back = p.expression == expr and not changed_components(base, model_shape(design))
            rows.append((p.name, step, changed_components(base, now), failed, back))
    return rows


# ---------- the grain read (plugin/skills/production/SKILL.md, "Measuring a board") ----------

def creating_extrude(comp, body):
    for f in comp.features.extrudeFeatures:
        if f.operation != adsk.fusion.FeatureOperations.NewBodyFeatureOperation:
            continue
        for b in f.bodies:
            if b == body:
                return f
    return None


def measure_board(comp, body):
    """Return (thickness, width, length) in inches, or None if there is no readable extrusion."""
    f = creating_extrude(comp, body)
    if f is None or f.startFaces is None or f.startFaces.count == 0:
        return None
    face = f.startFaces.item(0)
    grain = adsk.core.Plane.cast(face.geometry).normal
    edge = None
    for e in face.edges:
        g = adsk.core.Line3D.cast(e.geometry)
        if g is None:
            continue
        v = g.startPoint.vectorTo(g.endPoint)
        if edge is None or v.length > edge.length:
            edge = v
    if edge is None:
        # No straight edge (a round profile): any direction across the grain orients the box.
        helper = adsk.core.Vector3D.create(1, 0, 0)
        if abs(grain.dotProduct(helper)) > 0.9:
            helper = adsk.core.Vector3D.create(0, 1, 0)
        edge = grain.crossProduct(helper)
    obb = app().measureManager.getOrientedBoundingBox(body, grain, edge)
    t, w = sorted([obb.width, obb.height])
    return t / I, w / I, obb.length / I


# ---------- the parts list ----------

SNAP = 1e-4  # in steps: 1/10000 of a step
ROUNDING = {'coarse': (8, 2.0), 'standard': (16, 1.0), 'fine': (32, 0.5)}  # setting: (1/inch denominator, mm step)


def shop_size(inches, units, rounding):
    """A size written the shop way, rounded up to the plugin's rounding setting.

    units: 'in' gives fractions with a dash ('3/4', '1-1/2', '18'); 'mm' gives millimetres ('19', '18.5').
    rounding: 'coarse' rounds up to the next 1/8" or 2 mm, 'fine' to the next 1/32" or 0.5 mm; anything
    else, an unreplaced placeholder included, counts as 'standard': the next 1/16" or 1 mm. A size
    already on a step stays; within SNAP of a step counts as on it, so float noise (0.7500000001")
    doesn't add a step.
    """
    import math
    rounding = rounding if rounding in ROUNDING else 'standard'
    if units == 'mm':
        step = ROUNDING[rounding][1]
        n = math.ceil(inches * 25.4 / step - SNAP)
        return '%d' % (n * step) if n * step == int(n * step) else '%.1f' % (n * step)
    from fractions import Fraction
    den = ROUNDING[rounding][0]
    n = math.ceil(inches * den - SNAP)
    whole, rest = divmod(n, den)
    if rest == 0:
        return str(whole)
    f = Fraction(rest, den)
    return ('%d-' % whole if whole else '') + '%d/%d' % (f.numerator, f.denominator)


def design_units(design):
    """'in' or 'mm' from the design's own units; None for any other unit (the skill then asks)."""
    D = adsk.fusion.DistanceUnits
    return {D.InchDistanceUnits: 'in', D.MillimeterDistanceUnits: 'mm'}.get(
        design.fusionUnitsManager.distanceDisplayUnits)


def _under_reference(occ):
    while occ:
        if occ.component.name.startswith('Reference:'):
            return True
        occ = occ.assemblyContext
    return False


def parts_list(design, rounding, model_version=None, failures=()):
    """The parts list's rows as the production skill describes them, header first.

    Parts are components with bodies, counted by occurrence and measured by measure_board(); a part
    with no readable extrusion gets blank sizes (the skill then asks the user). Hardware is the
    components named 'Hardware: ...', counted. 'Reference: ...' components and everything inside them
    are left out. failures become 'check' rows straight after the header; a 'source' row ends the list.
    """
    units = design_units(design)
    if units is None:
        raise ValueError('the design uses units other than inches or millimetres: ask the user')
    parts, hardware = {}, {}
    for occ in design.rootComponent.allOccurrences:
        if _under_reference(occ):
            continue
        comp = occ.component
        if comp.name.startswith('Hardware:'):
            name = comp.name[len('Hardware:'):].strip()
            hardware[name] = hardware.get(name, 0) + 1
        elif comp.bRepBodies.count:
            parts.setdefault(comp.name, [comp, 0])[1] += 1
    rows = [['kind', 'name', 'count', 'thickness', 'width', 'length', 'units']]
    rows += [['check', f, '', '', '', '', ''] for f in failures]
    for name in sorted(parts):
        comp, count = parts[name]
        size = measure_board(comp, comp.bRepBodies.item(0))
        if size is None:
            rows.append(['part', name, str(count), '', '', '', ''])
        else:
            rows.append(['part', name, str(count)] + [shop_size(v, units, rounding) for v in size] + [units])
    for name in sorted(hardware):
        rows.append(['hardware', name, str(hardware[name]), '', '', '', ''])
    rows.append(['source', app().version, '' if model_version is None else str(model_version), '', '', '', ''])
    return rows


def csv_text(rows):
    import csv
    import io
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows(rows)
    return out.getvalue()
