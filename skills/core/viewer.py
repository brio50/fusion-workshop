"""The 3D view of a model: one HTML file that opens in any web browser, with no library and no internet.

Runs inside Fusion, in Fusion's own Python, with the standard library only (see SKILL.md, "Writing the check").
It reads the visible bodies of the active design as triangle meshes and edges, and writes them into a page
with a small WebGL viewer: turn, zoom and pan; Iso, Front, Side, Top and Bottom views; shaded, shaded with
edges, hidden line and wireframe; perspective or orthographic; reference shapes see-through, and switchable.

Load it with exec, then call main() with the project's prototype folder, as an absolute path:

    def run(_context: str):
        f = '<this skill folder>/viewer.py'
        ns = {'__name__': 'fusion_workshop_viewer'}
        exec(compile(open(f).read(), f, 'exec'), ns)
        ns['main']('/path/to/project/prototype/')

It changes nothing in the design, so run it with readOnly: true.
"""
import html
import json
import os

import adsk.core
import adsk.fusion

# Display colours for wood appearances, which are textures with no flat colour in Fusion. Approximate.
WOODS = {'walnut': (0.42, 0.27, 0.19), 'cherry': (0.62, 0.36, 0.24), 'oak': (0.70, 0.55, 0.36),
         'maple': (0.85, 0.74, 0.56), 'pine': (0.86, 0.71, 0.48), 'ash': (0.80, 0.70, 0.54),
         'birch': (0.87, 0.77, 0.60), 'mahogany': (0.50, 0.25, 0.17)}
DEFAULT = {'part': (0.70, 0.55, 0.38), 'hardware': (0.60, 0.63, 0.65), 'reference': (0.75, 0.75, 0.75)}
# Appearance properties that hold a flat colour, in the order they are tried. Seen in Fusion 2707.1.38:
# "Leather - Green" has opaque_albedo, "Steel - Satin" has metal_f0, "Walnut" has neither.
COLOUR_PROPS = ('opaque_albedo', 'metal_f0', 'generic_diffuse', 'transparent_color')
SCALE = {adsk.fusion.DistanceUnits.InchDistanceUnits: (1 / 2.54, 'inches'),
         adsk.fusion.DistanceUnits.MillimeterDistanceUnits: (10.0, 'millimetres')}


def kind_of(occ):
    """'reference', 'hardware' or 'part', from the occurrence's component and the ones it sits inside."""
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
            raise Exception('could not read an edge of ' + body.name)
        for a, b in zip(pts, pts[1:]):
            edges += [round(v * scale, 4) for v in (a.x, a.y, a.z, b.x, b.y, b.z)]
    return pos, nrm, idx, edges


def bodies_of(design):
    """(kind, component name, body) for every visible body, root bodies first, in root context."""
    root = design.rootComponent
    out = [('part', root.name, b) for b in root.bRepBodies if b.isVisible]
    for occ in root.allOccurrences:
        for b in occ.bRepBodies:
            if b.isVisible:
                out.append((kind_of(occ), occ.component.name, b))
    return out


def model_data(design, title, version, fusion):
    """The data the page draws, as a dict."""
    units = design.fusionUnitsManager.distanceDisplayUnits
    if units not in SCALE:
        raise ValueError('the design uses units other than inches or millimetres: ask the user')
    scale, unit_name = SCALE[units]
    parts = []
    for kind, name, body in bodies_of(design):
        pos, nrm, idx, edges = mesh_of(body, scale)
        appearance, colour = colour_of(body, kind)
        parts.append({'name': name, 'kind': kind, 'appearance': appearance, 'color': colour,
                      'pos': pos, 'nrm': nrm, 'idx': idx, 'edges': edges})
    if not parts:
        raise ValueError('the design has no visible bodies')
    return {'model': title, 'version': version, 'fusion': fusion, 'units': unit_name, 'parts': parts}


def page_of(data):
    """The HTML page, the data embedded in it."""
    blob = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    return (PAGE.replace('__TITLE__', html.escape(data['model'] + ': 3D view'))
            .replace('__INFO__', html.escape('Version %s · Fusion %s · %s' % (data['version'], data['fusion'], data['units'])))
            .replace('__MESH__', blob))


