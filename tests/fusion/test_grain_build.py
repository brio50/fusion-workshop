"""Grain, step 1 of 2: build boards in the scratch design and store what each should read as.

Each board is a component whose sketch is the cross-section, extruded along the length, except the
counter-examples. Run test_grain_check.py next, in a separate call.
"""
import math


def _board(root, name, plane_name, pts_in, extent, depth=None):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    sk = comp.sketches.add(getattr(comp, plane_name))
    sk.name = name + ' profile'
    lines = sk.sketchCurves.sketchLines
    pts = [P(x * I, y * I, 0) for x, y in pts_in]
    first = prev = None
    for i in range(len(pts)):
        start = prev.endSketchPoint if prev else pts[0]
        end = first.startSketchPoint if i == len(pts) - 1 else pts[i + 1]
        prev = lines.addByTwoPoints(start, end)
        first = first or prev
    _extrude(comp, sk.profiles.item(0), extent, name)
    return comp


def _extrude(comp, profile, extent, name, op=adsk.fusion.FeatureOperations.NewBodyFeatureOperation):
    ext = comp.features.extrudeFeatures
    ei = ext.createInput(profile, op)
    kind = extent[0]
    if kind == 'one':
        ei.setDistanceExtent(False, V(extent[1]))
    elif kind == 'sym':
        ei.setSymmetricExtent(V(extent[1]), True)
    elif kind == 'two':
        ei.setTwoSidesExtent(adsk.fusion.DistanceExtentDefinition.create(V(extent[1])),
                             adsk.fusion.DistanceExtentDefinition.create(V(extent[2])))
    f = ext.add(ei)
    f.name = name + (' extrude' if op == adsk.fusion.FeatureOperations.NewBodyFeatureOperation else ' cut')
    return f


def _rect(x0, y0, w, h):
    return [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]


def main():
    design = scratch(require_empty=True)
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.InchDistanceUnits
    root = design.rootComponent
    expect = {}

    _board(root, 'Rail', 'yZConstructionPlane', _rect(0, 0, 3.5, 0.75), ('one', '30 in'))
    expect['Rail'] = [0.75, 3.5, 30]

    _board(root, 'Drawer front', 'xZConstructionPlane', _rect(10, 0, 0.75, 6), ('sym', '18 in'))
    expect['Drawer front'] = [0.75, 6, 18]

    _board(root, 'Short wide', 'xYConstructionPlane', _rect(20, 0, 10, 0.75), ('one', '6 in'))
    expect['Short wide'] = [0.75, 10, 6]

    a = math.radians(30)
    ux, uy, vx, vy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    ox, w, t = 40, 4, 0.75
    _board(root, 'Rotated', 'xYConstructionPlane',
           [(ox, 0), (ox + w * ux, w * uy), (ox + w * ux + t * vx, w * uy + t * vy), (ox + t * vx, t * vy)],
           ('one', '12 in'))
    expect['Rotated'] = [0.75, 4, 12]

    _board(root, 'Two sided', 'xYConstructionPlane', _rect(50, 0, 2, 0.75), ('two', '4 in', '6 in'))
    expect['Two sided'] = [0.75, 2, 10]

    comp = _board(root, 'Chamfered rail', 'yZConstructionPlane', _rect(10, 0, 3.5, 0.75), ('one', '30 in'))
    edges = adsk.core.ObjectCollection.create()
    for e in comp.bRepBodies.item(0).edges:
        edges.add(e)
    ci = comp.features.chamferFeatures.createInput2()
    ci.chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, V('1/8 in'), False)
    comp.features.chamferFeatures.add(ci).name = 'Chamfered rail chamfer'
    expect['Chamfered rail'] = [0.75, 3.5, 30]

    # A shelf with a dado cut across it at mid-length: the cut must not change the read.
    comp = _board(root, 'Dadoed shelf', 'xYConstructionPlane', _rect(60, 0, 10, 0.75), ('one', '30 in'))
    sk = comp.sketches.add(comp.yZConstructionPlane)
    sk.name = 'Dadoed shelf dado'
    c1 = sk.modelToSketchSpace(P(0, 0.5 * I, 14.625 * I))
    c2 = sk.modelToSketchSpace(P(0, 1.0 * I, 15.375 * I))
    sk.sketchCurves.sketchLines.addTwoPointRectangle(c1, c2)
    cut = _extrude(comp, sk.profiles.item(0), ('one', '80 in'), 'Dadoed shelf',
                   adsk.fusion.FeatureOperations.CutFeatureOperation)
    expect['Dadoed shelf'] = [0.75, 10, 30]

    # A round dowel: no straight edge on its end face.
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'Dowel'
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = 'Dowel profile'
    sk.sketchCurves.sketchCircles.addByCenterRadius(P(80 * I, 0, 0), 0.5 * I)
    _extrude(comp, sk.profiles.item(0), ('one', '36 in'), 'Dowel')
    expect['Dowel'] = [1, 1, 36]

    # A panel sketched on its face, then extruded by its thickness: the length is still the extrusion.
    _board(root, 'Face panel', 'xYConstructionPlane', _rect(0, 20, 12, 20), ('one', '0.75 in'))
    expect['Face panel'] = [12, 20, 0.75]

    # Counter-example: a turned knob, revolved, with no extrusion to read.
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'Knob'
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = 'Knob profile'
    axis = sk.sketchCurves.sketchLines.addByTwoPoints(P(90 * I, 0, 0), P(90 * I, 2 * I, 0))
    axis.isConstruction = True
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P(90 * I, 0, 0), P(90.75 * I, 1.5 * I, 0))
    ri = comp.features.revolveFeatures.createInput(sk.profiles.item(0), axis,
                                                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, V('360 deg'))
    comp.features.revolveFeatures.add(ri).name = 'Knob revolve'
    expect['Knob'] = None

    put(design, 'grain_expect', expect)
    print('built | boards=' + str(len(expect)) + ' | dado_cut_health=' + str(cut.healthState)
          + ' | timeline=' + str(design.timeline.count))
