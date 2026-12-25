/* Oficina de modelagem: junta muitas peças simples numa só malha com cor por vértice.
   Cada peça recebe cor, sombra de contato na base (ao), brilho próprio (glow), balanço ao vento (sway) e osso (bone). */
import * as THREE from '../vendor/three.module.min.js';
const V = THREE.Vector3;

/* ---------- formas ---------- */
const memo = new Map();
const keep = (k, f) => { if (!memo.has(k)) memo.set(k, f()); return memo.get(k); };
const raw = (pos, idx, nor) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); if (idx) g.setIndex(idx); if (nor) g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); else g.computeVertexNormals(); return g; };
const flat = (g) => { const n = g.index ? g.toNonIndexed() : g; n.computeVertexNormals(); return n; };

export function box(w, h, d, b = 0) {
  return keep(`b${w},${h},${d},${b}`, () => {
    if (!b) return new THREE.BoxGeometry(w, h, d);
    const X = w / 2, Y = h / 2, Z = d / 2, p = [];
    b = Math.min(b, X * 0.9, Y * 0.9, Z * 0.9);
    const s = [-1, 1], c = (sx, sy, sz, a) => [sx * (a === 0 ? X : X - b), sy * (a === 1 ? Y : Y - b), sz * (a === 2 ? Z : Z - b)];
    const tri = (a, q, r) => { const u = new V(...q).sub(new V(...a)), v = new V(...r).sub(new V(...a)), n = u.cross(v), m = new V(a[0] + q[0] + r[0], a[1] + q[1] + r[1], a[2] + q[2] + r[2]); n.dot(m) < 0 ? p.push(...a, ...r, ...q) : p.push(...a, ...q, ...r); };
    const quad = (a, q, r, t) => { tri(a, q, r); tri(a, r, t); };
    for (const i of s) {
      quad(c(i, -1, -1, 0), c(i, 1, -1, 0), c(i, 1, 1, 0), c(i, -1, 1, 0)); quad(c(-1, i, -1, 1), c(1, i, -1, 1), c(1, i, 1, 1), c(-1, i, 1, 1)); quad(c(-1, -1, i, 2), c(1, -1, i, 2), c(1, 1, i, 2), c(-1, 1, i, 2));
      for (const j of s) { quad(c(i, j, -1, 0), c(i, j, 1, 0), c(i, j, 1, 1), c(i, j, -1, 1)); quad(c(i, -1, j, 0), c(i, 1, j, 0), c(i, 1, j, 2), c(i, -1, j, 2)); quad(c(-1, i, j, 1), c(1, i, j, 1), c(1, i, j, 2), c(-1, i, j, 2)); for (const l of s) tri(c(i, j, l, 0), c(i, j, l, 1), c(i, j, l, 2)); }
    }
    return raw(p);
  });
}
export const cyl = (rt, rb, h, n = 10, open = false) => keep(`c${rt},${rb},${h},${n},${open}`, () => new THREE.CylinderGeometry(rt, rb, h, n, 1, open));
export const cylf = (rt, rb, h, n = 6) => keep(`cf${rt},${rb},${h},${n}`, () => flat(new THREE.CylinderGeometry(rt, rb, h, n)));
export const sph = (r = 1, n = 12, m = 9) => keep(`s${r},${n},${m}`, () => new THREE.SphereGeometry(r, n, m));
export const dome = (r, n = 12, m = 6, a = Math.PI / 2) => keep(`d${r},${n},${m},${a}`, () => new THREE.SphereGeometry(r, n, m, 0, Math.PI * 2, 0, a));
export const tor = (R, r, n = 16, m = 6, arc = Math.PI * 2) => keep(`t${R},${r},${n},${m},${arc}`, () => new THREE.TorusGeometry(R, r, m, n, arc));
/* perfil descrito de cima para baixo é invertido, para a face ficar sempre para fora */
export const lathe = (pts, n = 12) => keep('l' + JSON.stringify(pts) + n, () => new THREE.LatheGeometry((pts[0][1] > pts[pts.length - 1][1] ? pts.slice().reverse() : pts).map((p) => new THREE.Vector2(p[0], p[1])), n));
export const gem = (r, h, n = 5) => keep(`g${r},${h},${n}`, () => { const a = [], up = h * 0.72, dn = -h * 0.28; for (let i = 0; i < n; i++) { const t = (i / n) * 6.2832, u = ((i + 1) / n) * 6.2832, p = [Math.sin(t) * r, 0, Math.cos(t) * r], q = [Math.sin(u) * r, 0, Math.cos(u) * r]; a.push(...p, ...q, 0, up, 0, ...q, ...p, 0, dn, 0); } return raw(a); });
/* pedra facetada, com variação por semente */
export const rock = (seed = 1, d = 1) => keep(`r${seed},${d}`, () => {
  const g = new THREE.IcosahedronGeometry(1, d), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 0.8 + 0.34 * Math.abs(Math.sin(x * 3.1 + seed * 1.7) * Math.cos(y * 2.7 + seed) + 0.5 * Math.sin(z * 4.1 - seed * 2.3)); p.setXYZ(i, x * k, y * k, z * k); }
  g.computeVertexNormals(); return g;
});
/* telhado: prisma triangular ao longo de z */
export const prism = (w, h, d) => keep(`p${w},${h},${d}`, () => { const X = w / 2, Z = d / 2; return flat(raw([-X, 0, Z, X, 0, Z, 0, h, Z, -X, 0, -Z, X, 0, -Z, 0, h, -Z], [0, 1, 2, 4, 3, 5, 1, 4, 5, 1, 5, 2, 3, 0, 2, 3, 2, 5, 0, 3, 4, 0, 4, 1])); });
/* chapa recortada (lâminas, asas, placas) a partir de um contorno 2D */
export const plate = (pts, d = 0.04, bevel = 0.012) => keep('e' + JSON.stringify(pts) + d + bevel, () => {
  const s = new THREE.Shape(pts.map((p) => new THREE.Vector2(p[0], p[1])));
  const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1, steps: 1, curveSegments: 4 });
  g.translate(0, 0, -d / 2); g.deleteAttribute('uv'); return g;
});
/* tubo afilado por pontos: membros, chifres, serpentes, galhos */
export function tube(pts, rad, n = 8, sub = 3, caps = true) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new V(...p))), N = (pts.length - 1) * sub, pos = [], idx = [];
  const r = (t) => { if (typeof rad === 'number') return rad; const f = t * (rad.length - 1), i = Math.min(rad.length - 2, Math.floor(f)); return rad[i] + (rad[i + 1] - rad[i]) * (f - i); };
  let nrm = new V(0.31, 0.17, 0.93); const tan = new V(), bi = new V(), p = new V();
  for (let i = 0; i <= N; i++) {
    const t = i / N; curve.getPoint(t, p); curve.getTangent(t, tan);
    nrm.sub(tan.clone().multiplyScalar(nrm.dot(tan))).normalize(); bi.crossVectors(tan, nrm);
    const R = r(t);
    for (let j = 0; j < n; j++) { const a = (j / n) * 6.28318, c = Math.cos(a) * R, s = Math.sin(a) * R; pos.push(p.x + nrm.x * c + bi.x * s, p.y + nrm.y * c + bi.y * s, p.z + nrm.z * c + bi.z * s); }
  }
  for (let i = 0; i < N; i++) for (let j = 0; j < n; j++) { const a = i * n + j, b = i * n + ((j + 1) % n), c = a + n, d = b + n; idx.push(a, b, c, b, d, c); }
  if (caps) { const a = pos.length / 3, P = curve.getPoint(0), E = curve.getPoint(1); pos.push(P.x, P.y, P.z, E.x, E.y, E.z); for (let j = 0; j < n; j++) { idx.push(a, (j + 1) % n, j, a + 1, N * n + j, N * n + ((j + 1) % n)); } }
  return raw(pos, idx);
}
/* pano: superfície f(u,v)->[x,y,z], u,v em 0..1; vira duas faces */
export function sheet(f, nu = 8, nv = 6, back = false) {
  const pos = [], idx = [];
  for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) pos.push(...f(i / nu, j / nv));
  for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1; back ? idx.push(a, b, c, b, d, c) : idx.push(a, c, b, b, c, d); }
  return raw(pos, idx);
}