def write(design, path, title, version, fusion):
    """Write the page to path. Returns (bytes, bodies, triangles)."""
    data = model_data(design, title, version, fusion)
    text = page_of(data)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return len(text.encode('utf-8')), len(data['parts']), sum(len(p['idx']) // 3 for p in data['parts'])


def main(folder):
    """Write <folder>/<model name>-3d.html for the active design model and print one report line."""
    app = adsk.core.Application.get()
    doc = app.activeDocument
    fd = adsk.fusion.FusionDocument.cast(doc)
    if fd is None:
        raise Exception('the active document is not a Fusion design')
    if doc.dataFile is None:
        raise Exception('the model is not saved yet: the 3D view is named after the saved model')
    name = doc.dataFile.name
    path = os.path.join(folder, name + '-3d.html')
    size, bodies, triangles = write(fd.design, path, name, doc.dataFile.versionNumber, app.version)
    print('viewer | %s | bytes=%d | bodies=%d | triangles=%d | modified=%s'
          % (path, size, bodies, triangles, doc.isModified))


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
  html, body { margin: 0; height: 100%; background: #f4f2ee; font: 14px/1.4 system-ui, sans-serif; color: #2b2622; }
  canvas { display: block; width: 100%; height: 100%; touch-action: none; cursor: grab; }
  #panel { position: absolute; top: 12px; left: 12px; background: rgba(255,255,255,0.92); padding: 10px 12px;
           border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,0.15); max-width: 320px; }
  #panel h1 { font-size: 15px; margin: 0 0 4px; }
  #panel p { margin: 4px 0; color: #5c544c; font-size: 12px; }
  #panel button { margin: 4px 4px 0 0; padding: 3px 8px; font: inherit; font-size: 12px; cursor: pointer; }
  #panel fieldset { border: 0; margin: 6px 0 0; padding: 0; font-size: 13px; }
  #panel legend { font-size: 12px; color: #5c544c; padding: 0; }
  #panel fieldset label { margin-right: 8px; white-space: nowrap; }
  #panel > label { display: block; margin-top: 6px; font-size: 13px; }
  #key span { white-space: nowrap; margin-right: 8px; }
  .sw { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 4px; vertical-align: -1px; }
</style>
</head>
<body>
<canvas id="c"></canvas>
<div id="panel">
  <h1>__TITLE__</h1>
  <p>__INFO__</p>
  <p>Drag to turn &middot; scroll to zoom &middot; shift-drag or right-drag to pan</p>
  <div>
    <button data-view="iso">Iso</button><button data-view="front">Front</button><button data-view="side">Side</button>
    <button data-view="top">Top</button><button data-view="bottom">Bottom</button>
  </div>
  <fieldset><legend>Display</legend>
    <label><input type="radio" name="mode" value="shaded" checked> Shaded</label>
    <label><input type="radio" name="mode" value="edges"> Shaded + edges</label><br>
    <label><input type="radio" name="mode" value="hidden"> Hidden line</label>
    <label><input type="radio" name="mode" value="wire"> Wireframe</label>
  </fieldset>
  <fieldset><legend>Projection</legend>
    <label><input type="radio" name="proj" value="persp" checked> Perspective</label>
    <label><input type="radio" name="proj" value="ortho"> Orthographic</label>
  </fieldset>
  <label id="refrow"><input type="checkbox" id="ref" checked> <span id="refname">Reference shapes</span> (see-through)</label>
  <p id="key"></p>
  <p>Hidden line shows edges hidden behind other parts in light grey.</p>
</div>
<script type="application/json" id="mesh">__MESH__</script>
<script>
"use strict";
const data = JSON.parse(document.getElementById('mesh').textContent);
const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl', { antialias: true });
function fail(msg) { document.body.insertAdjacentHTML('beforeend', '<p style="position:absolute;top:50%;width:100%;text-align:center">' + msg + '</p>'); throw new Error(msg); }
if (!gl) fail('This browser has WebGL turned off.');
const big = data.parts.some(p => p.pos.length / 3 > 65535);
if (big && !gl.getExtension('OES_element_index_uint')) fail('This model is too detailed for this browser.');

const VS = `attribute vec3 p; attribute vec3 n; uniform mat4 mvp; varying vec3 vn;
void main() { vn = n; gl_Position = mvp * vec4(p, 1.0); }`;
const FS = `precision mediump float; varying vec3 vn; uniform vec3 color; uniform float alpha; uniform float lit;
void main() {
  vec3 nn = normalize(vn);
  float d = 0.35 + 0.5 * max(dot(nn, normalize(vec3(0.4, -0.7, 0.9))), 0.0) + 0.25 * max(dot(nn, normalize(vec3(-0.6, 0.5, -0.3))), 0.0);
  gl_FragColor = vec4(lit > 0.5 ? color * d : color, alpha);
}`;
function shader(type, src) {
  const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
  return s;
}
const prog = gl.createProgram();
gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
gl.linkProgram(prog); gl.useProgram(prog);
const aP = gl.getAttribLocation(prog, 'p'), aN = gl.getAttribLocation(prog, 'n');
const uMVP = gl.getUniformLocation(prog, 'mvp'), uColor = gl.getUniformLocation(prog, 'color');
const uAlpha = gl.getUniformLocation(prog, 'alpha'), uLit = gl.getUniformLocation(prog, 'lit');

