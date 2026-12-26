"use strict";
const data = JSON.parse(document.getElementById('mesh').textContent);
const canvas = document.getElementById('c');
const gl = canvas.getContext('webgl', { antialias: true, alpha: false });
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

// The drawing's own colours follow the page's: the background and hidden edges from viewer.css, and each part's edges
// darker than the part on a light page, lighter on a dark one.
const root = document.documentElement;
const cssColor = name => window.getComputedStyle(root).getPropertyValue(name).trim().slice(1).match(/../g).map(h => parseInt(h, 16) / 255);
let BG, HIDDEN, isDark;
function readTheme() { BG = cssColor('--page'); HIDDEN = cssColor('--hidden'); isDark = root.dataset.theme === 'dark'; }
readTheme();
// On a dark page, dark parts are lit up to 2.2 times brighter, pale ones less so they keep their colour, and see-through
// bodies are drawn fainter, so that dark wood shows against the page and through them.
const shade = c => { const k = isDark ? Math.max(1, Math.min(2.2, 0.9 / Math.max(...c, 0.01))) : 1; return c.map(v => v * k); };
const edge = c => c.map(v => isDark ? v + (1 - v) * 0.7 : v * 0.45);
const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
const IDX = big ? Uint32Array : Uint16Array, IDXTYPE = big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT;
const parts = data.parts.map(part => {
  const plo = [Infinity, Infinity, Infinity], phi = [-Infinity, -Infinity, -Infinity];
  for (let i = 0; i < part.pos.length; i++) {
    const k = i % 3, v = part.pos[i];
    plo[k] = Math.min(plo[k], v); phi[k] = Math.max(phi[k], v);
    lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v);
  }
  const buf = (target, arr) => { const b = gl.createBuffer(); gl.bindBuffer(target, b); gl.bufferData(target, arr, gl.STATIC_DRAW); return b; };
  return { name: part.name, path: part.path, occs: part.occs, opacity: part.opacity, color: part.color, show: true, plo, phi, count: part.idx.length, ecount: part.edges.length / 3,
           p: buf(gl.ARRAY_BUFFER, new Float32Array(part.pos)), n: buf(gl.ARRAY_BUFFER, new Float32Array(part.nrm)),
           i: buf(gl.ELEMENT_ARRAY_BUFFER, new IDX(part.idx)), e: buf(gl.ARRAY_BUFFER, new Float32Array(part.edges)) };
});
// Bodies that are see-through in Fusion are drawn see-through here, after the solid ones.
const solid = parts.filter(p => p.opacity >= 0.99), clear = parts.filter(p => p.opacity < 0.99);

// The components panel: the model's components as in Fusion's browser. Components of the same name side by side
// share a row (Rail x2); a row shows or hides everything inside it.
const tree = document.getElementById('tree');
function row(cls, color, name, n) {
  const label = document.createElement('label'), box = document.createElement('input');
  label.className = 'row ' + cls; box.type = 'checkbox'; box.checked = true; label.appendChild(box);
  if (color) { const d = document.createElement('span'); d.className = 'dot'; d.style.background = 'rgb(' + color.map(v => Math.round(v * 255)).join(',') + ')'; label.appendChild(d); }
  const t = document.createElement('span'); t.className = 'name'; t.textContent = name; label.appendChild(t);
  if (n > 1) { const c = document.createElement('span'); c.className = 'n'; c.textContent = '\u00d7' + n; label.appendChild(c); }
  return label;
}
const design = { kids: new Map() };
for (const p of parts) {
  let node = design;
  p.path.forEach((name, i) => {
    if (!node.kids.has(name)) node.kids.set(name, { name, kids: new Map(), all: [], occs: new Set(), color: null });
    node = node.kids.get(name);
    node.all.push(p); node.occs.add(p.occs.slice(0, i + 1).join('/'));
  });
  node.color = node.color || p.color;
}
const boxes = [];
function sync() {
  boxes.forEach(b => { const on = b.node.all.filter(p => p.show).length; b.checked = on === b.node.all.length; b.indeterminate = on > 0 && on < b.node.all.length; });
}
(function list(node, into) {
  for (const n of node.kids.values()) {
    const r = row(n.kids.size ? 'head' : '', n.color, n.name, n.occs.size); into.appendChild(r);
    const box = r.firstChild; box.node = n; boxes.push(box);
    box.addEventListener('change', () => { n.all.forEach(p => { p.show = box.checked; }); sync(); draw(); });
    if (n.kids.size) { const kids = document.createElement('div'); kids.className = 'kids'; into.appendChild(kids); list(n, kids); }
  }
})(design, tree);