/* ---------- montagem ---------- */
/* espessura média da peça (área / diagonal): peças finas ganham contorno fino, para não virarem borrão preto */
const thick = new WeakMap(), _a = new V(), _b = new V(), _g = new V();
function thickness(geo) {
  if (thick.has(geo)) return thick.get(geo);
  const P = geo.attributes.position, I = geo.index && geo.index.array, n = I ? I.length : P.count; let A = 0;
  for (let i = 0; i < n; i += 3) { const a = I ? I[i] : i, b = I ? I[i + 1] : i + 1, c = I ? I[i + 2] : i + 2; _g.fromBufferAttribute(P, a); _a.fromBufferAttribute(P, b).sub(_g); _b.fromBufferAttribute(P, c).sub(_g); A += _a.cross(_b).length() / 2; }
  geo.computeBoundingBox(); const t = A / Math.max(1e-6, geo.boundingBox.min.distanceTo(geo.boundingBox.max)); thick.set(geo, t); return t;
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new V(), _s = new V(), _v = new V(), _n = new V(), _c = new THREE.Color(), _c2 = new THREE.Color(), _nm = new THREE.Matrix3(), _pc = [0, 0, 0], _Y = new V(0, 1, 0), _d = new V();
export class Kit {
  constructor() { this.pos = []; this.nor = []; this.col = []; this.fx = []; this.nl = []; this.li = []; this.si = []; this.sw = []; this.idx = []; this.stack = [new THREE.Matrix4()]; this.bones = null; this.lights = []; this.flames = []; }
  get top() { return this.stack[this.stack.length - 1]; }
  at(x, y, z, ry = 0, s = 1, f, rx = 0, rz = 0) { this.stack.push(new THREE.Matrix4().multiplyMatrices(this.top, new THREE.Matrix4().compose(new V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), Array.isArray(s) ? new V(...s) : new V(s, s, s)))); f(this); this.stack.pop(); return this; }
  add(geo, color, o = {}) {
    const [x, y, z] = o.p || [0, 0, 0], [rx, ry, rz] = o.r || [0, 0, 0], s = o.s ?? 1;
    _m.compose(_p.set(x, y, z), o.dir ? _q.setFromUnitVectors(_Y, _d.set(...o.dir).normalize()) : _q.setFromEuler(_e.set(rx, ry, rz, 'YXZ')), Array.isArray(s) ? _s.set(...s) : _s.set(s, s, s));
    _m.premultiply(this.top); _nm.getNormalMatrix(_m);
    const P = geo.attributes.position, Nn = geo.attributes.normal, base = this.pos.length / 3, flip = _m.determinant() < 0;
    const olf = typeof o.ol === 'function' ? o.ol : null; let ol = o.cloth ? 0 : olf ? 1 : this.bones ? o.ol ?? Math.min(1, Math.max(0, (thickness(geo) * Math.cbrt(Math.abs(_m.determinant()))) / 0.36)) : 1; if (ol < 0.11) ol = 0; let lo = 1e9, hi = -1e9; const tmp = [];
    for (let i = 0; i < P.count; i++) { _v.fromBufferAttribute(P, i).applyMatrix4(_m); tmp.push(_v.x, _v.y, _v.z); if (_v.y < lo) lo = _v.y; if (_v.y > hi) hi = _v.y; }
    const ao = o.ao ?? 0.3, h = Math.max(1e-4, hi - lo); _c.set(color); if (o.top) _c2.set(o.top);
    const jit = o.jit ? 1 + (Math.abs(Math.sin(base * 12.9898 + x * 78.233 + z * 37.7) * 43758.5453) % 1 - 0.5) * o.jit : 1;
    for (let i = 0; i < P.count; i++) {
      const X = tmp[i * 3], Y = tmp[i * 3 + 1], Z = tmp[i * 3 + 2], t = (Y - lo) / h;
      this.pos.push(X, Y, Z); _n.fromBufferAttribute(Nn, i).applyMatrix3(_nm).normalize(); this.nor.push(_n.x, _n.y, _n.z);
      let r = _c.r, g = _c.g, b = _c.b; if (o.top) { const k = o.topPow ? t ** o.topPow : t; r += (_c2.r - r) * k; g += (_c2.g - g) * k; b += (_c2.b - b) * k; }
      if (o.paint) { _pc[0] = r; _pc[1] = g; _pc[2] = b; o.paint(X, Y, Z, _pc); r = _pc[0]; g = _pc[1]; b = _pc[2]; }
      const l = (1 - ao * (1 - t) ** 1.5) * jit; this.col.push(r * l, g * l, b * l);
      this.nl.push(olf ? olf(X, Y, Z) : ol); this.fx.push(o.glow || 0, o.sway ? o.sway * (o.swayAll ? 1 : t) : 0);
      if (this.bones) { const w = typeof o.bone === 'function' ? o.bone(X, Y, Z) : [o.bone || 'chest']; const a = this.bones[w[0]], bb = this.bones[w[1] ?? w[0]], k = w[2] ?? 0; this.si.push(a, bb, 0, 0); this.sw.push(1 - k, k, 0, 0); }
    }
    const outl = this.bones && ol > 0; this.i0 = this.idx.length;
    if (geo.index) { const I = geo.index.array; for (let i = 0; i < I.length; i += 3) flip ? this.idx.push(base + I[i], base + I[i + 2], base + I[i + 1]) : this.idx.push(base + I[i], base + I[i + 1], base + I[i + 2]); }
    else for (let i = 0; i < P.count; i += 3) flip ? this.idx.push(base + i, base + i + 2, base + i + 1) : this.idx.push(base + i, base + i + 1, base + i + 2);
    if (outl) { const n0 = this.i0; for (let i = n0; i < this.idx.length; i++) this.li.push(this.idx[i]); }
    return this;
  }
  /* pano de duas faces com cor de forro */
  cloth(f, color, lining, o = {}, nu = 8, nv = 6) { o = { ...o, cloth: true }; this.add(sheet(f, nu, nv, true), color, o); return this.add(sheet(f, nu, nv, false), lining, o); }
  light(x, y, z, color, power = 1, dist = 9) { _v.set(x, y, z).applyMatrix4(this.top); this.lights.push({ x: _v.x, y: _v.y, z: _v.z, color, power, dist }); return this; }
  flame(x, y, z, s = 1, color = 0xff8a3c) { _v.set(x, y, z).applyMatrix4(this.top); this.flames.push({ x: _v.x, y: _v.y, z: _v.z, s, color }); return this; }
  build(outline = false) {
    const g = new THREE.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k));
    f('position', this.pos, 3); f('normal', this.nor, 3); f('color', this.col, 3); f('fxa', this.fx, 2);
    if (this.bones) { g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(this.si, 4)); f('skinWeight', this.sw, 4); }
    g.setIndex(this.idx);
    if (outline) { // normais suavizadas por posição, para o contorno não abrir nas quinas
      const map = new Map(), N3 = this.pos.length / 3, out = new Float32Array(this.nor.length), key = (i) => (Math.round(this.pos[i * 3] * 700) + 32768) * 4294967296 + (Math.round(this.pos[i * 3 + 1] * 700) + 32768) * 65536 + (Math.round(this.pos[i * 3 + 2] * 700) + 32768);
      for (let i = 0; i < this.pos.length / 3; i++) { const k = key(i), v = map.get(k) || [0, 0, 0]; v[0] += this.nor[i * 3]; v[1] += this.nor[i * 3 + 1]; v[2] += this.nor[i * 3 + 2]; map.set(k, v); }
      for (let i = 0; i < this.pos.length / 3; i++) { const w = this.nl[i], v = w ? map.get(key(i)) : [0, 0, 0], l = (Math.hypot(v[0], v[1], v[2]) || 1) / (w || 1); out[i * 3] = v[0] / l; out[i * 3 + 1] = v[1] / l; out[i * 3 + 2] = v[2] / l; }
      g.setAttribute('snor', new THREE.BufferAttribute(out, 3));
      /* o contorno usa os mesmos vértices, mas só os triângulos das peças grossas */
      const lg = new THREE.BufferGeometry(); for (const n of ['position', 'snor', 'skinIndex', 'skinWeight']) if (g.attributes[n]) lg.setAttribute(n, g.attributes[n]); lg.setIndex(this.li); g.userData.line = lg;
    }
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
}