const BG = [0.957, 0.949, 0.933], HIDDEN = [0.75, 0.73, 0.70];
const dark = c => c.map(v => v * 0.45);
const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
const blo = [Infinity, Infinity, Infinity], bhi = [-Infinity, -Infinity, -Infinity];
const IDX = big ? Uint32Array : Uint16Array, IDXTYPE = big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT;
const parts = data.parts.map(part => {
  for (let i = 0; i < part.pos.length; i++) {
    const k = i % 3, v = part.pos[i];
    lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v);
    if (part.kind !== 'reference') { blo[k] = Math.min(blo[k], v); bhi[k] = Math.max(bhi[k], v); }
  }
  const buf = (target, arr) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, arr, gl.STATIC_DRAW); return b; };
  return { kind: part.kind, color: part.color, line: dark(part.color), count: part.idx.length, ecount: part.edges.length / 3,
           p: buf(gl.ARRAY_BUFFER, new Float32Array(part.pos)), n: buf(gl.ARRAY_BUFFER, new Float32Array(part.nrm)),
           i: buf(gl.ELEMENT_ARRAY_BUFFER, new IDX(part.idx)), e: buf(gl.ARRAY_BUFFER, new Float32Array(part.edges)) };
});
const base = parts.filter(p => p.kind !== 'reference'), refs = parts.filter(p => p.kind === 'reference');
if (!base.length) { blo.splice(0, 3, ...lo); bhi.splice(0, 3, ...hi); }

// The panel: the reference switch, and one swatch per appearance.
const refBox = document.getElementById('ref');
const refNames = [...new Set(data.parts.filter(p => p.kind === 'reference').map(p => p.name))];
if (!refNames.length) document.getElementById('refrow').style.display = 'none';
else if (refNames.length === 1) document.getElementById('refname').textContent = refNames[0];
const seen = new Set(), key = document.getElementById('key');
for (const p of data.parts) {
  const label = p.appearance || ({ part: 'Parts', hardware: 'Hardware', reference: 'Reference shapes' })[p.kind];
  if (seen.has(label)) continue; seen.add(label);
  const s = document.createElement('span'), sw = document.createElement('span');
  sw.className = 'sw'; sw.style.background = 'rgb(' + p.color.map(v => Math.round(v * 255)).join(',') + ')';
  s.appendChild(sw); s.appendChild(document.createTextNode(label)); key.appendChild(s);
}

// Camera: orbit about a target, Z up.
const state = { mode: 'shaded', ortho: false };
const cam = { target: [0, 0, 0], yaw: 0, pitch: 0, dist: 1 };
const radius = 0.5 * Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
const FOV = Math.PI / 4;
const VIEWS = { iso: [-50, 28], front: [-90, 0], side: [0, 0], top: [-90, 89.5], bottom: [-90, -89.5] };
function setView(name) {
  const [y, p] = VIEWS[name];
  cam.yaw = y * Math.PI / 180; cam.pitch = p * Math.PI / 180;
  const a = refBox.checked ? lo : blo, b = refBox.checked ? hi : bhi;
  cam.target = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  cam.dist = 0.5 * Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), 1e-6) / Math.sin(FOV / 2);
  draw();
}

function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
function norm(a) { const l = Math.hypot(a[0], a[1], a[2]); return [a[0] / l, a[1] / l, a[2] / l]; }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function eye() {
  const c = Math.cos(cam.pitch);
  return [cam.target[0] + cam.dist * c * Math.cos(cam.yaw), cam.target[1] + cam.dist * c * Math.sin(cam.yaw), cam.target[2] + cam.dist * Math.sin(cam.pitch)];
}
function matrix() {
  const e = eye(), f = norm(sub(cam.target, e)), s = norm(cross(f, [0, 0, 1])), u = cross(s, f);
  const view = [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, e), -dot(u, e), dot(f, e), 1];
  const aspect = canvas.width / canvas.height;
  let proj;
  if (state.ortho) {
    // Same framing as perspective at the target's distance.
    const h = cam.dist * Math.tan(FOV / 2), w = h * aspect, near = -4 * radius, far = cam.dist + 4 * radius;
    proj = [1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, -2 / (far - near), 0, 0, 0, -(far + near) / (far - near), 1];
  } else {
    const near = Math.max(cam.dist / 100, 1e-4), far = cam.dist + 4 * radius, t = 1 / Math.tan(FOV / 2);
    proj = [t / aspect, 0, 0, 0, 0, t, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, 2 * far * near / (near - far), 0];
  }
  const m = new Float32Array(16);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let v = 0; for (let k = 0; k < 4; k++) v += proj[k * 4 + r] * view[c * 4 + k]; m[c * 4 + r] = v;
  }
  return m;
}

