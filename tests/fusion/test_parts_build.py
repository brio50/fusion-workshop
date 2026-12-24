"""Parts list, step 1 of 2: build a small model to list. Run test_parts_check.py next, in a separate call.

Parts: a rail used twice, a shelf with sizes that need rounding, two drawer sides inside a drawer
subassembly, and a revolved knob with no extrusion. Hardware: three inserts. A reference sofa with a
part inside it, both to be left out.
"""


def _board(parent_comp, name, plane_name, w_in, t_in, length_in, x_in=0.0):
    occ = parent_comp.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    sk = comp.sketches.add(getattr(comp, plane_name))
    sk.name = name + ' profile'
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P(x_in * I, 0, 0), P((x_in + w_in) * I, t_in * I, 0))
    ei = comp.features.extrudeFeatures.createInput(sk.profiles.item(0),
                                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setDistanceExtent(False, V('%r in' % length_in))
    comp.features.extrudeFeatures.add(ei).name = name + ' extrude'
    return occ


def main():
    design = scratch(require_empty=True)
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.InchDistanceUnits
    root = design.rootComponent

    rail = _board(root, 'Rail', 'yZConstructionPlane', 3.5, 0.75, 30)
    root.occurrences.addExistingComponent(rail.component, adsk.core.Matrix3D.create())
    _board(root, 'Shelf', 'xYConstructionPlane', 10.03, 0.74, 17.53, x_in=20)

    drawer = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    drawer.component.name = 'Drawer'
    side = _board(drawer.component, 'Drawer side', 'xZConstructionPlane', 4, 0.5, 12, x_in=40)
    drawer.component.occurrences.addExistingComponent(side.component, adsk.core.Matrix3D.create())

    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = 'Knob'
    sk = comp.sketches.add(comp.xZConstructionPlane)
    sk.name = 'Knob profile'
    axis = sk.sketchCurves.sketchLines.addByTwoPoints(P(60 * I, 0, 0), P(60 * I, 2 * I, 0))
    axis.isConstruction = True
    sk.sketchCurves.sketchLines.addTwoPointRectangle(P(60 * I, 0, 0), P(60.75 * I, 1.5 * I, 0))
    ri = comp.features.revolveFeatures.createInput(sk.profiles.item(0), axis,
                                                   adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ri.setAngleExtent(False, V('360 deg'))
    comp.features.revolveFeatures.add(ri).name = 'Knob revolve'

    insert = new_part(root, 'Hardware: 1/4-20 insert', 0.5, (70, 0, 0))
    for _ in range(2):
        root.occurrences.addExistingComponent(insert.component, adsk.core.Matrix3D.create())

    sofa = new_part(root, 'Reference: Sofa', 2, (80, 0, 0))
    new_part(sofa.component, 'Cushion', 1, (80, 0, 2))

    print('built | occurrences=%d | timeline=%d' % (root.allOccurrences.count, design.timeline.count))