// Camera: orbit about a target, Z up.
const state = { mode: 'shaded', ortho: false };
const cam = { target: [0, 0, 0], yaw: 0, pitch: 0, dist: 1 };
const radius = 0.5 * Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]);
const FOV = Math.PI / 4;
const VIEWS = { iso: [-50, 28], front: [-90, 0], side: [0, 0], top: [-90, 89.5], bottom: [-90, -89.5] };
function setView(name) {
  const [y, p] = VIEWS[name];
  cam.yaw = y * Math.PI / 180; cam.pitch = p * Math.PI / 180;
  // Frame what is shown, or everything if nothing is.
  const shown = parts.filter(p => p.show), a = [Infinity, Infinity, Infinity], b = [-Infinity, -Infinity, -Infinity];
  for (const p of shown.length ? shown : parts) for (let k = 0; k < 3; k++) { a[k] = Math.min(a[k], p.plo[k]); b[k] = Math.max(b[k], p.phi[k]); }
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
  // The field of view is the drawing's shorter side, so a phone held upright shows the whole model too.
  const aspect = canvas.width / canvas.height, tan = Math.tan(FOV / 2) / Math.min(1, aspect);
  let proj;
  if (state.ortho) {
    // Same framing as perspective at the target's distance.
    const h = cam.dist * tan, w = h * aspect, near = -4 * radius, far = cam.dist + 4 * radius;
    proj = [1 / w, 0, 0, 0, 0, 1 / h, 0, 0, 0, 0, -2 / (far - near), 0, 0, 0, -(far + near) / (far - near), 1];
  } else {
    const near = Math.max(cam.dist / 100, 1e-4), far = cam.dist + 4 * radius, t = 1 / tan;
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
  const mode = state.mode, piece = solid.filter(p => p.show), see = clear.filter(p => p.show);

  // The piece: filled first (pushed back a little so its own edges draw on top), then its edges.
  if (mode !== 'wire') {
    gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1);
    piece.forEach(p => mode === 'hidden' ? fill(p, BG, 1, false) : fill(p, shade(p.color), 1, true));
    gl.disable(gl.POLYGON_OFFSET_FILL);
  }
  if (mode === 'hidden') {
    gl.depthFunc(gl.GREATER); gl.depthMask(false);
    piece.forEach(p => lines(p, HIDDEN));
    gl.depthFunc(gl.LEQUAL); gl.depthMask(true);
  }
  if (mode !== 'shaded') piece.forEach(p => lines(p, edge(p.color)));

  // See-through bodies, at their Fusion opacity (half of it on a dark page): drawn last, so they never hide the rest.
  if (see.length) {
    gl.depthMask(false);
    if (mode === 'shaded' || mode === 'edges') {
      gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
      see.forEach(p => fill(p, shade(p.color), isDark ? p.opacity / 2 : p.opacity, true));
      gl.disable(gl.BLEND);
    }
    if (mode !== 'shaded') see.forEach(p => lines(p, edge(p.color)));
    gl.depthMask(true);
  }
}

// The three moves, in screen pixels: turn and pan follow the pointer; zoom scales the distance.
function turn(dx, dy) {
  cam.yaw -= dx * 0.008;
  cam.pitch = Math.max(-1.562, Math.min(1.562, cam.pitch + dy * 0.008));
}
function pan(dx, dy) {
  const e0 = eye(), f = norm(sub(cam.target, e0)), s = norm(cross(f, [0, 0, 1])), u = cross(s, f);
  const k = 2 * cam.dist * Math.tan(FOV / 2) / Math.min(canvas.clientWidth, canvas.clientHeight);
  for (let i = 0; i < 3; i++) cam.target[i] += (-dx * s[i] + dy * u[i]) * k;
}
function zoom(amount) { cam.dist *= Math.exp(amount); }

// Mouse and touch: drag turns, shift-drag or right-drag pans, wheel zooms.
let drag = null;
canvas.addEventListener('contextmenu', e => e.preventDefault());
canvas.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, pan: e.shiftKey || e.button === 2 }; canvas.setPointerCapture(e.pointerId); canvas.style.cursor = 'grabbing'; });
canvas.addEventListener('pointerup', () => { drag = null; canvas.style.cursor = 'grab'; });
canvas.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY;
  if (drag.pan) pan(dx, dy); else turn(dx, dy);
  draw();
});
canvas.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY * 0.0015); draw(); }, { passive: false });