function fill(part, color, alpha, lit) {
  gl.uniform3fv(uColor, color); gl.uniform1f(uAlpha, alpha); gl.uniform1f(uLit, lit ? 1 : 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, part.p); gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0); gl.enableVertexAttribArray(aP);
  gl.bindBuffer(gl.ARRAY_BUFFER, part.n); gl.vertexAttribPointer(aN, 3, gl.FLOAT, false, 0, 0); gl.enableVertexAttribArray(aN);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, part.i); gl.drawElements(gl.TRIANGLES, part.count, IDXTYPE, 0);
}
function lines(part, color) {
  if (!part.ecount) return;
  gl.uniform3fv(uColor, color); gl.uniform1f(uAlpha, 1); gl.uniform1f(uLit, 0);
  gl.bindBuffer(gl.ARRAY_BUFFER, part.e); gl.vertexAttribPointer(aP, 3, gl.FLOAT, false, 0, 0); gl.enableVertexAttribArray(aP);
  gl.disableVertexAttribArray(aN); gl.vertexAttrib3f(aN, 0, 0, 1);
  gl.drawArrays(gl.LINES, 0, part.ecount);
}
function draw() {
  const dpr = window.devicePixelRatio || 1, w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
  gl.viewport(0, 0, canvas.width, canvas.height);
  gl.clearColor(BG[0], BG[1], BG[2], 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND); gl.depthMask(true);
  gl.uniformMatrix4fv(uMVP, false, matrix());
  const mode = state.mode;

  // The piece: filled first (pushed back a little so its own edges draw on top), then its edges.
  if (mode !== 'wire') {
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
    base.forEach(p => mode === 'hidden' ? fill(p, BG, 1, false) : fill(p, p.color, 1, true));
    gl.disable(gl.POLYGON_OFFSET_FILL);
  }
  if (mode === 'hidden') {
    gl.depthFunc(gl.GREATER); gl.depthMask(false);
    base.forEach(p => lines(p, HIDDEN));
    gl.depthFunc(gl.LEQUAL); gl.depthMask(true);
  }
  if (mode !== 'shaded') base.forEach(p => lines(p, p.line));

  // Reference shapes: see-through, so they never hide the piece.
  if (refBox.checked) {
    gl.depthMask(false);
    if (mode === 'shaded' || mode === 'edges') {
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      refs.forEach(p => fill(p, p.color, 0.3, true));
      gl.disable(gl.BLEND);
    }
    if (mode !== 'shaded') refs.forEach(p => lines(p, p.line));
    gl.depthMask(true);
  }
}

// Mouse and touch: drag turns, shift-drag or right-drag pans, wheel zooms.
let drag = null;
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, pan: e.shiftKey || e.button === 2 }; canvas.setPointerCapture(e.pointerId); canvas.style.cursor = 'grabbing'; });
canvas.addEventListener('pointerup', () => { drag = null; canvas.style.cursor = 'grab'; });
canvas.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY;
  if (drag.pan) {
    const e0 = eye(), f = norm(sub(cam.target, e0)), s = norm(cross(f, [0, 0, 1])), u = cross(s, f);
    const k = 2 * cam.dist * Math.tan(FOV / 2) / canvas.clientHeight;
    for (let i = 0; i < 3; i++) cam.target[i] += (-dx * s[i] + dy * u[i]) * k;
  } else {
    cam.yaw -= dx * 0.008;
    cam.pitch = Math.max(-1.562, Math.min(1.562, cam.pitch + dy * 0.008));
  }
  draw();
});
canvas.addEventListener('wheel', e => { e.preventDefault(); cam.dist *= Math.exp(e.deltaY * 0.0015); draw(); }, { passive: false });
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => setView(b.dataset.view)));
document.querySelectorAll('input[name=mode]').forEach(r => r.addEventListener('change', () => { state.mode = r.value; draw(); }));
document.querySelectorAll('input[name=proj]').forEach(r => r.addEventListener('change', () => { state.ortho = r.value === 'ortho'; draw(); }));
refBox.addEventListener('change', draw);
window.addEventListener('resize', draw);
setView(location.hash.slice(1) in VIEWS ? location.hash.slice(1) : 'iso');
</script>
</body>
</html>
"""
