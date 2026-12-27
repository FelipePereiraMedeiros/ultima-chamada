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
/* rocha de verdade: planos de quebra grandes, lascas médias e um pouco de desgaste */
const rocha = (seed, d) => keep(`rr${seed},${d}`, () => {
  const g = new THREE.IcosahedronGeometry(1, d > 1 ? 7 : 4), p = g.attributes.position, rr = (i) => { const v = Math.sin(seed * 71.3 + i * 47.3) * 43758.5453; return v - Math.floor(v); }, pl = [], key = new Map(), P = [], idx = [], v = new V(), w = (x, y, z, f, s) => Math.sin(x * f + s) * Math.cos(y * f * 1.13 + s * 1.7) * Math.sin(z * f * 0.93 - s * 2.3);
  for (let i = 0; i < 34; i++) { const y = 1 - (2 * (i + 0.5)) / 34, a = i * 2.39996 + rr(i) * 1.6, q = Math.sqrt(1 - y * y); pl.push([Math.cos(a) * q, y, Math.sin(a) * q, 0.80 + rr(i + 60) * 0.30]); }
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const k = `${Math.round(v.x * 900)},${Math.round(v.y * 900)},${Math.round(v.z * 900)}`; if (!key.has(k)) { let t = 1.12; for (const q of pl) { const c = v.x * q[0] + v.y * q[1] + v.z * q[2]; if (c > 0.05) t = Math.min(t, q[3] / c); } const { x, y, z } = v; t += w(x, y, z, 6.1, seed) * 0.05 - Math.abs(w(x, y, z, 11.3, seed + 3)) * 0.07 + w(x, y, z, 23, seed + 8) * 0.014; key.set(k, P.length / 3); P.push(x * t, y * t, z * t); } idx.push(key.get(k)); }
  return raw(P, idx);
});
/* pedra facetada, com variação por semente */
export const rock = (seed = 1, d = 1) => Kit.real ? rocha(seed, d) : keep(`r${seed},${d}`, () => {
  const g = new THREE.IcosahedronGeometry(1, d), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = 0.8 + 0.34 * Math.abs(Math.sin(x * 3.1 + seed * 1.7) * Math.cos(y * 2.7 + seed) + 0.5 * Math.sin(z * 4.1 - seed * 2.3)); p.setXYZ(i, x * k, y * k, z * k); }
  g.computeVertexNormals(); return g;
});
/* matacão: esfera cortada por planos, com quinas gastas */
export const boulder = (seed = 1, d = 2) => keep(`bo${seed},${d}`, () => {
  const g = new THREE.IcosahedronGeometry(1, d), p = g.attributes.position, pl = [], rr = (i) => { const v = Math.sin(seed * 91.7 + i * 47.3) * 43758.5453; return v - Math.floor(v); };
  for (let i = 0; i < 15; i++) { const y = 1 - (2 * (i + 0.5)) / 15, a = i * 2.4 + rr(i) * 1.4, q = Math.sqrt(1 - y * y); pl.push([Math.cos(a) * q, y, Math.sin(a) * q, 0.72 + rr(i + 40) * 0.22]); }
  const key = new Map(), P = [], idx = [], N = []; const v = new V();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let t = 1.04; for (const q of pl) { const c = v.x * q[0] + v.y * q[1] + v.z * q[2]; if (c > 0.05) t = Math.min(t, q[3] / c); } v.multiplyScalar(t); const k = `${Math.round(v.x * 400)},${Math.round(v.y * 400)},${Math.round(v.z * 400)}`; if (!key.has(k)) { key.set(k, P.length / 3); P.push(v.x, v.y, v.z); } idx.push(key.get(k)); }
  return raw(P, idx);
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
export function thickness(geo) {
  if (thick.has(geo)) return thick.get(geo);
  const P = geo.attributes.position, I = geo.index && geo.index.array, n = I ? I.length : P.count; let A = 0;
  for (let i = 0; i < n; i += 3) { const a = I ? I[i] : i, b = I ? I[i + 1] : i + 1, c = I ? I[i + 2] : i + 2; _g.fromBufferAttribute(P, a); _a.fromBufferAttribute(P, b).sub(_g); _b.fromBufferAttribute(P, c).sub(_g); A += _a.cross(_b).length() / 2; }
  geo.computeBoundingBox(); const t = A / Math.max(1e-6, geo.boundingBox.min.distanceTo(geo.boundingBox.max)); thick.set(geo, t); return t;
}
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new V(), _s = new V(), _v = new V(), _n = new V(), _c = new THREE.Color(), _c2 = new THREE.Color(), _nm = new THREE.Matrix3(), _pc = [0, 0, 0], _Y = new V(0, 1, 0), _d = new V();
export class Kit {
  constructor() { this.pos = []; this.nor = []; this.col = []; this.fx = []; this.nl = []; this.li = []; this.si = []; this.sw = []; this.idx = []; this.stack = [new THREE.Matrix4()]; this.bones = null; this.lights = []; this.flames = []; this.parts = []; }
  get top() { return this.stack[this.stack.length - 1]; }
  at(x, y, z, ry = 0, s = 1, f, rx = 0, rz = 0) { this.stack.push(new THREE.Matrix4().multiplyMatrices(this.top, new THREE.Matrix4().compose(new V(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), Array.isArray(s) ? new V(...s) : new V(s, s, s)))); f(this); this.stack.pop(); return this; }
  add(geo, color, o = {}) {
    const [x, y, z] = o.p || [0, 0, 0], [rx, ry, rz] = o.r || [0, 0, 0], s = o.s ?? 1;
    _m.compose(_p.set(x, y, z), o.dir ? _q.setFromUnitVectors(_Y, _d.set(...o.dir).normalize()) : _q.setFromEuler(_e.set(rx, ry, rz, 'YXZ')), Array.isArray(s) ? _s.set(...s) : _s.set(s, s, s));
    _m.premultiply(this.top); _nm.getNormalMatrix(_m);
    const P = geo.attributes.position, Nn = geo.attributes.normal, base = this.pos.length / 3, flip = _m.determinant() < 0;
    const olf = typeof o.ol === 'function' ? o.ol : null; let ol = o.cloth ? 0 : olf ? 1 : this.bones ? o.ol ?? Math.min(1, Math.max(0, (thickness(geo) * Math.cbrt(Math.abs(_m.determinant()))) / 0.36)) : 1; if (ol < 0.11) ol = 0; let lo = 1e9, hi = -1e9; const tmp = [];
    for (let i = 0; i < P.count; i++) { _v.fromBufferAttribute(P, i).applyMatrix4(_m); tmp.push(_v.x, _v.y, _v.z); if (_v.y < lo) lo = _v.y; if (_v.y > hi) hi = _v.y; }
    if (this.surface) this.surface(geo, color, o, base);
    const ao = o.ao ?? 0.3, h = Math.max(1e-4, hi - lo); _c.set(color); if (o.top) _c2.set(o.top);
    const jit = o.jit ? 1 + (Math.abs(Math.sin(base * 12.9898 + x * 78.233 + z * 37.7) * 43758.5453) % 1 - 0.5) * o.jit : 1;
    for (let i = 0; i < P.count; i++) {
      const X = tmp[i * 3], Y = tmp[i * 3 + 1], Z = tmp[i * 3 + 2], t = (Y - lo) / h;
      this.pos.push(X, Y, Z); _n.fromBufferAttribute(Nn, i).applyMatrix3(_nm).normalize(); this.nor.push(_n.x, _n.y, _n.z);
      let r = _c.r, g = _c.g, b = _c.b; if (o.top) { const k = o.topPow ? t ** o.topPow : t; r += (_c2.r - r) * k; g += (_c2.g - g) * k; b += (_c2.b - b) * k; }
      if (o.paint) { _pc[0] = r; _pc[1] = g; _pc[2] = b; o.paint(X, Y, Z, _pc); r = _pc[0]; g = _pc[1]; b = _pc[2]; }
      const l = (1 - ao * (1 - t) ** 1.5) * jit * (geo.attributes.tom ? geo.attributes.tom.getX(i) : 1); this.col.push(r * l, g * l, b * l);
      this.nl.push(olf ? olf(X, Y, Z) : ol); this.fx.push(o.glow || 0, o.sway ? (typeof o.sway === 'function' ? o.sway(X, Y, Z) : o.sway * (o.swayAll ? 1 : t)) : 0);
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
  /* peça que se move sozinha: malha à parte, com o eixo de giro na origem local */
  part(x, y, z, f, anim) { this.at(x, y, z, 0, 1, () => { const k = new this.constructor(this.opt); f(k); this.parts.push({ kit: k, m: this.top.clone(), anim }); }); return this; }
  flame(x, y, z, s = 1, color = 0xff8a3c) { _v.set(x, y, z).applyMatrix4(this.top); this.flames.push({ x: _v.x, y: _v.y, z: _v.z, s, color }); return this; }
  build(outline = false) {
    const g = new THREE.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k));
    f('position', this.pos, 3); f('normal', this.nor, 3); f('color', this.col, 3); f('fxa', this.fx, 2);
    if (this.lp) f('lp', this.lp, 4);
    if (this.bones) { g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(this.si, 4)); f('skinWeight', this.sw, 4); }
    g.setIndex(this.idx);
    if (outline) { // normais suavizadas por posição, para o contorno não abrir nas quinas
      const map = new Map(), N3 = this.pos.length / 3, out = new Float32Array(this.nor.length), key = (i) => (Math.round(this.pos[i * 3] * 700) + 32768) * 4294967296 + (Math.round(this.pos[i * 3 + 1] * 700) + 32768) * 65536 + (Math.round(this.pos[i * 3 + 2] * 700) + 32768);
      for (let i = 0; i < this.pos.length / 3; i++) { const k = key(i), v = map.get(k) || [0, 0, 0]; v[0] += this.nor[i * 3]; v[1] += this.nor[i * 3 + 1]; v[2] += this.nor[i * 3 + 2]; map.set(k, v); }
      for (let i = 0; i < this.pos.length / 3; i++) { const w = this.nl[i], v = w ? (map.get(key(i)).some((q) => Math.abs(q) > 0.12) ? map.get(key(i)) : [this.nor[i * 3], this.nor[i * 3 + 1], this.nor[i * 3 + 2]]) : [0, 0, 0], l = (Math.hypot(v[0], v[1], v[2]) || 1) / (w || 1); out[i * 3] = v[0] / l; out[i * 3 + 1] = v[1] / l; out[i * 3 + 2] = v[2] / l; }
      g.setAttribute('snor', new THREE.BufferAttribute(out, 3));
      /* o contorno usa os mesmos vértices, mas só os triângulos das peças grossas */
      const lg = new THREE.BufferGeometry(); for (const n of ['position', 'snor', 'fxa', 'skinIndex', 'skinWeight']) if (g.attributes[n]) lg.setAttribute(n, g.attributes[n]); lg.setIndex(this.li); g.userData.line = lg;
    }
    g.computeBoundingSphere(); g.computeBoundingBox();
    return g;
  }
}

