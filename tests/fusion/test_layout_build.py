"""Layout, step 1 of 3: build one part per placement case, and store what each should do.

The layout is a root sketch of points and construction lines, deliberately unconstrained so that
test_layout_move.py can translate all of it. For each part component the test stores:
  moves: whether its bodies should follow when the layout moves;
  tied:  whether tied_occurrences() (common.py) should call it tied.
They differ only for 'Loose top', a part whose sketch projects the layout but isn't constrained to
it: the test expects it to come apart, and the rebuild check to report it.
"""


def _top(root, name, layout_line, attach):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = name
    sk = comp.sketches.add(comp.xYConstructionPlane)
    sk.name = name + ' profile'
    pl = adsk.fusion.SketchLine.cast(sk.project2([layout_line], True)[0])
    a, b = pl.startSketchPoint, pl.endSketchPoint
    ax, ay, bx, by = a.geometry.x, a.geometry.y, b.geometry.x, b.geometry.y
    L = sk.sketchCurves.sketchLines
    gc = sk.geometricConstraints
    if attach:
        s1 = L.addByTwoPoints(P(bx, by, 0), P(bx, by + 5 * I, 0))
        s2 = L.addByTwoPoints(s1.endSketchPoint, P(ax, ay + 5 * I, 0))
        s3 = L.addByTwoPoints(s2.endSketchPoint, P(ax, ay, 0))
        gc.addCoincident(s1.startSketchPoint, b)
        gc.addCoincident(s3.endSketchPoint, a)
        gc.addPerpendicular(pl, s1)
        gc.addParallel(s2, pl)
        gc.addPerpendicular(pl, s3)
        d = sk.sketchDimensions.addDistanceDimension(
            s1.startSketchPoint, s1.endSketchPoint,
            adsk.fusion.DimensionOrientations.AlignedDimensionOrientation, P(bx + 1, by + 2, 0))
        d.parameter.expression = '5 in'
    else:
        # Lines started at the projected points, with no coincident constraints.
        s1 = L.addByTwoPoints(b, P(bx, by + 5 * I, 0))
        s2 = L.addByTwoPoints(s1.endSketchPoint, P(ax, ay + 5 * I, 0))
        L.addByTwoPoints(s2.endSketchPoint, a)
    ei = comp.features.extrudeFeatures.createInput(sk.profiles.item(0),
                                                    adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
    ei.setDistanceExtent(False, V('1 in'))
    comp.features.extrudeFeatures.add(ei).name = name + ' extrude'
    return occ, sk.isFullyConstrained


def main():
    design = scratch(require_empty=True)
    design.fusionUnitsManager.distanceDisplayUnits = adsk.fusion.DistanceUnits.InchDistanceUnits
    root = design.rootComponent
    G = adsk.fusion.JointGeometry.createByPoint
    expect = {}

    lay = root.sketches.add(root.xYConstructionPlane)
    lay.name = 'Layout'
    pt = lambda x, y: lay.sketchPoints.add(P(x * I, y * I, 0))

    def line(x0, y0, x1, y1):
        ln = lay.sketchCurves.sketchLines.addByTwoPoints(P(x0 * I, y0 * I, 0), P(x1 * I, y1 * I, 0))
        ln.isConstruction = True
        return ln

    # Joints to layout points; two copies of one part
    leg1 = new_part(root, 'Leg')
    rigid_joint(root, leg1, G(pt(60, 0)), 'Leg 1 to layout')
    leg2 = root.occurrences.addExistingComponent(leg1.component, adsk.core.Matrix3D.create())
    rigid_joint(root, leg2, G(pt(70, 0)), 'Leg 2 to layout')
    expect['Leg'] = {'moves': True, 'tied': True}

    # A joint to a tied part
    bracket = new_part(root, 'Bracket', 0.5)
    rigid_joint(root, bracket, origin_geom(leg1), 'Bracket to Leg')
    expect['Bracket'] = {'moves': True, 'tied': True}

    # A rectangular pattern of a jointed part
    slat = new_part(root, 'Slat')
    rigid_joint(root, slat, G(pt(60, 20)), 'Slat to layout')
    coll = adsk.core.ObjectCollection.create()
    coll.add(slat)
    pi = root.features.rectangularPatternFeatures.createInput(
        coll, root.xConstructionAxis, V('3'), V('4 in'), adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
    pi.quantityTwo = V('1')
    root.features.rectangularPatternFeatures.add(pi).name = 'Slat pattern'
    expect['Slat'] = {'moves': True, 'tied': True}

    # A sketch projected from the layout: constrained to it, and not
    top, top_fc = _top(root, 'Top', line(85, 20, 95, 20), True)
    expect['Top'] = {'moves': True, 'tied': True}
    loose_top, loose_top_fc = _top(root, 'Loose top', line(85, 40, 95, 40), False)
    expect['Loose top'] = {'moves': False, 'tied': True, 'rebuild_problem': True}

    # Fixed coordinates
    loose = new_part(root, 'Loose', 1, (100, 0, 0))
    expect['Loose'] = {'moves': False, 'tied': False}

    # A suppressed joint
    ghost = new_part(root, 'Ghost', 0.5)
    gj = rigid_joint(root, ghost, G(pt(80, 20)), 'Ghost to layout')
    gj.timelineObject.isSuppressed = True
    expect['Ghost'] = {'moves': False, 'tied': False}

    # A joint to a joint origin on the layout
    joi = root.jointOrigins.createInput(G(pt(0, -30)))
    jo = root.jointOrigins.add(joi)
    jo.name = 'Post origin'
    post = new_part(root, 'Post')
    rigid_joint(root, post, jo, 'Post to joint origin')
    expect['Post'] = {'moves': True, 'tied': True}

    # As-built rigid joints: to a tied part, and to a part at fixed coordinates
    cap = new_part(root, 'Cap', 0.5, (70, 3, 0))
    cap.isGroundToParent = False
    abi = root.asBuiltJoints.createInput(cap, leg2, None)
    abi.setAsRigidJointMotion()
    root.asBuiltJoints.add(abi).name = 'Cap as-built to Leg'
    expect['Cap'] = {'moves': False, 'tied': False}  # as-built joints don't tie [observed 2026-12-22]
    lid = new_part(root, 'Lid', 0.5, (100, 3, 0))
    lid.isGroundToParent = False
    abi = root.asBuiltJoints.createInput(lid, loose, None)
    abi.setAsRigidJointMotion()
    root.asBuiltJoints.add(abi).name = 'Lid as-built to Loose'
    expect['Lid'] = {'moves': False, 'tied': False}

    # Rigid groups: with a tied member, and with none
    rail = new_part(root, 'Rail')
    rigid_joint(root, rail, G(pt(20, -30)), 'Rail to layout')
    rung = new_part(root, 'Rung', 0.5, (20, -27, 0))
    rung.isGroundToParent = False
    rg = adsk.core.ObjectCollection.create()
    rg.add(rail)
    rg.add(rung)
    root.rigidGroups.add(rg, False).name = 'Rail and rung'
    expect['Rail'] = {'moves': True, 'tied': True}
    expect['Rung'] = {'moves': False, 'tied': False}  # rigid groups don't tie [observed 2026-12-22]
    plank = new_part(root, 'Plank', 0.5, (30, -27, 0))
    batten = new_part(root, 'Batten', 0.5, (32, -27, 0))
    rg = adsk.core.ObjectCollection.create()
    rg.add(plank)
    rg.add(batten)
    root.rigidGroups.add(rg, False).name = 'Plank and batten'
    expect['Plank'] = {'moves': False, 'tied': False}
    expect['Batten'] = {'moves': False, 'tied': False}

    # A circular pattern of a jointed part, about the root Z axis
    spoke = new_part(root, 'Spoke', 0.5)
    rigid_joint(root, spoke, G(pt(0, -50)), 'Spoke to layout')
    coll = adsk.core.ObjectCollection.create()
    coll.add(spoke)
    ci = root.features.circularPatternFeatures.createInput(coll, root.zConstructionAxis)
    ci.quantity = V('3')
    ci.totalAngle = V('360 deg')
    root.features.circularPatternFeatures.add(ci).name = 'Spoke pattern'
    expect['Spoke'] = {'moves': True, 'tied': True}

    # A mirror of a jointed part, across the root YZ plane. Mirrors aren't part of 0.1.0: the copy
    # follows the layout, but the check must report it as not tied.
    wing = new_part(root, 'Wing', 0.5)
    rigid_joint(root, wing, G(pt(40, -30)), 'Wing to layout')
    coll = adsk.core.ObjectCollection.create()
    coll.add(wing)
    mi = root.features.mirrorFeatures.createInput(coll, root.yZConstructionPlane)
    root.features.mirrorFeatures.add(mi).name = 'Wing mirror'
    expect['Wing'] = {'moves': True, 'tied': True}
    mirrored = [o.component.name for o in root.occurrences
                if o.component.name != 'Wing' and o.component.name.startswith('Wing')]
    for name in mirrored:
        expect[name] = {'moves': True, 'tied': False}

    # Subassemblies: a jointed subassembly holding a part, and a fixed one holding a part jointed to the layout
    sub = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    sub.component.name = 'Sub'
    new_part(sub.component, 'Child', 0.5)
    rigid_joint(root, sub, G(pt(60, -30)), 'Sub to layout')
    expect['Child'] = {'moves': True, 'tied': True}
    m = adsk.core.Matrix3D.create()
    m.translation = adsk.core.Vector3D.create(80 * I, -30 * I, 0)
    sub2 = root.occurrences.addNewComponent(m)
    sub2.component.name = 'Fixed sub'
    kid = new_part(sub2.component, 'Kid', 0.5)
    kid.isGroundToParent = False
    kid_proxy = kid.createForAssemblyContext(sub2)
    ji = root.joints.createInput(origin_geom(kid_proxy), G(pt(80, -40)))
    ji.setAsRigidJointMotion()
    root.joints.add(ji).name = 'Kid to layout'
    expect['Kid'] = {'moves': True, 'tied': True}

    put(design, 'layout_expect', expect)
    bad = [design.timeline.item(i).name for i in range(design.timeline.count)
           if design.timeline.item(i).healthState not in (HEALTHY, adsk.fusion.FeatureHealthStates.SuppressedFeatureHealthState)]
    print('built | parts=' + str(len(expect)) + ' | mirrored=' + ','.join(mirrored)
          + ' | top_fully_constrained=' + str(top_fc) + ' | loose_top_fully_constrained=' + str(loose_top_fc)
          + ' | unhealthy=' + (','.join(bad) or 'none') + ' | occurrences=' + str(root.allOccurrences.count))
