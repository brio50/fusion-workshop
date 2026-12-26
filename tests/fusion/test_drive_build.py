"""Parameters, step 1 of 3: build one part per case. Run test_drive_try.py next, in a separate call.

size and tall drive the block; hole moves a hole inside it, so its box and volume stay the same; idle
drives nothing; count sets a distance that is zero at a count of one, which Fusion can't solve; bays sets
one measured from the end of its row, which is never zero.
"""


def main():
    design = scratch(require_empty=True)
    params = design.userParameters
    for name, expr, units, comment in [('size', '3 in', 'in', 'Block width and depth'),
                                       ('tall', '2 in', 'in', 'Block height'),
                                       ('hole', '1 in', 'in', 'Hole position'),
                                       ('idle', '5 in', 'in', 'Drives nothing'),
                                       ('count', '2', '', 'Zero distance at one'),
                                       ('bays', '2', '', 'Never a zero distance')]:
        params.add(name, V(expr), units, comment)
    A = adsk.fusion.DimensionOrientations
    new_body = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
    occ = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'Block'
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = 'Block profile'
    lines = sk.sketchCurves.sketchLines.addTwoPointRectangle(P(0, 0, 0), P(3 * I, 3 * I, 0))
    gc, dims = sk.geometricConstraints, sk.sketchDimensions
    gc.addCoincident(lines.item(0).startSketchPoint, sk.originPoint)
    for i, line in enumerate(lines):
        (gc.addVertical if i % 2 else gc.addHorizontal)(line)
    for i in (0, 1):
        line = lines.item(i)
        dims.addDistanceDimension(line.startSketchPoint, line.endSketchPoint, A.AlignedDimensionOrientation,
                                  P(1 + i, 1, 0)).parameter.expression = 'size'
    circle = sk.sketchCurves.sketchCircles.addByCenterRadius(P(1 * I, 1 * I, 0), 0.25 * I)
    dims.addDiameterDimension(circle, P(2, 2, 0)).parameter.expression = '0.5 in'
    for way in (A.HorizontalDimensionOrientation, A.VerticalDimensionOrientation):
        dims.addDistanceDimension(sk.originPoint, circle.centerSketchPoint, way, P(1, 1, 0)).parameter.expression = 'hole'
    ring = max(sk.profiles, key=lambda p: p.areaProperties().area)
    ei = comp.features.extrudeFeatures.createInput(ring, new_body)
    ei.setDistanceExtent(False, V('tall'))
    comp.features.extrudeFeatures.add(ei).name = 'Block extrude'

    for name, expr in (('Row', '(count - 1) * 1 in'), ('Row from its end', '6 in / (bays + 1)')):
        row = comp.sketches.add(comp.xYConstructionPlane)
        row.name = name
        line = row.sketchCurves.sketchLines.addByTwoPoints(P(0, 0, 0), P(1 * I, 0, 0))
        row.geometricConstraints.addCoincident(line.startSketchPoint, row.originPoint)
        row.geometricConstraints.addHorizontal(line)
        row.sketchDimensions.addDistanceDimension(line.startSketchPoint, line.endSketchPoint,
                                                  A.AlignedDimensionOrientation, P(1, 1, 0)).parameter.expression = expr
    if not all(s.isFullyConstrained for s in comp.sketches):
        raise Exception('a sketch is not fully constrained')
    print('built | parameters=%d | timeline=%d' % (params.count, design.timeline.count))
