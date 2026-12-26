"""The 3D view (plugin/skills/core/viewer.py), run on the parts-list model: after test_parts_build.py and test_parts_check.py.

Checks which bodies it draws and as what kind, their positions against Fusion's own bounding boxes in inches and
in millimetres, each body's component path and Fusion opacity, that a hidden part is left out, that the page's data reads back unchanged, and that main() refuses
the active unsaved scratch design and a name that isn't open: it finds the model by name, not by the active tab. It sets the units and hides a part for a moment, so it isn't read-only; it puts both back.
"""
import os
import re
import tempfile

# Bodies by component name, worked by hand from test_parts_build: (kind, count)
BODIES = {'Rail': ('part', 2), 'Shelf': ('part', 1), 'Drawer side': ('part', 2), 'Knob': ('part', 1),
          'Hardware: 1/4-20 insert': ('hardware', 3), 'Reference: Sofa': ('reference', 1), 'Cushion': ('reference', 1)}


def _viewer():
    f = os.path.normpath(os.path.join(TEST_DIR, '..', '..', 'plugin', 'skills', 'core', 'viewer.py'))
    ns = {'__name__': 'fusion_workshop_viewer', '__file__': f}
    exec(compile(open(f).read(), f, 'exec'), ns)
    return ns


def _bounds(pos):
    return [min(pos[k::3]) for k in range(3)] + [max(pos[k::3]) for k in range(3)]


def _boxes(design, scale):
    """Fusion's bounding box of every visible body, in the viewer's order, in the design's units."""
    out = []
    for occ in design.rootComponent.allOccurrences:
        for b in occ.bRepBodies:
            if b.isVisible:
                bb = b.boundingBox
                out.append([v * scale for v in (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z,
                                                bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)])
    return out


def _check_parts(results, label, data, boxes, tolerance):
    names = {}
    for p in data['parts']:
        names.setdefault(p['name'], []).append(p['kind'])
    got = {n: (k[0], len(k)) for n, k in names.items()}
    results.append((got == BODIES, label + ' | bodies and kinds | %s' % sorted(got.items())))
    off = max(max(abs(a - b) for a, b in zip(_bounds(p['pos']), box)) for p, box in zip(data['parts'], boxes))
    results.append((len(boxes) == len(data['parts']) and off <= tolerance,
                    label + ' | positions match Fusion bounding boxes | worst=%.4f | tolerance=%.4f' % (off, tolerance)))
    ok = all(len(p['idx']) % 3 == 0 and max(p['idx']) < len(p['pos']) // 3 and len(p['nrm']) == len(p['pos'])
             and len(p['edges']) % 6 == 0 and p['edges'] for p in data['parts'])
    results.append((ok, label + ' | triangles, normals and edges well formed'))


def main():
    design = scratch()
    v = _viewer()
    D = adsk.fusion.DistanceUnits
    results = []

    design.fusionUnitsManager.distanceDisplayUnits = D.InchDistanceUnits
    data = v['model_data'](design, 'Test', 'unsaved', app().version)
    # The revolved knob is meshed with flat facets, so its mesh may sit inside the true bounding box by a little.
    _check_parts(results, 'inches', data, _boxes(design, 1 / 2.54), 0.01)
    results.append((data['units'] == 'inches', 'inches | units label | %s' % data['units']))

    design.fusionUnitsManager.distanceDisplayUnits = D.MillimeterDistanceUnits
    mm = v['model_data'](design, 'Test', 'unsaved', app().version)
    _check_parts(results, 'millimetres', mm, _boxes(design, 10), 0.25)
    design.fusionUnitsManager.distanceDisplayUnits = D.InchDistanceUnits

    # Component paths as in Fusion's browser, and opacity as Fusion shows it: the sofa see-through for a moment.
    sofa = [o for o in design.rootComponent.allOccurrences if o.component.name == 'Reference: Sofa'][0]
    sofa.component.bRepBodies.item(0).opacity = 0.35
    seen = v['model_data'](design, 'Test', 'unsaved', app().version)
    sofa.component.bRepBodies.item(0).opacity = 1.0
    paths = sorted({' / '.join(p['path']) for p in seen['parts']})
    want = ['Drawer / Drawer side', 'Hardware: 1/4-20 insert', 'Knob', 'Rail', 'Reference: Sofa',
            'Reference: Sofa / Cushion', 'Shelf']
    results.append((paths == want, 'component paths | %s' % paths))
    sides = {'/'.join(p['occs']) for p in seen['parts'] if p['name'] == 'Drawer side'}
    results.append((len(sides) == 2, 'two drawer side occurrences told apart | %s' % sorted(sides)))
    opac = {p['name']: p['opacity'] for p in seen['parts']}
    results.append((opac['Reference: Sofa'] == 0.35 and all(o == 1 for n, o in opac.items() if n != 'Reference: Sofa'),
                    'opacity as Fusion shows it | %s' % sorted(opac.items())))

    knob = [o for o in design.rootComponent.allOccurrences if o.component.name == 'Knob'][0]
    knob.isLightBulbOn = False
    hidden = v['model_data'](design, 'Test', 'unsaved', app().version)
    knob.isLightBulbOn = True
    results.append(('Knob' not in [p['name'] for p in hidden['parts']] and len(hidden['parts']) == len(data['parts']) - 1,
                    'hidden part left out | bodies=%d' % len(hidden['parts'])))

    path = os.path.join(tempfile.gettempdir(), 'fusion_workshop_test_viewer.html')
    size, bodies, triangles = v['write'](design, path, 'Test </script> & co', 'unsaved', app().version)
    text = open(path, encoding='utf-8').read()
    os.remove(path)
    blob = re.search(r'<script type="application/json" id="mesh">(.*?)</script>', text, re.S).group(1)
    back = json.loads(blob)
    results.append((back['parts'] == data['parts'] and back['model'] == 'Test </script> & co',
                    'page data reads back unchanged | bytes=%d | bodies=%d | triangles=%d' % (size, bodies, triangles)))
    results.append(('<title>Test &lt;/script&gt; &amp; co</title>' in text, 'title escaped in the page'))

    # main() finds the model by its saved file's name among the open documents, never by which one is active.
    # The scratch design is active and unsaved, so neither its tab name nor a name that isn't open may be drawn.
    for label, name in (('active unsaved scratch, by its tab name', app().activeDocument.name),
                        ('name not open', 'fusion_workshop_no_such_model')):
        try:
            v['main'](tempfile.gettempdir(), name)
            results.append((False, label + ' | expected a refusal'))
        except Exception as e:
            results.append(('no saved model named' in str(e), label + ' | refused | %s' % e))
    report(results)