/* ---------- cenário: peças com material pintado e copas de folhas ---------- */
export const MAT = { madeira: 2, pedra: 3, casca: 4, folha: 5, reboco: 6, palha: 7, telha: 8, metal: 9 };
const TILE = [0, 0, 1.5, 2.3, 1.3, 1.5, 3.2, 1.7, 2.6, 1.6], bb = new WeakMap();
const boxOf = (g) => { if (!bb.has(g)) { g.computeBoundingBox(); const b = g.boundingBox; bb.set(g, [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z]); } return bb.get(g); };
export class EnvKit extends Kit {
  static folhas = 1; // fração de cartões de folha montados; os que ficam crescem para cobrir a copa
  /* opt: { mat(cor, forma) -> id, musgo: 0..0.45 musgo | 0.5..0.95 areia } */
  constructor(opt = {}) { super(); this.opt = opt; this.lp = []; this.leafs = { p: [], n: [], c: [], f: [], u: [], i: [] }; this.seed = 1; }
  rnd() { this.seed = (this.seed * 16807) % 2147483647; return this.seed / 2147483647; }
  surface(geo, color, o) {
    let id = o.glow > 0.3 ? 0 : o.mat ?? this.opt.mat?.(color, geo) ?? 0; const P = geo.attributes.position; if (!id) { for (let i = 0; i < P.count; i++) this.lp.push(0, 0, 0, 0); return; }
    const s = Array.isArray(o.s) ? o.s : [o.s ?? 1, o.s ?? 1, o.s ?? 1], e = this.top.elements, w = Math.hypot(e[0], e[1], e[2]), S = boxOf(geo).map((v, i) => v * s[i]), ax = o.ax || [0, 1, 2].sort((a, b) => S[b] - S[a]), t = (o.tile || TILE[id]) / w, q = [s[0] / t, s[1] / t, s[2] / t], off = o.ax ? [0, 0, 0] : [this.rnd() * 5, this.rnd() * 5, this.rnd() * 5], sg = o.sg || 1, W = id + (o.musgo ?? this.opt.musgo ?? 0) + 0.02;
    for (let i = 0; i < P.count; i++) { const v = [P.getX(i) * q[0], P.getY(i) * q[1], P.getZ(i) * q[2]]; this.lp.push(v[ax[0]] + off[0], v[ax[1]] * sg + off[1], v[ax[2]] + off[2], W); }
  }
  leafQuad(c, r, u, n, col, kind, sway, v0 = 0) { // centro, meio-lado, meio-altura (vetores), normal, cor
    const dn = EnvKit.folhas; if (dn < 1) { this.lq = (this.lq || 0) + dn; if (this.lq < 1) return; this.lq -= 1; const g = 1 / Math.sqrt(dn) * 0.96; r = r.map((v) => v * g); if (!kind) u = u.map((v) => v * g); }
    const L = this.leafs, b = L.p.length / 3, m = this.top, q = _v, k = kind;
    for (let i = 0; i < 4; i++) { const a = i & 1 ? 1 : -1, t = i & 2 ? 1 : -1; q.set(c[0] + r[0] * a + u[0] * t, c[1] + r[1] * a + u[1] * t, c[2] + r[2] * a + u[2] * t).applyMatrix4(m); L.p.push(q.x, q.y, q.z); q.set(n[0] + r[0] * a * 0.8 + u[0] * t * 0.8, n[1] + r[1] * a * 0.8 + u[1] * t * 0.8, n[2] + r[2] * a * 0.8 + u[2] * t * 0.8).transformDirection(m); L.n.push(q.x, q.y, q.z); L.c.push(col.r, col.g, col.b); L.f.push(0, sway * (t > 0 ? 1 : v0)); L.u.push(i & 1, i & 2 ? 1 : 0, k); }
    L.i.push(b, b + 1, b + 2, b + 1, b + 3, b + 2);
  }
  /* copa: n cachos em volta de um elipsoide */
  leaves(x, y, z, s, n, size, c1, c2, { sway = 0.05, under = 0.25 } = {}) {
    const [sx, sy, sz] = Array.isArray(s) ? s : [s, s, s], A = new THREE.Color(c1), B = new THREE.Color(c2), c = new THREE.Color();
    for (let i = 0; i < n; i++) {
      const dy = 1 - (1 + under) * ((i + 0.5) / n), a = i * 2.39996 + this.rnd() * 0.7, q = Math.sqrt(Math.max(0, 1 - dy * dy)), d = [Math.sin(a) * q, dy, Math.cos(a) * q], e = 0.8 + this.rnd() * 0.3, C = [x + d[0] * sx * e, y + d[1] * sy * e, z + d[2] * sz * e];
      const f = new V(d[0] + (this.rnd() - 0.5) * 1.1, d[1] + (this.rnd() - 0.35) * 1.1, d[2] + (this.rnd() - 0.5) * 1.1).normalize(), t = new V(this.rnd() - 0.5, this.rnd() - 0.5, this.rnd() - 0.5).cross(f).normalize(), b = new V().crossVectors(f, t), z2 = size * (0.78 + this.rnd() * 0.5) * 0.5;
      c.copy(A).lerp(B, Math.min(1, Math.max(0, 0.2 + d[1] * 0.38 + (this.rnd() - 0.5) * 0.42))).multiplyScalar(0.66 + 0.3 * (d[1] * 0.5 + 0.5)); this.leafQuad(C, [t.x * z2, t.y * z2, t.z * z2], [b.x * z2, b.y * z2, b.z * z2], d, c, 0, sway, 1);
    }
  }
  /* ramo de agulhas ou fronde: sai da base e cai na ponta */
  frond(x, y, z, a, len, wid, drop, c1, c2, sway = 0.05) {
    if (EnvKit.real) wid = Math.max(wid * 1.6, len * 0.62); const d = [Math.sin(a), -drop, Math.cos(a)], l = Math.hypot(...d), D = d.map((v) => (v / l) * len * 0.5), S = [Math.cos(a) * wid * 0.5, (this.rnd() - 0.5) * wid * 0.35, -Math.sin(a) * wid * 0.5], c = new THREE.Color(c1).lerp(new THREE.Color(c2), this.rnd());
    this.leafQuad([x + D[0], y + D[1], z + D[2]], S, D, [Math.sin(a) * 0.55, 0.8, Math.cos(a) * 0.55], c, 1, sway);
  }
  buildLeaves() { const L = this.leafs; if (!L.i.length) return null; const g = new THREE.BufferGeometry(), f = (n, a, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); f('position', L.p, 3); f('normal', L.n, 3); f('color', L.c, 3); f('fxa', L.f, 2); f('luv', L.u, 3); g.setIndex(L.i); g.computeBoundingSphere(); return g; }
}
