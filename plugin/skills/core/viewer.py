"""The 3D view of a model: one HTML file that opens in any web browser, with no library and no internet.

Runs inside Fusion, in Fusion's own Python, with the standard library only (see SKILL.md, "Writing the check").
It reads the visible bodies of the named design model as triangle meshes and edges, and writes them into a page
with a small WebGL viewer: turn, zoom and pan; Iso, Front, Side, Top and Bottom views; shaded, shaded with
edges, hidden line and wireframe; perspective or orthographic; the model's components listed as in Fusion's
browser, each shown or hidden; each body as see-through as it is in Fusion.

The page is viewer.html, beside this file, with its styles in viewer.css and its script in viewer.js; the page
written puts both inline, so it is one file. Load this file with exec, setting __file__ to its path so it finds
them, then call main() with the project's prototype folder, as an absolute path, and the design
model's name (doc.dataFile.name). It finds that model among the open documents, so it needn't be the active one:

    def run(_context: str):
        f = '<this skill folder>/viewer.py'
        ns = {'__name__': 'fusion_workshop_viewer', '__file__': f}
        exec(compile(open(f).read(), f, 'exec'), ns)
        ns['main']('/path/to/project/prototype/', '<model name>')

It changes nothing in the design, so run it with readOnly: true.
"""
import html
import itertools
import json
import os

import adsk.core
import adsk.fusion

# Display colours for wood appearances, which are textures with no flat colour in Fusion. Approximate.
WOODS = {'walnut': (0.42, 0.27, 0.19), 'cherry': (0.62, 0.36, 0.24), 'oak': (0.70, 0.55, 0.36),
         'maple': (0.85, 0.74, 0.56), 'pine': (0.86, 0.71, 0.48), 'ash': (0.80, 0.70, 0.54),
         'birch': (0.87, 0.77, 0.60), 'mahogany': (0.50, 0.25, 0.17), 'bamboo': (0.85, 0.71, 0.48)}
DEFAULT = {'part': (0.70, 0.55, 0.38), 'hardware': (0.60, 0.63, 0.65), 'reference': (0.75, 0.75, 0.75)}
# Appearance properties that hold a flat colour, in the order they are tried. Seen in Fusion 2707.1.38:
# "Leather - Green" has opaque_albedo, "Steel - Satin" has metal_f0, "Walnut" has neither.
COLOUR_PROPS = ('opaque_albedo', 'metal_f0', 'generic_diffuse', 'transparent_color')
# The page, its styles and its WebGL viewer. page_of() puts the last two inline and fills in __TITLE__, __INFO__
# and __MESH__. __file__ is this file's path: the caller sets it when it loads this file with exec.
HERE = os.path.dirname(__file__)
PAGE, STYLES, SCRIPT = (os.path.join(HERE, 'viewer.' + ext) for ext in ('html', 'css', 'js'))
SCALE = {adsk.fusion.DistanceUnits.InchDistanceUnits: (1 / 2.54, 'inches'),
         adsk.fusion.DistanceUnits.MillimeterDistanceUnits: (10.0, 'millimetres')}


def kind_of(occ):
    """'reference', 'hardware' or 'part', from the occurrence's component and the ones it sits inside. Only picks
    a default colour: the page lists components as Fusion does."""
    while occ:
        name = occ.component.name
        if name.startswith('Reference:'):
            return 'reference'
        if name.startswith('Hardware:'):
            return 'hardware'
        occ = occ.assemblyContext
    return 'part'


def colour_of(body, kind):
    """(appearance name, [r, g, b]) for a body, from its appearance where it has a flat colour."""
    a = body.appearance
    if a is None:
        return '', list(DEFAULT[kind])
    for pid in COLOUR_PROPS:
        p = adsk.core.ColorProperty.cast(a.appearanceProperties.itemById(pid))
        if p and p.value:
            c = p.value
            return a.name, [round(c.red / 255, 3), round(c.green / 255, 3), round(c.blue / 255, 3)]
    for word, rgb in WOODS.items():
        if word in a.name.lower():
            return a.name, list(rgb)
    return a.name, list(DEFAULT[kind])


