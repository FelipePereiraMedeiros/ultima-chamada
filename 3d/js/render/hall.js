/* Monta a região em que o jogador está: chão, paredes, teto, marcos, tochas e luz.
   Só aparece o que pode ser visto da casa atual; as paredes fazem o trabalho de esconder o resto. */
import * as THREE from '../vendor/three.module.min.js';
import { GS, CELL, GATE, DX, DY, at, regionMap, sight } from '../core/maps.js';
import { rngOf, clamp, lerp, smooth, noise, fbm, TAU } from '../core/util.js';
import { EnvKit, box, cyl, gem } from './kit.js';
import { U, envMat, leafMat, leafDepth } from './materials.js';
import { PROP, BOX, matOf } from './props.js';
import { WALL, POST, THEME, BIT, BITS_ } from './themes.js';
import { aosPoucos, usaLuz } from '../real/luz.js';
import { VP, VC, NV, T0, RU } from '../real/mat.js';
import { CEU, AGUA, tom } from '../real/mundo.js';

const VAR = 3, M4 = THREE.Matrix4, V3 = THREE.Vector3, UP = new V3(0, 1, 0), HALF = CELL / 2;

export class Hall {
  constructor(scene, Q, renderer, W) {
    this.scene = scene; this.Q = Q; this.r3 = renderer; EnvKit.folhas = Q.leaf ?? 1; this.fm = W.chao; this.mist = 0;
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x444444, 1); this.sun = new THREE.DirectionalLight(0xffffff, 1); const s = this.sun; s.castShadow = true; s.shadow.mapSize.set(Q.shadow, Q.shadow); const c = s.shadow.camera; c.left = c.bottom = -15; c.right = c.top = 15; c.near = 1; c.far = 60; s.shadow.bias = -0.0007; s.shadow.normalBias = 0.04;
    const t = (this.torch = new THREE.PointLight(0xffb070, 30, 20, 2)), h = t.shadow; t.castShadow = true; h.mapSize.setScalar(Q.sombra); h.bias = -0.0016; h.normalBias = 0.022; h.radius = 3.5; h.camera.near = 0.12; h.camera.far = 14; this.chama = new V3(20, 2, 20); this.nq = 0; s.shadow.radius = 2.5; scene.add(this.hemi, s, s.target, this.torch); scene.fog = new THREE.Fog(0x445566, 5, 30);
    this.skyU = { uLua: { value: new V3(-0.42, 0.62, -0.7).normalize() }, a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, c: { value: new THREE.Color() }, uN: { value: 0 }, uTime: U.uTime, tRu: { value: RU } }; this.night = 0;
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(90, 24, 16), new THREE.ShaderMaterial({ uniforms: this.skyU, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: CEU })); this.sky.renderOrder = 0.9; this.sky.frustumCulled = false; scene.add(this.sky);
    this.fires(); this.kinds = {}; for (const k in BOX) for (const op of [0, 1]) { const q = new EnvKit({ mat: matOf }); BOX[k](q, op); const im = new THREE.InstancedMesh(q.build(), envMat, 16); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; scene.add(im); this.kinds[k + op] = im; }
    this.cache = new Map(); this.cur = null; this.reg = -1; this.vis = new Set();
  }
  /* a sombra da tocha só precisa das cópias mais próximas */
  soPerto(im) { im.onBeforeShadow = (r, o, c, sc) => { im._n = im.count; if (sc.isPerspectiveCamera) im.count = Math.min(im.count, im.perto ?? im.count); }; im.onAfterShadow = () => { im.count = im._n; }; }
  /* labaredas: cartões virados para a câmera, animados na placa */
  fires() {
    const N = 40, g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(1, 1); g.index = q.index; g.attributes.position = q.attributes.position; g.attributes.uv = q.attributes.uv; this.fa = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); this.fc = new THREE.InstancedBufferAttribute(new Float32Array(N * 3), 3); g.setAttribute('aP', this.fa); g.setAttribute('aC', this.fc); g.instanceCount = 0; this.fg = g;
    const mk = (vs, fs, o) => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec4 aP; attribute vec3 aC; varying vec3 vC; varying vec2 vU; varying float vS; void main(){ vC = aC; vU = uv; vS = fract(aP.x*1.37+aP.z*2.11); ' + vs + ' gl_Position = projectionMatrix*v; }', fragmentShader: 'varying vec3 vC; varying vec2 vU; varying float vS; uniform float uTime; void main(){ ' + fs + '\n#include <colorspace_fragment>\n}' })); m.frustumCulled = false; m.renderOrder = o; this.scene.add(m); return m; };
    this.fm1 = mk('vec4 v = viewMatrix*vec4(aP.xyz+vec3(0.0,aP.w*0.5,0.0),1.0); v.xy += position.xy*vec2(aP.w*0.95,aP.w*1.7);', 'vec2 p = vU*2.0-1.0; float t = uTime*3.2+vS*20.0; p.x += (sin(vU.y*5.0-t*1.7)*0.16+sin(vU.y*9.0-t*2.6)*0.08)*vU.y; float w = 0.62*(1.0-vU.y)*sqrt(vU.y+0.12)*1.75; float d = abs(p.x)/max(w,0.02); float a = smoothstep(1.0,0.35,d)*smoothstep(0.0,0.1,vU.y); float core = smoothstep(0.75,0.0,d+vU.y*0.7); vec3 c = mix(vC,vec3(1.0,0.95,0.75),core); gl_FragColor = vec4(c*a*1.35,a);', 4);
    this.fm2 = mk('vec4 v = viewMatrix*vec4(aP.xyz+vec3(0.0,0.25,0.0),1.0); v.xy += position.xy*aP.w*6.5;', 'float d = length(vU-0.5)*2.0; float a = pow(max(0.0,1.0-d),2.4)*(0.86+0.14*sin(uTime*7.0+vS*30.0)); gl_FragColor = vec4(vC*a*0.4,a);', 5);
  }
  setFires(l) { l = l.slice(0, 40); l.forEach((f, i) => { this.fa.setXYZW(i, f.x, f.y, f.z, f.s); const c = new THREE.Color(f.color); this.fc.setXYZ(i, c.r, c.g, c.b); }); this.fg.instanceCount = l.length; this.fa.needsUpdate = this.fc.needsUpdate = true; }

  /* ---------- monta uma região ---------- */
  build(r) { if (this.cache.has(r)) { const h = this.cache.get(r); this.cache.delete(r); this.cache.set(r, h); return h; } if (this.job && this.job.sobe) { this.job.it.return(); this.job = null; } const it = this.job && this.job.r === r ? this.job.it : this.make(r); this.job = null; let s; while (!(s = it.next()).done); return s.value; }
  /* adianta uma região vizinha, um pedaço por quadro, enquanto nada acontece; devolve true se trabalhou */
  warm(list) {
    if (this.job) { const j = this.job; if (j.it.next().done) this.job = j.sobe || !this.cache.has(j.r) ? null : { r: j.r, sobe: true, it: this.sobe(j.r, this.cache.get(j.r)) }; return true; } if (this.fj) { if (!this.revelando) this.passoFoto(); return true; }
    const r = list.find((q) => q >= 0 && !this.cache.has(q)); if (r != null) { this.job = { r, it: this.make(r) }; return true; }
    const f = this.cur && list.find((q) => q >= 0 && q !== this.reg && this.cache.has(q) && !this.cache.get(q).foto); if (f == null || f === false) return false; this.fj = { r: f, h: this.cache.get(f), it: this.fotografa(f, this.cache.get(f)) }; return true;
  }
  /* manda a região vizinha para a placa aos poucos (malhas e programas), antes que alguém a desenhe inteira:
     sem isto, a primeira face da foto pagava tudo de uma vez */
  *sobe(r, h) {
    const alvo = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType }), cam = new THREE.PerspectiveCamera(90, 1, 0.05, 95), partes = h.g.children.slice(); cam.position.set(GS * CELL / 2, 1.7, GS * CELL / 2);
    try {
      for (let i = 0; i < partes.length && this.cache.get(r) === h && this.reg !== r;) {
        const lote = new Set(); let v = 0; while (i < partes.length && (!lote.size || v + (partes[i].geometry?.attributes.position.count || 0) < 6000)) { v += partes[i].geometry?.attributes.position.count || 0; lote.add(partes[i++]); }
        const volta = this.fotografa(r, h, true), ocultos = [...partes.filter((o) => !lote.has(o)), ...this.scene.children.filter((o) => o !== h.g && !o.isLight && o !== this.sun.target)].filter((o) => o.visible), cortes = [...lote].filter((o) => o.frustumCulled), antes = this.r3.getRenderTarget(), au = this.r3.shadowMap.autoUpdate; ocultos.forEach((o) => (o.visible = false)); cortes.forEach((o) => (o.frustumCulled = false)); this.r3.shadowMap.autoUpdate = false;
        this.r3.setRenderTarget(alvo); this.r3.render(this.scene, cam); this.r3.setRenderTarget(antes); this.r3.shadowMap.autoUpdate = au; ocultos.forEach((o) => (o.visible = true)); cortes.forEach((o) => (o.frustumCulled = true)); volta(); yield;
      }
    } finally { alvo.dispose(); }
  }
  descarta(k, h) {
    this.cache.delete(k); this.scene.remove(h.g); if (this.fj && this.fj.h === h) { this.fj.it.return(); this.fj = null; }
    if (h.foto) { if (h.foto.env !== this.scene.environment) h.foto.env.dispose(); else this.luzVelha = h.foto.env; } h.g.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); });
  }
  /* outra partida, outros corredores: o que estava montado não serve mais. A luz em uso só é solta na troca seguinte */
  esquece() {
    if (this.job) { this.job.it.return(); this.job = null; } if (this.fj) { this.fj.it.return(); this.fj = null; } if (this.luzVelha && this.luzVelha !== this.scene.environment) { this.luzVelha.dispose(); this.luzVelha = null; }
    for (const [k, h] of [...this.cache]) this.descarta(k, h); this.cur = null; this.reg = -1; this.lit = null; this.vis = new Set();
  }
  *make(r) {
    const m = regionMap(r), T = THEME[r], Q = this.Q, R = rngOf({ rs: 311 + r * 53 }), g = new THREE.Group(), out = { g, mods: [], walls: [], fires: [], lights: [], parts: [], T }, opt = { mat: matOf, musgo: T.musgo }, span = GS * CELL, x0 = -HALF;
    /* paredes: quais existem e em que casas encostam */
    const edges = []; const E = (x, y, d) => { const h = d === 1; edges.push({ x: (x + (h ? 0.5 : 0)) * CELL, z: (y + (h ? 0 : 0.5)) * CELL, rot: h ? Math.PI / 2 : 0, cells: [[x, y], h ? [x + 1, y] : [x, y + 1]].filter(([a, b]) => a >= 0 && b >= 0 && a < GS && b < GS).map(([a, b]) => at(a, b)) }); };
    const isGate = (x, y, d) => GATE[d][0] === x && GATE[d][1] === y && m.gates[d] >= 0;
    for (let y = 0; y < GS; y++) for (let x = 0; x < GS; x++) { if (m.wall(x, y, 1) && !isGate(x, y, 1)) E(x, y, 1); if (m.wall(x, y, 2) && !isGate(x, y, 2)) E(x, y, 2); if (x === 0 && !isGate(x, y, 3)) E(-1, y, 1); if (y === 0 && !isGate(x, y, 0)) E(x, -1, 2); }
    const mk = (f, v) => { const k = new EnvKit(opt), rr = rngOf({ rs: 77 + r * 13 + v * 5 }); f(k, rr, v); const L = k.buildLeaves(); return { geo: k.build(), leaf: L }; };
    const inst = (md, n) => { const im = new THREE.InstancedMesh(md.geo, envMat, n); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; im.count = 0; this.soPerto(im); g.add(im); let lf = null; if (md.leaf) { lf = new THREE.InstancedMesh(md.leaf, leafMat, n); lf.frustumCulled = false; lf.receiveShadow = true; lf.castShadow = !!Q.leafShadow; lf.customDepthMaterial = leafDepth; lf.count = 0; lf.instanceMatrix = im.instanceMatrix; g.add(lf); } return { im, lf, list: [] }; };
    const mt = (x, z, rot, flip = 1) => new M4().compose(new V3(x, 0, z), new THREE.Quaternion().setFromAxisAngle(UP, rot + (flip < 0 ? Math.PI : 0)), new V3(1, 1, 1));
    for (let v = 0; v < VAR; v++) { out.mods.push(inst(mk(WALL[r], v), edges.length)); yield; } edges.forEach((e) => { const v = Math.floor(R() * VAR); out.mods[v].list.push({ m: mt(e.x, e.z, e.rot, R() < 0.5 ? 1 : -1), cells: e.cells }); });
    yield;
    /* cunhais nos encontros */
    const vt = new Map(); for (const e of edges) for (const s of [-1, 1]) { const vx = Math.round((e.x + (e.rot ? 0 : s * HALF) + HALF) / CELL), vy = Math.round((e.z + (e.rot ? s * HALF : 0) + HALF) / CELL), k = vy * 20 + vx, q = vt.get(k) || { x: vx, y: vy, h: 0, v: 0, cells: new Set() }; e.rot ? q.v++ : q.h++; e.cells.forEach((c) => q.cells.add(c)); vt.set(k, q); }
    const ps = [...vt.values()].filter((q) => q.h * q.v || q.h + q.v === 1); const pm = inst(mk(POST[r], 0), ps.length + 8); ps.forEach((q) => pm.list.push({ m: mt(q.x * CELL - HALF, q.y * CELL - HALF, Math.floor(R() * 4) * (Math.PI / 2)), cells: [...q.cells] })); out.mods.push(pm);
    yield;
    /* chão com sombra de contato junto às paredes */
    const near = (X, Z) => { let d = 9; for (const e of edges) { const lx = Math.abs(X - e.x), lz = Math.abs(Z - e.z), a = e.rot ? lz : lx, b = e.rot ? lx : lz; if (a > 4 || b > 1.6) continue; d = Math.min(d, Math.hypot(Math.max(0, a - 2), Math.max(0, b - 0.25))); } return d; };
    const plane = (y, down) => { const n = GS * 6, p = [], nn = [], c = [], s = [], ix = [], A = new THREE.Color(T.c[0]), B = new THREE.Color(T.c[1]), t = new THREE.Color(), rc = new THREE.Color({ pedra: 0x5c5a6c, rocha: 0x5a545c, metal: 0x4a5462, madeira: 0x4a2a26, arenito: 0xb08a58 }[T.roof] || 0x555555); for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const X = x0 + (i / n) * span, Z = x0 + (j / n) * span, a = smooth(0, 1.1, near(X, Z)); p.push(X, down && T.roof === 'rocha' ? y + (fbm(X * 0.5, Z * 0.5) - 0.5) * 1.3 : y, Z); nn.push(0, down ? -1 : 1, 0); down ? t.copy(rc) : t.copy(A).lerp(B, smooth(0.4, 0.66, fbm(X * 0.3 + 5, Z * 0.3))); t.multiplyScalar((0.5 + 0.5 * a) * (0.92 + 0.16 * noise(X, Z))); c.push(t.r, t.g, t.b); const f = down ? [0, T.roof === 'rocha' ? 0.6 : 0, T.roof === 'rocha' ? 0.4 : 1, 0] : T.floor; s.push(...f); if (i < n && j < n) { const k = j * (n + 1) + i; down ? ix.push(k, k + 1, k + n + 1, k + 1, k + n + 2, k + n + 1) : ix.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2); } } const G = new THREE.BufferGeometry(), F = (k, a, q) => G.setAttribute(k, new THREE.Float32BufferAttribute(a, q)); F('position', p, 3); F('normal', nn, 3); F('color', c, 3); F('splat', s, 4); F('fxa', new Float32Array((p.length / 3) * 2), 2); G.setIndex(ix); if (T.roof === 'rocha' && down) G.computeVertexNormals(); const M = new THREE.Mesh(G, this.fm); M.receiveShadow = !down; M.renderOrder = 0.5; g.add(M); };
    plane(0, false); if (T.roof) { plane(T.h, true); /* vigas sobre as divisas das casas */ const bc = { pedra: 0x6a6878, rocha: 0x5a3a28, metal: 0x4a5060, madeira: 0x5a3626, arenito: 0xc09a62 }[T.roof], bk = new EnvKit(opt); bk.add(box(4.02, T.roof === 'rocha' ? 0.3 : 0.36, T.roof === 'metal' ? 0.24 : 0.4, 0.04), bc, { p: [0, T.h - 0.16, 0], ao: 0.2 }); if (T.roof === 'pedra') for (const s of [-1, 1]) bk.add(box(0.95, 0.24, 0.36, 0.04), bc, { p: [s * 1.55, T.h - 0.5, 0], r: [0, 0, s * 0.75], ao: 0 }); if (T.roof === 'madeira') bk.add(box(4.0, 0.08, 0.5), 0xe0b04a, { p: [0, T.h - 0.36, 0], ao: 0 }); const bm = inst({ geo: bk.build(), leaf: null }, GS * GS * 2), wset = new Set(edges.map((e) => e.x + '|' + e.z)); for (let y = 0; y < GS; y++) for (let x = 0; x < GS; x++) { if (x < GS - 1 && !wset.has((x + 0.5) * CELL + '|' + y * CELL)) bm.list.push({ m: mt((x + 0.5) * CELL, y * CELL, Math.PI / 2), cells: [at(x, y), at(x + 1, y)] }); if (y < GS - 1 && !wset.has(x * CELL + '|' + (y + 0.5) * CELL)) bm.list.push({ m: mt(x * CELL, (y + 0.5) * CELL, 0), cells: [at(x, y), at(x, y + 1)] }); } bm.im.castShadow = false; out.mods.push(bm); }
    if (T.agua) { const g2 = new THREE.PlaneGeometry(span, span).rotateX(-Math.PI / 2), w = new THREE.Mesh(g2, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uTime: U.uTime, a: this.skyU.a, b: this.skyU.b, w: { value: new THREE.Color(T.agua[0]) }, lim: { value: T.agua[1] }, far: { value: T.fog[1] }, tRu: { value: RU }, uTo: { value: this.chama }, uVP: VP, uVC: VC }, vertexShader: 'varying vec3 vW,vK; void main(){ vec4 q = modelMatrix*vec4(position,1.0); vW = q.xyz; q = viewMatrix*q; vK = q.xyz; gl_Position = projectionMatrix*q; }', fragmentShader: AGUA })); w.position.set(x0 + span / 2, 0.03, x0 + span / 2); w.renderOrder = 1; g.add(w); }
    yield;
    /* saídas: portal com névoa da região vizinha */
    for (let d = 0; d < 4; d++) { if (m.gates[d] < 0) continue; const [gx, gy] = GATE[d], X = gx * CELL + DX[d] * HALF, Z = gy * CELL + DY[d] * HALF, k = new EnvKit(opt), T2 = THEME[m.gates[d]]; k.at(X, 0, Z, d % 2 ? Math.PI / 2 : 0, 1, () => { for (const s of [-1, 1]) { k.at(s * 1.72, 0, 0, 0, 1, () => POST[r](k, R, 0)); k.add(box(0.5, 3.0, 0.9, 0.06), 0x6a6878, { p: [s * 1.62, 1.5, 0], ao: 0.4 }); } k.add(box(4.1, 0.6, 1.0, 0.08), 0x7d7a8a, { p: [0, 3.2, 0], ao: 0 }); k.add(gem(0.3, 0.8, 4), T2.fire, { p: [0, 3.55, 0], glow: 1.2, ao: 0 }); }); const me = new THREE.Mesh(k.build(), envMat); me.castShadow = me.receiveShadow = true; g.add(me); const L = k.buildLeaves(); if (L) g.add(new THREE.Mesh(L, leafMat));
      const pf = new THREE.Mesh(new THREE.PlaneGeometry(2.9, 3), new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uTime: U.uTime, c: { value: new THREE.Color(T2.fog[0]).lerp(new THREE.Color(T2.fire), 0.18) } }, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: `varying vec2 v; uniform vec3 c; uniform float uTime; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } void main(){ vec2 q = v*vec2(3.0,2.4); float a = n(q+vec2(uTime*0.12,-uTime*0.2))*0.6+n(q*2.3-vec2(uTime*0.17,uTime*0.1))*0.4; gl_FragColor = vec4(c*(0.55+1.15*a*(1.1-v.y*0.6)),1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        }` })); pf.position.set(X + DX[d] * 0.3, 1.5, Z + DY[d] * 0.3); pf.rotation.y = d % 2 ? Math.PI / 2 : 0; g.add(pf); out.lights.push({ x: X - DX[d] * 0.5, y: 2, z: Z - DY[d] * 0.5, color: T2.fire, power: 0.7, dist: 7, c: at(gx, gy) }); }
    yield;
    /* marcos, miudezas e mato, em blocos de 3 x 3 casas */
    const blk = new Map(), slot = (x, y) => { const k = Math.floor(x / 4) + Math.floor(y / 4) * 3; if (!blk.has(k)) blk.set(k, new EnvKit(opt)); return blk.get(k); };
    for (const q of m.marks) { const k = slot(q.x / CELL, q.z / CELL); k.at(q.x, q.k === 'arco' ? -0.1 : 0, q.z, q.rot, q.s, () => PROP[q.k](k, R)); yield; }
    const bset = new Map(m.boxes.map((b) => [b.c, b.d]));
    let feitas = 0; for (const c of m.cells) { if (++feitas % 12 === 0) yield; const x = c % GS, y = (c / GS) | 0, k = slot(x, y), ws = [0, 1, 2, 3].filter((d) => m.wall(x, y, d) && !isGate(x, y, d)); if (!ws.length) continue;
      for (const d of ws) { const side = (d + 1) % 4, hasC = m.wall(x, y, side), n = R(); if (hasC && n < 0.42 && T.bits.length && bset.get(c) !== d) { const b = T.bits[Math.floor(R() * T.bits.length)], s = BITS_[b] || 1, X = x * CELL + (DX[d] + DX[side]) * 1.32, Z = y * CELL + (DY[d] + DY[side]) * 1.32; k.at(X, 0, Z, Math.atan2(-DX[d], -DY[d]) + (R() - 0.5) * 0.6, s, () => (BIT[b] ? BIT[b](k, R, BOX) : PROP[b](k, R))); } }
      if (T.grass) for (const d of ws) { const n = Math.round(5 * T.grass * (Q.grass ?? 1)); for (let i = 0; i < n; i++) { const u = (R() - 0.5) * 3.7, o = 1.5 - R() * 0.42, X = x * CELL + DX[d] * o + (DX[d] ? 0 : u), Z = y * CELL + DY[d] * o + (DY[d] ? 0 : u), h = 0.4 + R() * 0.5; for (let q = 0; q < 3; q++) k.frond(X, 0.02, Z, R() * TAU, h * (0.7 + R() * 0.5), 0.2, -2.0 - R() * 2, T.gc[0], T.gc[1], 0.05); } } }
    yield;
    for (const k of blk.values()) { if (k.idx.length) { const M = new THREE.Mesh(k.build(), envMat); M.castShadow = M.receiveShadow = true; g.add(M); } const L = k.buildLeaves(); if (L) { const M = new THREE.Mesh(L, leafMat); M.receiveShadow = true; M.castShadow = !!Q.leafShadow; M.customDepthMaterial = leafDepth; g.add(M); } for (const p of k.parts) { const M = new THREE.Mesh(p.kit.build(), envMat); M.matrixAutoUpdate = false; M.matrix.copy(p.m); g.add(M); out.parts.push({ m: M, M: p.m, a: p.anim }); } for (const l of k.lights) out.lights.push({ ...l, c: at(clamp(Math.round(l.x / CELL), 0, GS - 1), clamp(Math.round(l.z / CELL), 0, GS - 1)) }); for (const f of k.flames) if (f.s > 0) out.fires.push(f); yield; }
    /* tochas nas paredes: espalhadas, sempre perto de quem anda */
    const tk = []; { const cand = []; for (const c of m.cells) for (let d = 0; d < 4; d++) { const x = c % GS, y = (c / GS) | 0; if (m.wall(x, y, d) && !isGate(x, y, d) && bset.get(c) !== d) cand.push([c, d]); } for (const [c, d] of cand.sort(() => R() - 0.5)) { const x = c % GS, y = (c / GS) | 0; if (tk.some((t) => Math.abs(t.x - x) + Math.abs(t.y - y) < 3)) continue; tk.push({ x, y, d }); if (tk.length >= 17) break; } }
    { const k = new EnvKit(opt); k.add(cyl(0.045, 0.03, 0.62, 7), 0x533a28, { p: [0, 0, 0.12], r: [0.42, 0, 0], ao: 0 }); k.add(cyl(0.13, 0.07, 0.22, 8), 0x4a505c, { p: [0, 0.33, 0.26], ao: 0 }); k.add(box(0.12, 0.34, 0.06, 0.02), 0x4a505c, { p: [0, -0.12, 0], ao: 0 }); const im = new THREE.InstancedMesh(k.build(), envMat, Math.max(1, tk.length)), off = [7, 15, 5, 8].includes(r) ? 0.62 : [2, 6].includes(r) ? 0.46 : 0.36; tk.forEach((t, i) => { const X = t.x * CELL + DX[t.d] * (HALF - off), Z = t.y * CELL + DY[t.d] * (HALF - off); im.setMatrixAt(i, new M4().compose(new V3(X, 1.95, Z), new THREE.Quaternion().setFromAxisAngle(UP, Math.atan2(-DX[t.d], -DY[t.d])), new V3(1, 1, 1))); const fx = X - DX[t.d] * 0.26, fz = Z - DY[t.d] * 0.26, c = at(t.x, t.y); out.fires.push({ x: fx, y: 2.36, z: fz, s: 0.44, color: T.fire }); out.lights.push({ x: fx, y: 2.5, z: fz, color: T.fire, power: 1, dist: 8.5, c }); }); im.frustumCulled = false; g.add(im); }
    g.visible = false; this.scene.add(g); this.cache.set(r, out);
    while (this.cache.size > (this.Q.keep || 6)) { const [k, h] = [...this.cache.entries()].find(([q]) => q !== this.reg && q !== r) || []; if (k == null) break; this.descarta(k, h); }
    return out;
  }
  enter(r) { this.lit = null; const h = this.build(r); if (this.cur) this.cur.g.visible = false; this.cur = h; this.reg = r; h.g.visible = true; h.last = null; const T = h.T; this.setFires(h.fires); this.scene.fog.near = 4; this.scene.fog.far = T.fog[1]; this.sky.visible = !T.roof; this.torch.color.setHex(T.fire).lerp(new THREE.Color(0xffc890), 0.8); this.shade(this.night, true); this.acende(h, T, r); }
  /* luz realista da região: foto do lugar, cor das tochas de parede e quanto entra de céu */
  acende(h, T, r) {
    if (this.fj && this.fj.r !== r) { this.fj.it.return(); this.fj = null; }
    if (!h.foto) { if (!this.fj) this.fj = { r, h, it: this.fotografa(r, h) }; /* a primeira partida espera a foto; depois ela chega aos pedaços, atrás do escurecimento */ if (!this.temLuz) while (this.passoFoto()); }
    if (h.foto) usaLuz(this.scene, h.foto, T.roof === 'arenito' ? 0.7 : 1.0); const c = new THREE.Color(T.fire).lerp(new THREE.Color(0xffa050), 0.35); VC.value.set(c.r, c.g, c.b).multiplyScalar(5.2); this.nq = 0; this.sun.castShadow = !T.roof;
  }
  /* põe a cena como a foto precisa (mesmo que seja de uma região vizinha) e devolve quem desfaz */
  fotografa(r, h, soMonta) {
    const m = regionMap(r), T = h.T, c = m.cells.find((q) => m.room[q] && !m.solid[q] && m.deg(q % GS, (q / GS) | 0) > 2) ?? m.cells[0], x = (c % GS) * CELL, z = ((c / GS) | 0) * CELL;
    const monta = () => {
      const a = { cur: this.cur, reg: this.reg, lit: this.lit, vis: this.vis, tp: this.torch.position.clone(), ti: this.torch.intensity, sp: this.sun.position.clone(), st: this.sun.target.position.clone(), kp: this.sky.position.clone(), kv: this.sky.visible, near: this.scene.fog.near, far: this.scene.fog.far }, outra = a.cur !== h;
      if (outra) { a.cur.g.visible = false; h.g.visible = true; this.cur = h; this.reg = r; this.setFires(h.fires); this.sky.visible = !T.roof; this.shade(this.night, true); }
      h.last = null; this.look([c]); this.torch.position.set(x - 0.9, 1.95, z - 0.4); this.torch.intensity = 26; this.sky.position.set(x, 1.7, z); this.sun.target.position.set(x, 0, z); this.sun.position.set(x - 9, 24, z + 7); this.sun.target.updateMatrixWorld(); VP.value.forEach((v) => v.set(0, -1e4, 0)); this.scene.fog.near = 30; this.scene.fog.far = 90;
      return () => {
        h.last = null; this.torch.position.copy(a.tp); this.torch.intensity = a.ti; this.sun.position.copy(a.sp); this.sun.target.position.copy(a.st); this.sky.position.copy(a.kp); this.scene.fog.near = a.near; this.scene.fog.far = a.far;
        if (outra) { h.g.visible = false; a.cur.g.visible = true; this.cur = a.cur; this.reg = a.reg; this.setFires(a.cur.fires); this.sky.visible = a.kv; this.shade(this.night, true); }
        this.lit = a.lit; this.vis = a.vis; if (this.S) this.syncBoxes(this.S); this.nq = 0;
      };
    };
    if (soMonta) return monta();
    return aosPoucos(this.r3, this.scene, new Set([h.g, this.hemi, this.sun, this.sun.target, this.torch, this.sky, this.fm1, this.fm2]), new V3(x + 0.6, 1.75, z + 0.3), 2, monta, () => !this.revelando);
  }
  /* um pedaço da foto pendente; devolve true se ainda falta */
  passoFoto() { const j = this.fj; if (!j) return false; const s = j.it.next(); if (!s.done) return true; j.h.foto = s.value; this.temLuz = true; this.fj = null; if (this.reg === j.r) usaLuz(this.scene, j.h.foto, j.h.T.roof === 'arenito' ? 0.7 : 1.0); return false; }
  /* a região em que se está ainda espera a sua luz */
  get revelando() { return !!this.fj && this.fj.r === this.reg; }
  antes(cam, mexe) {
    cam.updateMatrixWorld(); this.torch.position.copy(this.chama); const p = cam.position, l = this.cur.lights.filter((q) => (!this.lit || this.lit.has(q.c)) && q.power > 0.3).map((q) => [(q.x - p.x) ** 2 + (q.z - p.z) ** 2, q]).concat((this.extra || []).map((q) => [-1, q])).sort((a, b) => a[0] - b[0]), vm = this._vm = cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); for (let i = 0; i < NV; i++) { const e = l[i]; if (e) VP.value[i].set(e[1].x, e[1].y + 0.1, e[1].z); else VP.value[i].set(0, -200, 0); VP.value[i].applyMatrix4(vm); }
    /* enquanto a luz da região chega, a sombra da foto fica: refazê-la a cada pedaço pesava mais que a própria foto */ const f = !this.revelando && this.nq++ % (mexe ? 2 : 8) === 0; if (f) this.r3.shadowMap.needsUpdate = true; return f;
  }
  sombra() {}
  /* n: 0 fim de tarde, 1 noite fechada; regiões cobertas quase não mudam */
  shade(n, force) { if (!force && Math.abs(n - (this.sn ?? -1)) < 0.004) return; this.sn = n; const T = this.cur.T; U.uMol.value = T.molha; const k = T.roof ? n * 0.3 : n, D = new THREE.Color(0x0a1026), M = new THREE.Color(0x8fa8ff), set = (c, a, t, m = D) => c.setHex(a).lerp(m, t * k); set(this.scene.fog.color, T.fog[0], 0.62); set(this.skyU.a.value, T.fog[0], 0.62); set(this.skyU.b.value, T.sky[0], 0.74); set(this.skyU.c.value, T.sky[1], 0.6); this.skyU.uN.value = 0.15 + 0.85 * n; set(this.hemi.color, T.hemi[0], 0.4, new THREE.Color(0x5a70c0)); set(this.hemi.groundColor, T.hemi[1], 0.35); this.hemi.intensity = T.hemi[2] * (1 - 0.2 * k) * (T.roof ? 0.22 : 0.4); set(this.sun.color, T.sun[0], 0.75, M); { const u = this.skyU; { const f = tom(this.scene.fog.color, 0.5, T.roof ? 0.5 : 0.42), l = f.r * 0.3 + f.g * 0.55 + f.b * 0.15; if (l > 0.055) f.multiplyScalar((0.055 + (l - 0.055) * 0.3) / l); } u.a.value.copy(this.scene.fog.color); { const f = tom(u.b.value, 0.45, 0.42), l = f.r * 0.3 + f.g * 0.55 + f.b * 0.15; if (l > 0.09) f.multiplyScalar((0.09 + (l - 0.09) * 0.35) / l); } tom(u.c.value, 0.5, 0.45); tom(this.hemi.color, 0.5); tom(this.hemi.groundColor, 0.5); tom(this.sun.color, 0.5); } this.sun.intensity = T.sun[1] * (1 - 0.3 * k) * (T.roof ? 0 : 0.75); }
  /* casas à vista de (x,y): define o que é desenhado */
  look(cells, only) {
    const key = cells.join() + !!only; if (this.cur.last === key) return; this.cur.last = key; const m = regionMap(this.reg), v = (this.vis = new Set()); for (const c of cells) { const x = c % GS, y = (c / GS) | 0; for (let q = 0; q < GS * GS; q++) if (!v.has(q) && sight(m, x, y, q % GS, (q / GS) | 0, 11)) { v.add(q); } }
    const w = new Set(v); for (const q of v) { const x = q % GS, y = (q / GS) | 0; for (let d = 0; d < 4; d++) if (!m.wall(x, y, d)) w.add(at(x + DX[d], y + DY[d])); }
    const cx = cells[0] % GS, cy = (cells[0] / GS) | 0, dc = (e) => Math.min(...e.cells.map((c) => Math.hypot((c % GS) - cx, ((c / GS) | 0) - cy))); for (const md of this.cur.mods) { let n = 0, L = md.list.filter((e) => e.cells.some((c) => w.has(c)) && (!only || only(e.m))); L = L.map((e) => [dc(e), e]).sort((a, b) => a[0] - b[0]); md.im.perto = L.filter((e) => e[0] < 2.3).length; L = L.map((e) => e[1]); for (const e of L) md.im.setMatrixAt(n++, e.m); md.im.count = n; if (md.lf) md.lf.count = n; md.im.instanceMatrix.needsUpdate = true; } this.lit = w; if (this.S) this.syncBoxes(this.S);
  }
  /* só monta os recipientes das casas que podem aparecer */
  syncBoxes(S) {
    this.S = S; const K = this.kinds, q = new THREE.Quaternion(), M = new M4(), one = new V3(1, 1, 1); for (const k in K) K[k].count = 0; this.marks = [];
    for (const b of S.boxes) { if (b.reg !== this.reg || (this.lit && !this.lit.has(b.c))) continue; const x = b.c % GS, y = (b.c / GS) | 0, wall = b.k !== 'espolio' && b.k !== 'reliquia', im = K[b.k + (b.open && (!b.items.length || wall) ? 1 : 0)], X = x * CELL + (wall ? DX[b.d] * 1.12 : 0.5), Z = y * CELL + (wall ? DY[b.d] * 1.12 : 0.55); if (im.count >= 16) continue; M.compose(new V3(X, 0, Z), q.setFromAxisAngle(UP, Math.atan2(-DX[b.d], -DY[b.d])), one); im.setMatrixAt(im.count++, M); im.instanceMatrix.needsUpdate = true; if (!b.open && b.k !== 'espolio' && b.k !== 'reliquia') this.marks.push({ x: X, z: Z, b, y: b.k === 'espolio' ? 0.95 : 1.35 }); }
  }
  update(p, t, dt, mist) {
    if (this.revelando) this.passoFoto();
    U.uTime.value = t; this.sky.position.copy(p); const s = this.sun, px = Math.round(p.x), pz = Math.round(p.z); s.target.position.set(px, 0, pz); this.cur.T.roof ? s.position.set(px - 3, 26, pz + 4) : s.position.set(px - 9, 24, pz + 7);
    this.mist = lerp(this.mist, mist, Math.min(1, dt * 1.5)); this.shade(this.night); T0.value = t; { const T = this.cur.T, k = this.mist, f = this.scene.fog; f.near = lerp(4, 0.5, k); f.far = lerp(T.fog[1], 9, k); this.torch.intensity = 30 * (0.9 + 0.1 * Math.sin(t * 11) * Math.sin(t * 7.3) + 0.06 * Math.sin(t * 23)); }
    for (const k of this.cur.parts) { const a = k.a; if (!a) continue; const v = a.amp ? Math.sin(t * a.v) * a.amp : t * (a.v || 0), e = new THREE.Euler(a.e === 'x' ? v : 0, a.e === 'y' ? v : 0, a.e === 'z' ? v : 0); k.m.matrix.multiplyMatrices(k.M, new M4().makeRotationFromEuler(e)); k.m.matrixWorldNeedsUpdate = true; }
  }
}