// Buttons and keys, for a view without a mouse. A press moves one step; holding keeps moving.
const DIRS = { left: [-1, 0], right: [1, 0], up: [0, -1], down: [0, 1] };
function step(dir, n, panning) {
  const [x, y] = DIRS[dir];
  if (panning) pan(x * 10 * n, y * 10 * n); else turn(x * 5 * n, y * 5 * n);
  draw();
}
function hold(button, fn) {
  let timer = 0, frame = 0;
  const stop = () => { clearTimeout(timer); cancelAnimationFrame(frame); };
  button.addEventListener('pointerdown', e => {
    e.preventDefault(); fn(4);
    const loop = () => { fn(1); frame = requestAnimationFrame(loop); };
    timer = setTimeout(loop, 300);
  });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => button.addEventListener(ev, stop));
  button.addEventListener('click', e => { if (e.detail === 0) fn(4); });
}
const panMode = () => document.querySelector('input[name=move]:checked').value === 'pan';
document.querySelectorAll('[data-move]').forEach(b => hold(b, n => step(b.dataset.move, n, panMode())));
document.querySelectorAll('[data-zoom]').forEach(b => hold(b, n => { zoom((b.dataset.zoom === 'in' ? -0.03 : 0.03) * n); draw(); }));
const KEYS = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down' };
window.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT' || e.target === resizer || help.open) return;
  if (KEYS[e.key]) { e.preventDefault(); step(KEYS[e.key], 2, e.shiftKey || panMode()); }
  else if (e.key === '+' || e.key === '=') { zoom(-0.1); draw(); }
  else if (e.key === '-' || e.key === '_') { zoom(0.1); draw(); }
  else if (e.key === '?') help.showModal();
});
document.querySelectorAll('[data-view]').forEach(b => b.addEventListener('click', () => setView(b.dataset.view)));
document.querySelectorAll('input[name=mode]').forEach(r => r.addEventListener('change', () => { state.mode = r.value; draw(); }));
document.querySelectorAll('input[name=proj]').forEach(r => r.addEventListener('change', () => { state.ortho = r.value === 'ortho'; draw(); }));
window.addEventListener('resize', draw);

// The components column: drag its edge, or focus it and use the arrow keys; double-click resets it.
const NAV_W = 240;
const resizer = document.getElementById('resize');
function navWidth(w) {
  w = Math.max(160, Math.min(w, window.innerWidth * 0.5));
  root.style.setProperty('--nav-w', Math.round(w) + 'px');
  fitted(false); draw();
}
// While dragging, the page selects no text and keeps the resize cursor.
const dragging = on => [resizer, document.body].forEach(n => n.classList.toggle('dragging', on));
resizer.addEventListener('pointerdown', e => { e.preventDefault(); resizer.setPointerCapture(e.pointerId); dragging(true); });
resizer.addEventListener('pointermove', e => { if (resizer.hasPointerCapture(e.pointerId)) navWidth(e.clientX); });
['pointerup', 'pointercancel'].forEach(ev => resizer.addEventListener(ev, () => dragging(false)));
resizer.addEventListener('dblclick', () => navWidth(NAV_W));
// The double arrow: as wide as the longest name, up to half the window, or back to the usual width.
const fit = document.getElementById('fit');
let isFitted;
function fitted(on) { isFitted = on; fit.title = on ? 'Usual width' : 'Fit the column to the names'; fit.setAttribute('aria-label', fit.title); }
fitted(false);
fit.addEventListener('click', () => {
  if (isFitted) { navWidth(NAV_W); return; }
  root.style.setProperty('--nav-w', 'fit-content(50vw)');
  fitted(true); draw();
});
// Minimize: anywhere on the heading but the double arrow, as on the View and Display panels.
const nav = document.querySelector('main'), navMin = document.getElementById('nav-min');
function minimize(on) {
  nav.classList.toggle('min', on);
  navMin.setAttribute('aria-expanded', String(!on)); navMin.title = on ? 'Show the components' : 'Minimize';
  draw();
}
document.querySelector('.navhead').addEventListener('click', e => { if (!fit.contains(e.target)) minimize(!nav.classList.contains('min')); });
resizer.addEventListener('keydown', e => {
  const now = document.getElementById('nav-left').getBoundingClientRect().width;
  if (e.key === 'ArrowLeft') navWidth(now - 16); else if (e.key === 'ArrowRight') navWidth(now + 16);
});

// Help: the ? button or key opens it; Esc, Close or a click outside the box closes it.
const help = document.getElementById('help');
document.getElementById('helpbtn').addEventListener('click', () => help.showModal());
help.addEventListener('click', e => { if (e.target === help) help.close(); });

// Light and dark: the bulb switches them, and the browser remembers the choice if it can. Without a choice, the page
// follows the computer's setting. The first theme is set in viewer.html.
const THEME = 'fusion-workshop-theme';
let chosen = null;
try { chosen = window.localStorage.getItem(THEME); } catch { /* no storage: the choice lasts until the page closes */ }
function setTheme(theme) { root.dataset.theme = theme; readTheme(); draw(); }
document.getElementById('theme-switch').addEventListener('click', () => {
  chosen = isDark ? 'light' : 'dark';
  try { window.localStorage.setItem(THEME, chosen); } catch { /* not remembered */ }
  setTheme(chosen);
});
window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', e => { if (!chosen) setTheme(e.matches ? 'dark' : 'light'); });

// On a phone the components, View and Display start minimized, so the model has room.
const narrow = window.matchMedia('(max-width: 640px), (max-height: 500px)').matches;
if (narrow) document.querySelectorAll('.stack details').forEach(el => { el.open = false; });
minimize(narrow);
setView(location.hash.slice(1) in VIEWS ? location.hash.slice(1) : 'iso');