def mesh_of(body, scale):
    """pos, nrm, idx and edges (pairs of points, flat) of a body in the design's units, world coordinates."""
    calc = body.meshManager.createMeshCalculator()
    calc.setQuality(adsk.fusion.TriangleMeshQualityOptions.NormalQualityTriangleMesh)
    m = calc.calculate()
    pos = [round(v * scale, 4) for v in m.nodeCoordinatesAsFloat]
    nrm = [round(v, 3) for v in m.normalVectorsAsFloat]
    idx = list(m.nodeIndices)
    edges = []
    for e in body.edges:
        ok, t0, t1 = e.evaluator.getParameterExtents()
        ok2, pts = e.evaluator.getStrokes(t0, t1, 0.01)
        if not (ok and ok2):
            raise RuntimeError('could not read an edge of ' + body.name)
        for a, b in itertools.pairwise(pts):
            edges += [round(v * scale, 4) for v in (a.x, a.y, a.z, b.x, b.y, b.z)]
    return pos, nrm, idx, edges


def path_of(occ):
    """The component names from the top of the design down to the occurrence's, and the occurrence names."""
    comps, occs = [], []
    while occ:
        comps.insert(0, occ.component.name)
        occs.insert(0, occ.name)
        occ = occ.assemblyContext
    return comps, occs


def bodies_of(design):
    """(kind, component path, occurrence path, body) for every visible body, root bodies first, in root context."""
    root = design.rootComponent
    out = [('part', [root.name], [root.name], b) for b in root.bRepBodies if b.isVisible]
    for occ in root.allOccurrences:
        for b in occ.bRepBodies:
            if b.isVisible:
                out.append((kind_of(occ), *path_of(occ), b))
    return out


def model_data(design, title, version, fusion):
    """The data the page draws, as a dict."""
    units = design.fusionUnitsManager.distanceDisplayUnits
    if units not in SCALE:
        raise ValueError('the design uses units other than inches or millimetres: ask the user')
    scale, unit_name = SCALE[units]
    parts = []
    for kind, comps, occs, body in bodies_of(design):
        pos, nrm, idx, edges = mesh_of(body, scale)
        appearance, colour = colour_of(body, kind)
        # visibleOpacity: what Fusion shows, read from the body in its occurrence (see SKILL.md, reference shapes).
        parts.append({'name': comps[-1], 'path': comps, 'occs': occs, 'kind': kind, 'appearance': appearance,
                      'color': colour, 'opacity': round(body.visibleOpacity, 3),
                      'pos': pos, 'nrm': nrm, 'idx': idx, 'edges': edges})
    if not parts:
        raise ValueError('the design has no visible bodies')
    return {'model': title, 'version': version, 'fusion': fusion, 'units': unit_name, 'parts': parts}


def page_of(data):
    """The HTML page, the data embedded in it."""
    blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    def read(path):
        with open(path, encoding='utf-8') as f:
            return f.read()
    page = (read(PAGE).replace('<link rel="stylesheet" href="viewer.css">', '<style>\n' + read(STYLES) + '</style>')
            .replace('<script src="viewer.js"></script>', '<script>\n' + read(SCRIPT) + '</script>'))
    return (page.replace('__TITLE__', html.escape(data['model']))
            .replace('__INFO__', html.escape(f"Version {data['version']} · Fusion {data['fusion']} · {data['units']}"))
            .replace('__MESH__', blob))


def write(design, path, title, version, fusion):
    """Write the page to path. Returns (bytes, bodies, triangles)."""
    data = model_data(design, title, version, fusion)
    text = page_of(data)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return len(text.encode('utf-8')), len(data['parts']), sum(len(p['idx']) // 3 for p in data['parts'])


def find_model(app, model):
    """The open, saved Fusion design whose file is named model, whichever document is active. Raises if not one."""
    found = []
    for doc in app.documents:
        if doc.dataFile is not None and doc.dataFile.name == model:
            found.append(doc)
    if not found:
        raise LookupError(f'no saved model named {model!r} is open: open it in Fusion, or save it first')
    if len(found) > 1:
        raise LookupError(f'{len(found)} open documents are named {model!r}: ask the user which one')
    fd = adsk.fusion.FusionDocument.cast(found[0])
    if fd is None:
        raise TypeError(f'{model!r} is not a Fusion design')
    return found[0], fd


def main(folder, model):
    """Write <folder>/<model>-3d.html for the open design model named model and print one report line."""
    app = adsk.core.Application.get()
    doc, fd = find_model(app, model)
    name = doc.dataFile.name
    path = os.path.join(folder, name + '-3d.html')
    size, bodies, triangles = write(fd.design, path, name, doc.dataFile.versionNumber, app.version)
    print(f'viewer | {path} | bytes={size} | bodies={bodies} | triangles={triangles} | modified={doc.isModified}')
