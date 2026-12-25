/* Ponte entre a simulação e a tela: câmera, personagens, eventos -> efeitos, barras e números. Só lê o estado; nunca o altera. */
import * as THREE from '../vendor/three.module.min.js';
import { HEROES, ATK, MKIT } from '../core/kits.js';
import { ITEMS } from '../core/data.js';
import { regionAt, PIT } from '../core/world.js';
import { clamp, lerp, angDiff, smooth, TAU } from '../core/util.js';
import { buildStage } from './scene.js';
import { makeChar, setLod, LOD } from './chars.js';
import { animate, kick } from './anim.js';
import { makeWeapon, itemGeo, iconSheet, glowOf } from './items3d.js';
import { makeFx, FXC } from './fx.js';
import { U, charMat, outlineMat, plainMat } from './materials.js';
import { Kit, cyl, cylf, gem, box, tor, sph, sheet, rock } from './kit.js';

export const QUALITY = {
  /* near/far: densidade da malha dos campeões na escolha e na partida */
  baixa: { near: 0.42, far: 0.22, tex: 256, leaf: 0.5, shEvery: 2, pr: 1, shadow: 1024, shR: 17, bump: 0, grass: 0.35, mist: 2, lights: 0, parts: 900, fx: 0.5, bloom: false, aa: false },
  media: { near: 0.85, far: 0.4, tex: 512, leaf: 0.7, shEvery: 2, pr: 1.6, shadow: 1024, shR: 19, bump: 1, grass: 0.8, mist: 3, lights: 2, parts: 1800, fx: 0.8, bloom: false, aa: true },
  alta: { near: 1, far: 0.6, tex: 512, shEvery: 1, leafShadow: true, pr: 2, shadow: 2048, shR: 25, bump: 2, grass: 1.2, mist: 5, lights: 5, parts: 3200, fx: 1, bloom: true, aa: true },
};
const V3 = THREE.Vector3, _t = new V3(), _s = new THREE.Sphere(), _f = new THREE.Frustum(), _fm = new THREE.Matrix4();

export class View {
  constructor(canvas, over, qual) {
    this.canvas = canvas; this.over = over; this.ctx = over.getContext('2d'); this.Q = QUALITY[qual] || QUALITY.media; LOD.near = this.Q.near; LOD.far = this.Q.far;
    const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: this.Q.aa && !this.Q.bloom, powerPreference: 'high-performance', stencil: false }));
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.14; r.shadowMap.enabled = this.Q.shadow > 0; r.shadowMap.type = THREE.PCFSoftShadowMap;
    if (!this.Q.leafShadow) { // celular: quatro leituras com mistura no lugar de dezesseis
      const C = THREE.ShaderChunk, s = C.shadowmap_pars_fragment, a = s.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'), b = s.indexOf('#elif', a + 10);
      if (a > 0 && b > a) C.shadowmap_pars_fragment = `${s.slice(0, a)}#elif defined( SHADOWMAP_TYPE_PCF_SOFT )\n vec2 tx = 1.0/shadowMapSize, uv = shadowCoord.xy*shadowMapSize-0.5, f = fract(uv); uv = (floor(uv)+0.5)*tx; shadow = mix(mix(texture2DCompare(shadowMap,uv,shadowCoord.z),texture2DCompare(shadowMap,uv+vec2(tx.x,0.0),shadowCoord.z),f.x),mix(texture2DCompare(shadowMap,uv+vec2(0.0,tx.y),shadowCoord.z),texture2DCompare(shadowMap,uv+tx,shadowCoord.z),f.x),f.y);\n${s.slice(b)}`;
    }
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(40, 1, 0.5, 700); this.units = new Map(); this.projs = new Map(); this.zones = new Map(); this.traps = new Map(); this.lobs = []; this.nums = []; this.onEvent = () => {}; this.zoom = 1; this.shake = 0; this.focus = new V3(0, 1, 0); this.time = 0; this.scale = 1; this.ft = 16; this.slow = 0; this.calm = matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  *build() {
    yield 'Erguendo a ilha'; this.stage = buildStage(this.scene, this.Q, this.r); this.fx = makeFx(this.scene, this.stage.ground, this.Q);
    yield 'Forjando as armas'; const it = iconSheet(this.r); let s; while (!(s = it.next()).done) yield 'Forjando as armas'; this.icons = s.value;
    yield 'Chamando os amaldiçoados'; this.faces = []; for (let i = 0; i < HEROES.length; i++) { this.faces.push(this.portrait(HEROES[i].key)); if (i % 3 === 2) yield 'Chamando os amaldiçoados'; }
    this.buildMenu(); this.post(); this.resize();
    const mark = new Kit(); mark.add(gem(0.16, 0.44, 4), 0xffe8a8, { glow: 1.4, ao: 0 }); this.mark = new THREE.InstancedMesh(mark.build(), plainMat, 40); this.mark.frustumCulled = false; this.mark.count = 0; this.scene.add(this.mark);
    yield 'Acendendo a chama'; this.r.compile(this.scene, this.cam);
  }
  portrait(key) {
    const S = 160, sc = new THREE.Scene(), c = makeChar(key), rt = new THREE.WebGLRenderTarget(S, S, { samples: 4, colorSpace: THREE.SRGBColorSpace }), cam = new THREE.PerspectiveCamera(22, 1, 0.1, 20); sc.add(c.g); c.g.rotation.y = -0.3; animate(c, 1, { v: 0, time: 1 });
    sc.add(new THREE.HemisphereLight(0xd8e0ff, 0x7a5a5a, 2.2)); const d = new THREE.DirectionalLight(0xffe4c8, 3); d.position.set(-2, 3, 4); sc.add(d); const y = 1.66 * c.scale + (key === 'morgana' ? 0.1 : key === 'medusa' ? 0.12 : 0.02); cam.position.set(0, y + 0.12, 2.6); cam.lookAt(0, y - 0.02, 0);
    const r = this.r; r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(sc, cam); const b = new Uint8Array(S * S * 4); r.readRenderTargetPixels(rt, 0, 0, S, S, b); r.setRenderTarget(null); rt.dispose(); c.free();
    const cv = document.createElement('canvas'); cv.width = cv.height = S; const x = cv.getContext('2d'), im = x.createImageData(S, S); for (let j = 0; j < S; j++) im.data.set(b.subarray((S - 1 - j) * S * 4, (S - j) * S * 4), j * S * 4); x.putImageData(im, 0, 0); return cv;
  }

  /* ---------- brilho (só na qualidade alta) ---------- */
  post() {
    if (!this.Q.bloom) return; const T = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.rt = new THREE.WebGLRenderTarget(4, 4, { ...T, samples: 4 }); this.b1 = new THREE.WebGLRenderTarget(4, 4, { ...T, depthBuffer: false }); this.b2 = this.b1.clone();
    const vs = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy,0.0,1.0); }', M = (u, f) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: vs, fragmentShader: 'varying vec2 v;' + f, depthTest: false, depthWrite: false });
    this.mBright = M({ t: { value: null }, px: { value: new THREE.Vector2() } }, 'uniform sampler2D t; uniform vec2 px; void main(){ vec3 c = (texture2D(t,v+px).rgb+texture2D(t,v-px).rgb+texture2D(t,v+px*vec2(1,-1)).rgb+texture2D(t,v+px*vec2(-1,1)).rgb)*0.25; float l = max(c.r,max(c.g,c.b)); gl_FragColor = vec4(min(c*smoothstep(0.95,1.9,l),vec3(4.0)),1.0); }');
    this.mBlur = M({ t: { value: null }, d: { value: new THREE.Vector2() } }, 'uniform sampler2D t; uniform vec2 d; void main(){ vec3 c = texture2D(t,v).rgb*0.227; c += (texture2D(t,v+d*1.38).rgb+texture2D(t,v-d*1.38).rgb)*0.316; c += (texture2D(t,v+d*3.23).rgb+texture2D(t,v-d*3.23).rgb)*0.07; gl_FragColor = vec4(c,1.0); }');
    this.mOut = M({ t: { value: null }, b: { value: null } }, 'uniform sampler2D t,b; void main(){ vec3 c = texture2D(t,v).rgb + texture2D(b,v).rgb*0.55; vec2 q = v-0.5; c *= 1.0-dot(q,q)*0.55; gl_FragColor = vec4(c,1.0);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}');
    this.qs = new THREE.Scene(); this.qm = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mOut); this.qm.frustumCulled = false; this.qs.add(this.qm); this.qc = new THREE.Camera();
  }
  draw() {
    const r = this.r; r.shadowMap.autoUpdate = false; this.fr = (this.fr || 0) + 1; if (this.fr % this.Q.shEvery === 0 || this.fr < 4) r.shadowMap.needsUpdate = true; if (!this.rt) return r.render(this.scene, this.cam);
    const pass = (m, to) => { this.qm.material = m; r.setRenderTarget(to); r.render(this.qs, this.qc); }, w = this.b1.width, h = this.b1.height;
    r.setRenderTarget(this.rt); r.render(this.scene, this.cam); const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    this.mBright.uniforms.t.value = this.rt.texture; this.mBright.uniforms.px.value.set(1.5 / this.rt.width, 1.5 / this.rt.height); pass(this.mBright, this.b1);
    for (let i = 0; i < 3; i++) { const k = 1 + i * 1.4; this.mBlur.uniforms.t.value = this.b1.texture; this.mBlur.uniforms.d.value.set(k / w, 0); pass(this.mBlur, this.b2); this.mBlur.uniforms.t.value = this.b2.texture; this.mBlur.uniforms.d.value.set(0, k / h); pass(this.mBlur, this.b1); }
    this.mOut.uniforms.t.value = this.rt.texture; this.mOut.uniforms.b.value = this.b1.texture; pass(this.mOut, null); r.shadowMap.autoUpdate = sh;
  }
  resize() {
    const w = innerWidth, h = innerHeight, pr = Math.min(devicePixelRatio || 1, this.Q.pr) * this.scale; this.w = w; this.h = h; this.r.setPixelRatio(pr); this.r.setSize(w, h, false); const W = Math.floor(w * pr), H = Math.floor(h * pr); this.pr = pr;
    if (this.rt) { this.rt.setSize(W, H); this.b1.setSize(W >> 2, H >> 2); this.b2.setSize(W >> 2, H >> 2); }
    const o = Math.min(devicePixelRatio || 1, 2); this.over.width = w * o; this.over.height = h * o; this.ctx.setTransform(o, 0, 0, o, 0, 0); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); this.portraitMode = h > w * 1.1; if (this.fx) this.fx.setScale(H / (2 * Math.tan((this.cam.fov * Math.PI) / 360)));
  }
  /* reduz a resolução quando o aparelho não acompanha; volta a subir quando sobra folga */
  adapt(dt) {
    this.ft = lerp(this.ft, dt * 1000, 0.05); this.slow += this.ft > 24 ? dt : this.ft < 17.6 ? -dt * 0.35 : 0;
    if (this.slow > 1.6 && this.scale > 0.55) { this.scale = Math.max(0.55, this.scale - 0.12); this.slow = 0; this.resize(); } else if (this.slow < -6 && this.scale < 1) { this.scale = Math.min(1, this.scale + 0.08); this.slow = 0; this.resize(); }
    this.slow = clamp(this.slow, -7, 2);
  }

  /* ---------- tela inicial e escolha: os dez diante do templo ---------- */
  buildMenu() {
    const g = (this.menu = new THREE.Group()), cx = -23, cz = 34, gy = this.stage.ground; this.mc = { x: cx, z: cz };
    const k = new Kit(); k.add(cylf(1.25, 1.5, 0.35, 10), 0x6e6886, { p: [0, 0.15, 0] }); k.add(cylf(0.42, 0.7, 1.0, 8), 0x5a5470, { p: [0, 0.8, 0] }); k.add(cylf(0.95, 0.4, 0.55, 10), 0xc98a3a, { p: [0, 1.5, 0] }); k.add(tor(0.93, 0.07, 22, 6), 0xf0c060, { p: [0, 1.78, 0], r: [1.57, 0, 0], ao: 0 }); for (let i = 0; i < 9; i++) k.add(rock(i % 5), 0x3a2426, { p: [Math.sin(i * 2.3) * 0.5, 1.78, Math.cos(i * 2.3) * 0.5], s: 0.24, ao: 0 });
    const b = new THREE.Mesh(k.build(), plainMat); b.position.set(cx, gy(cx, cz - 1.5), cz - 1.5); b.castShadow = b.receiveShadow = true; g.add(b); this.brazier = b.position; this.menuL = new THREE.PointLight(0xff8a3a, 60, 26, 1.5); this.menuL.position.set(cx, b.position.y + 3, cz - 0.4); g.add(this.menuL);
    this.mch = HEROES.map((h, i) => { const c = makeChar(h.key), s = i % 2 ? 1 : -1, n = Math.floor(i / 2), a = s * (0.3 + n * 0.16); c.g.position.set(cx + s * (1.75 + n * 1.12), 0, cz + 0.5 - n * 1.25); c.g.position.y = gy(c.g.position.x, c.g.position.z); c.g.rotation.y = -a * 0.5; const w = makeWeapon(h.start, c.mat, c.line && c.line.material); c.bones.haR.add(w); g.add(c.g); c.home = c.g.position.clone(); return c; });
    this.scene.add(g); this.mpos = new V3(cx, 3, cz + 14); this.mlook = new V3(cx, 2, cz - 3); this.moff = [0, 0];
  }
  setMenu(on) { this.menu.visible = on; this.inMenu = on; if (on) { this.clearMatch(); this.stage.setTime(0.42); this.stage.setMist(new Array(16).fill(0), null, -1); this.mt = 0; } else { this.cam.clearViewOffset(); this.moff = [0, 0]; } this.over.getContext('2d').clearRect(0, 0, this.w, this.h); }
  menuFrame(dt, sel, mode) {
    this.time += dt; const t = this.time, f = this.brazier, c = this.mc; this.stage.update(c.x, c.z, t, this.portraitMode, true); U.uHero.value.set(0, -50, 0); U.uHole.value.w = 0;
    if (Math.random() < dt * 60) { this.fx.burst(2, f.x, f.y + 1.95, f.z, { c: [0xffd070, 0xff6a20], v: 0.5, up: 3.0, r: 0.55, size: 0.55, life: 0.9, grav: 1.5, solid: 0.02 }); } if (Math.random() < dt * 14) this.fx.burst(1, f.x, f.y + 2.6, f.z, { c: 0xffb050, v: 0.8, up: 2.6, r: 0.4, size: 0.09, life: 2.4, grav: 0.4 }); this.menuL.intensity = 62 + Math.sin(t * 11) * 6 + Math.sin(t * 23) * 4;
    this.mch.forEach((h, i) => { const on = mode === 'select' && i === sel; h.near = on ? (h.near || 0) + 1 : 0; if (h.near === 3) setLod(h, LOD.near); else if (!on) setLod(h, LOD.far); _t.copy(h.home).project(this.cam); h.g.visible = on || (Math.abs(_t.x) < 1.5 && _t.z < 1); // fora do quadro não gasta malha nem sombra
      animate(h, dt, { v: 0, time: t, wt: ITEMS[HEROES[i].start].wt, cast: on && this.pose > 0 ? { p: 1 - this.pose + 0.2, aim: HEROES[i].q.aim } : null }); if (on) h.g.rotation.y = lerp(h.g.rotation.y, this.turn ?? 0.25, Math.min(1, dt * 8)); }); if (this.pose > 0) this.pose -= dt * 0.8;
    let p, l, off = [0, 0]; const port = this.portraitMode, asp = this.w / this.h;
    if (mode === 'select') { const h = this.mch[sel].home, d = port ? 8.4 : 5.9; const dx = h.x - c.x; p = new V3(h.x + dx * 0.12 + 0.2, h.y + 1.7, h.z + d); l = new V3(h.x, h.y + 1.02, h.z); off = port ? [0, 0.262] : [this.h < 480 ? 0.26 : 0.19, 0.0]; }
    else { const s = this.calm ? 0 : Math.sin(t * 0.13), d = port ? 14.5 : clamp(17 / asp + 1.5, 9.5, 15); p = new V3(c.x + s * 1.6, 2.7 + f.y * 0.4, c.z + d); l = new V3(c.x, port ? 2.9 : 2.6, c.z - 3); off = port ? [0, 0.02] : [0, 0.0]; }
    const k = this.mt === 0 ? 1 : 1 - Math.exp(-dt * 4.5); this.mt = 1; this.mpos.lerp(p, k); this.mlook.lerp(l, k); this.moff[0] = lerp(this.moff[0], off[0], k); this.moff[1] = lerp(this.moff[1], off[1], k);
    this.cam.position.copy(this.mpos); this.cam.lookAt(this.mlook); this.cam.setViewOffset(this.w, this.h, this.moff[0] * this.w, this.moff[1] * this.h, this.w, this.h); this.stage.sky.position.copy(this.cam.position); this.fx.ambient(c.x, c.z, 11, dt); this.fx.update(dt); this.mark.count = 0; this.draw();
  }

  /* ---------- partida ---------- */
  clearMatch() { for (const r of this.units.values()) { this.scene.remove(r.ch.g); r.ch.free(); } this.units.clear(); for (const p of this.projs.values()) this.scene.remove(p.o); this.projs.clear(); this.zones.clear(); for (const t of this.traps.values()) this.scene.remove(t); this.traps.clear(); this.lobs.forEach((l) => this.scene.remove(l.m)); this.lobs = []; this.nums = []; this.fx.clear(); if (this.aimD) this.aimD = null; }
  setMatch(sim) { this.clearMatch(); this.sim = sim; this.watch = sim.S.me; const u = sim.U(sim.S.me); this.focus.set(u.x, this.stage.ground(u.x, u.z), u.z); this.cd = null; this.stage.syncBoxes(sim.S); this.stage.setMist(sim.S.areas, sim.S.ring, -1); this.boxDirty = false; for (const id in sim.S.units) this.rec(sim.S.units[id]); }
  rec(u) {
    let r = this.units.get(u.id); if (r) return r; const mon = u.kind === 'm', ch = makeChar(mon ? u.mon : HEROES[u.hero].key, mon); if (u.elite) { ch.inner.scale.multiplyScalar(1.18); ch.u.uTint.value.setHex(0x3a0c10); } this.scene.add(ch.g);
    r = { ch, u, x0: u.x, z0: u.z, x1: u.x, z1: u.z, dir: u.dir, a: mon ? 1 : 0, flash: 0, wep: null, sp: 0, castT: 0, hitT: 0, h: (mon ? MKIT[u.mon].h * (u.elite ? 1.18 : 1) : 1.95 * ch.scale) + 0.35 }; this.units.set(u.id, r); return r;
  }
  /* guarda a posição antes do passo da simulação, para interpolar entre passos */
  snap() { for (const r of this.units.values()) { r.x0 = r.u.x; r.z0 = r.u.z; } for (const p of this.projs.values()) { p.x0 = p.p.x; p.z0 = p.p.z; } }
  inView(x, y, z, r) { _s.center.set(x, y, z); _s.radius = r; return _f.intersectsSphere(_s); }
  sees(u) { const S = this.sim.S, me = this.sim.U(this.watch); if (!me) return true; if (u === me) return true; if (!me.alive && this.watch === S.me) return true; return this.sim.sees(me, u); }

  events(list) {
    const F = this.fx, G = this.stage.ground, sim = this.sim, at = (id) => sim.U(id), near = (x, z) => Math.hypot(x - this.focus.x, z - this.focus.z) < 26; let stone = false;
    for (const e of list) {
      const u = e.u ? at(e.u) : null, r = u && this.units.get(e.u), vis = u ? r && r.a > 0.3 && near(u.x, u.z) : e.x == null || near(e.x, e.z); this.onEvent(e, u, vis);
      if (e.t === 'loot' || e.t === 'toll' || e.t === 'death' || e.t === 'log') this.boxDirty = true; if (!vis) continue;
      const y = u ? G(u.x, u.z) : e.x != null ? G(e.x, e.z) : 0, me = u && u.id === this.watch;
      switch (e.t) {
        case 'swing': { const k = ATK[e.wt]; if (k.sp) break; const w = glowOf(u.equip.arma), rng = k.range, dl = k.wind * (e.iv / k.iv) * 0.85; if (e.wt === 'lanca') F.slash(u.x, y + 1.0, u.z, e.ang, rng + 0.3, 0.42, { inner: 0.2, glow: w || 0xa8d0e8, delay: dl, dur: 0.18 }); else if (e.wt === 'martelo' || (e.wt === 'espada' && e.combo === 2)) F.slash(u.x, y + 1.05, u.z, e.ang, rng, 2.4, { vert: true, glow: w || 0xc8b8a0, delay: dl, dur: 0.22 }); else F.slash(u.x, y + 1.0, u.z, e.ang, rng, Math.min(k.arc + 0.5, 3.6), { rev: e.combo === 1, tilt: e.combo === 1 ? -0.18 : 0.18, glow: w || 0xb8c8e0, delay: dl, dur: e.wt === 'adaga' ? 0.15 : 0.23 }); break; }
        case 'hit': { r.flash = 1; const pw = clamp(e.d / sim.stats(u).maxHp * 5, 0.2, 1); kick(r.ch, e.ang ?? r.dir + Math.PI, e.src === 'sangue' ? 0.12 : pw); if (e.src !== 'sangue') { r.stop = 0.045 + pw * 0.05; const b = this.units.get(e.by); if (b) b.stop = Math.max(b.stop || 0, 0.04 + pw * 0.04); } const c = e.src === 'sangue' ? [0xff4058, 0x8a1020] : u.kind === 'm' && (u.mon === 'golem' || u.mon === 'ogro') ? [0xd8d0c0, 0x8a8478] : u.kind === 'm' && u.mon === 'espectro' ? [0xc8f0ff, 0x7ab8e0] : [0xffe0b0, 0xe04040]; F.burst(e.crit ? 16 : 8, u.x, y + r.h * 0.5, u.z, { c, v: e.crit ? 6 : 4, up: 2.6, dir: e.ang, spread: 1.6, size: 0.2, life: 0.45, solid: 0.5 }); this.num(u, r, e.d, me ? 'me' : e.crit ? 'crit' : e.src === 'sangue' ? 'dot' : 'hit', e.by === this.watch || me); if (me) { this.shake = Math.min(1, this.shake + clamp(e.d / sim.stats(u).maxHp, 0.03, 0.3) * 2.2); } else if (e.by === this.watch && e.crit) this.shake = Math.min(1, this.shake + 0.16); break; }
        case 'miss': this.num(u, r, 'esquiva', 'miss', true); break;
        case 'heal': if (e.v > 5) { this.num(u, r, '+' + e.v, 'heal', me); F.burst(8, u.x, y + 0.8, u.z, { c: [0x9affa0, 0x4ad070], v: 0.8, up: 2, r: 0.5, size: 0.18, life: 0.8, grav: -0.5 }); } break;
        case 'eat': F.burst(10, u.x, y + 1.2, u.z, { c: [0xa8ffb0, 0xfff0b0], v: 1, up: 1.6, r: 0.4, size: 0.16, life: 0.9, grav: -0.3 }); break;
        case 'level': F.pillar(u.x, u.z, 0xffd870, 1.1, 0.8, 5); F.burst(24, u.x, y + 0.4, u.z, { c: [0xfff0b0, 0xffb040], v: 2.6, up: 4, size: 0.2, life: 0.9 }); F.decal({ x: u.x, z: u.z, r: 2.4, mode: 1, dur: 0.6, fx: 'luz' }); break;
        case 'craft': F.burst(26, u.x, y + 1, u.z, { c: [0xffe080, 0xff7a2a], v: 3.5, up: 4, size: 0.15, life: 0.8 }); if (ITEMS[e.id].r >= 3) F.pillar(u.x, u.z, ITEMS[e.id].r === 4 ? 0xffb02e : 0xc58bf0, 1.4, 0.9, 7); break;
        case 'dodge': F.burst(9, u.x, y + 0.2, u.z, { c: [0xd8d0c4, 0xa89c8c], v: 2.4, up: 0.9, dir: e.ang + Math.PI, spread: 1.6, size: 0.4, life: 0.5, solid: 0.6, grav: 0 }); break;
        case 'cast': { const c = FXC[e.fx] || FXC.aco; r.castT = 0.32 + e.dur; r.castD = 0.32 + e.dur; r.castAim = e.aim; F.burst(12, u.x, y + 1.2, u.z, { c, v: 1.4, up: 1.4, r: 0.7, size: 0.2, life: 0.55, grav: 0 }); if (e.aim === 'eu') F.decal({ x: u.x, z: u.z, r: 1.7, mode: 1, dur: 0.35, fx: e.fx }); break; }
        case 'cone': { const c = FXC[e.fx] || FXC.aco; F.decal({ x: e.x, z: e.z, ang: e.ang, r: e.r, arc: e.arc, mode: 3, dur: 0.42, fx: e.fx }); if (e.fx === 'raio') for (let i = 0; i < 4; i++) { const a = e.ang + (Math.random() - 0.5) * e.arc; F.bolt(u.x, y + 1.2, u.z, e.x + Math.sin(a) * e.r, y + 0.2, e.z + Math.cos(a) * e.r); } if (e.fx === 'garra') for (const q of [-0.35, 0, 0.35]) F.slash(u.x, y + 0.9 + q, u.z, e.ang, e.r, 1.7, { fx: 'garra', inner: 0.6, tilt: 0.3, dur: 0.24, delay: 0.03 }); if (e.fx === 'som') for (let i = 0; i < 3; i++) F.slash(u.x, y + 1.1, u.z, e.ang, e.r * (0.45 + i * 0.27), e.arc, { fx: 'som', inner: 0.82, dur: 0.4, delay: i * 0.08 }); for (let i = 0; i < 3; i++) { const d = e.r * (0.3 + i * 0.28); F.burst(8, e.x + Math.sin(e.ang) * d, y + 0.6, e.z + Math.cos(e.ang) * d, { c, v: 4.5, up: 1.6, dir: e.ang, spread: e.arc, r: d * 0.3, size: 0.24, life: 0.5, solid: e.fx === 'pedra' ? 0.7 : 0.1 }); } if (e.fx === 'pedra') stone = true; break; }
        case 'mark': F.decal({ x: e.x, z: e.z, r: e.r, mode: 0, dur: e.dur, fx: e.u === this.watch ? e.fx : 'perigo' }); if (e.fx === 'lustre') F.chandelier(e.x, e.z, e.dur); if (e.fx === 'luz') F.pillar(e.x, e.z, 0xfff0a0, e.dur + 0.4, e.r * 0.5, 14); break;
        case 'boom': { const c = FXC[e.fx] || FXC.aco, n = Math.min(60, 16 + e.r * 9); F.decal({ x: e.x, z: e.z, r: e.r, mode: 1, dur: 0.5, fx: e.fx }); F.burst(n, e.x, y + 0.4, e.z, { c, v: e.r * 2.2, up: 3.8, r: e.r * 0.4, size: 0.34, life: 0.7, solid: ['pedra', 'areia', 'aco'].includes(e.fx) ? 0.7 : 0.1 }); if (e.fx === 'raio') for (let i = 0; i < 5; i++) { const a = Math.random() * TAU; F.bolt(e.x, y + 6, e.z, e.x + Math.sin(a) * e.r * 0.8, y, e.z + Math.cos(a) * e.r * 0.8); } if (e.fx === 'fogo' || e.fx === 'brasa') { F.burst(n * 0.7, e.x, y + 0.3, e.z, { c, v: 1.2, up: 6, r: e.r * 0.7, size: 0.6, life: 0.7, grav: 2 }); } if (e.fx === 'aco' && u) F.slash(u.x, y + 0.9, u.z, 0, e.r, 6.2, { inner: 0.5, dur: 0.32, glow: glowOf(u.equip && u.equip.arma) || 0xd8e8ff }); if (e.fx === 'pedra') stone = true; this.shake = Math.min(1, this.shake + 0.14 * smooth(16, 4, Math.hypot(e.x - this.focus.x, e.z - this.focus.z)) * Math.min(3, e.r * 0.6)); break; }
        case 'blink': F.burst(22, e.x, y + 1, e.z, { c: FXC.sombra, v: 2.5, up: 1.5, r: 0.4, size: 0.4, life: 0.6, solid: 0.5, grav: 0 }); F.burst(22, u.x, G(u.x, u.z) + 1, u.z, { c: FXC.sombra, v: 2.5, up: 1.5, r: 0.4, size: 0.4, life: 0.6, solid: 0.5, grav: 0 }); break;
        case 'buff': if (e.id === 'fera') { F.pillar(u.x, u.z, 0xff7a3a, 0.9, 1.1, 5); F.burst(30, u.x, y + 1, u.z, { c: FXC.garra, v: 4, up: 3, size: 0.26, life: 0.7 }); } if (e.id === 'intocavel') F.burst(40, u.x, y + 1, u.z, { c: [0x3a1a3a, 0x1a0c1a], v: 5, up: 2, size: 0.4, life: 0.7, solid: 1, grav: 1 }); break;
        case 'wind': F.decal({ x: e.x, z: e.z, ang: e.ang, r: e.r, arc: e.k === 'cone' || e.k === 'sopro' ? e.arc : e.k === 'proj' ? 0.16 : 7, mode: 0, dur: e.dur, fx: 'perigo', a: e.k === 'cone' && e.r < 3 ? 0.7 : 1 }); r.windK = e.k; break;
        case 'claw': case 'slam': case 'breath': r.hitT = 0.3; r.hitK = e.t === 'slam' ? 'circ' : e.t === 'breath' ? 'sopro' : 'cone'; if (e.t === 'claw') F.slash(u.x, y + r.h * 0.4, u.z, e.ang, e.r, e.arc, { fx: 'garra', dur: 0.2 }); else if (e.t === 'slam') { F.decal({ x: e.x, z: e.z, r: e.r, mode: 1, dur: 0.5, fx: 'pedra' }); F.burst(34, e.x, y + 0.2, e.z, { c: [0xb8ac98, 0x8a8070], v: e.r * 2, up: 3, r: e.r * 0.4, size: 0.5, life: 0.7, solid: 0.8 }); this.shake = Math.min(1, this.shake + 0.35 * smooth(14, 3, Math.hypot(e.x - this.focus.x, e.z - this.focus.z))); } else { F.decal({ x: e.x, z: e.z, ang: e.ang, r: e.r, arc: e.arc, mode: 3, dur: 0.6, fx: 'eclipse' }); for (let i = 0; i < 6; i++) F.burst(14, u.x + Math.sin(e.ang) * (3.4 + i), y + 2.4 - i * 0.35, u.z + Math.cos(e.ang) * (3.4 + i), { c: [0xe0a0ff, 0x8a3aff], v: 7, up: 0.4, dir: e.ang, spread: 0.6, size: 0.7, life: 0.55, grav: 0 }); } break;
        case 'pend': case 'thud': F.burst(7, e.x, e.y + G(e.x, e.z), e.z, { c: FXC[e.fx] || FXC.aco, v: 2.4, up: 1.4, size: 0.18, life: 0.35 }); break;
        case 'lob': { const m = new THREE.Mesh(itemGeo(e.id), plainMat); m.scale.setScalar(0.55); this.scene.add(m); this.lobs.push({ m, x: e.x, z: e.z, px: e.px, pz: e.pz, t: 0, dur: e.dur }); F.decal({ x: e.px, z: e.pz, r: 2.6, mode: 0, dur: e.dur, fx: e.u === this.watch ? 'luz' : 'perigo' }); break; }
        case 'snap': F.burst(20, e.x, y + 0.2, e.z, { c: [0xd8e0f0, 0x8a94a4], v: 3, up: 4, size: 0.16, life: 0.6, solid: 0.8 }); break;
        case 'stun': r.stunFx = e.s; if (stone) r.stone = e.s + sim.S.now; break;
        case 'aggro': this.num(u, r, '!', 'warn', true); break;
        case 'death': if (e.mist) break; F.burst(40, u.x, y + 0.8, u.z, { c: u.kind === 'c' ? [0xffd0a0, 0xff5a3a] : [0xb8a8c8, 0x6a5a7a], v: 3.5, up: 4, r: 0.5, size: 0.34, life: 1.0, grav: -2 }); if (u.kind === 'c') F.pillar(u.x, u.z, 0xff6a4a, 1.6, 1, 9); break;
        case 'mist': if (me) F.burst(5, u.x, y + 1, u.z, { c: [0xb8b0d0, 0x8a80a8], v: 1, up: 1, r: 0.6, size: 0.4, life: 0.7, solid: 0.6, grav: 0 }); break;
      }
    }
  }
  num(u, r, v, k, own) { if (!own && k !== 'warn' && Math.random() < 0.5) return; this.nums.push({ x: r.x1 + (Math.random() - 0.5) * 0.7, y: this.stage.ground(u.x, u.z) + r.h, z: r.z1, v: typeof v === 'number' ? '' + v : v, k, t: 0, own }); if (this.nums.length > 40) this.nums.shift(); }

  mkProj(p) {
    const k = new Kit(), f = FXC[p.fx] || FXC.aco; let o, trail = f, orb = 0;
    if (['arco', 'aco', 'prata'].includes(p.fx)) { k.add(cyl(0.025, 0.025, 0.75, 6), 0xc8b090, { r: [1.57, 0, 0], ao: 0 }); k.add(gem(0.06, 0.22, 4), f[0], { p: [0, 0, 0.42], r: [1.57, 0, 0], glow: 1.4, ao: 0 }); for (let i = 0; i < 3; i++) k.add(box(0.012, 0.14, 0.2), 0xe8e0d0, { p: [Math.sin(i * 2.1) * 0.06, Math.cos(i * 2.1) * 0.06, -0.3], r: [0, 0, -i * 2.1], ao: 0 }); }
    else if (p.fx === 'mare') { k.cloth((u, v) => [(u - 0.5) * 6.2, v * 2.1 * Math.sin(0.35 + u * 2.44) + Math.sin(u * 20) * 0.08, -v * v * 0.2 + Math.sin(v * 2.6) * 0.7 - (u - 0.5) ** 2 * 3.2], 0x2a90b8, 0x5ac8d8, { ao: 0, glow: 0.35, top: 0xe8fbff }, 18, 6); }
    else if (p.fx === 'sombra') { k.add(tor(0.3, 0.05, 14, 6), 0xc09aff, { glow: 1.4, ao: 0 }); }
    else { orb = p.boom ? 0.36 : p.fx === 'veu' ? 0.24 : 0.2; k.add(sph(orb, 10, 8), f[0], { glow: 2, ao: 0 }); k.add(tor(orb * 1.5, 0.02, 16, 4), f[1], { r: [1.2, 0, 0], glow: 1.6, ao: 0 }); }
    o = new THREE.Mesh(k.build(), plainMat); o.frustumCulled = false; this.scene.add(o); return { o, p, trail, orb, x0: p.x, z0: p.z, tt: 0 };
  }

  frame(dt, al, input) {
    const sim = this.sim, S = sim.S, G = this.stage.ground, F = this.fx; this.time += dt; const T = this.time, me = sim.U(this.watch), now = S.now - (1 - al) / 30;
    U.uTime.value = T; this.adapt(dt); const mr = me && this.units.get(me.id); if (mr) { const x = lerp(mr.x0, me.x, al), z = lerp(mr.z0, me.z, al); const k = 1 - Math.exp(-dt * 9), lx = this.calm ? 0 : clamp(me.vx * 0.1, -0.8, 0.8), lz = this.calm ? 0 : clamp(me.vz * 0.1, -0.8, 0.8); if (Math.hypot(x - this.focus.x, z - this.focus.z) > 20) this.focus.set(x, G(x, z), z); this.focus.x = lerp(this.focus.x, x + lx, k); this.focus.z = lerp(this.focus.z, z + lz, k); this.focus.y = lerp(this.focus.y, Math.max(0, G(x, z)), k); }
    /* câmera */
    const port = this.portraitMode, d = (port ? 24.5 : 18.5) * this.zoom, pit = port ? 0.99 : 0.93, c = this.cam; c.position.set(this.focus.x, this.focus.y + 0.6 + Math.sin(pit) * d, this.focus.z + Math.cos(pit) * d); c.lookAt(this.focus.x, this.focus.y + 0.6, this.focus.z - (port ? 0.2 : 0.4)); if (this.shake > 0.002 && !this.calm) { const s = this.shake * this.shake * 0.55; c.position.x += Math.sin(T * 61) * s; c.position.y += Math.sin(T * 73 + 1) * s; this.shake *= Math.exp(-dt * 6); } c.updateMatrixWorld(); _f.setFromProjectionMatrix(_fm.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse));
    if (mr) { const p = new V3(this.focus.x, this.focus.y + 1, this.focus.z), v = p.clone(), q = v.clone().lerp(c.position, 1.6 / d).project(c); v.project(c); const B = this.r.domElement; U.uHole.value.set((v.x * 0.5 + 0.5) * B.width, (v.y * 0.5 + 0.5) * B.height, q.z * 0.5 + 0.5, B.height * (port ? 0.1 : 0.15) / this.zoom); U.uHero.value.set(me.x, me.y || 0, me.z); }
    this.stage.setTime(clamp((S.now - 40) / 330, 0, 1)); this.stage.setMist(S.areas, S.ring, dt); this.stage.update(this.focus.x, this.focus.z, T, port); this.stage.sky.position.copy(c.position);
    if (this.boxDirty) { this.stage.syncBoxes(S); this.boxDirty = false; } F.relic(S.relic);

    /* personagens */
    for (const id in S.units) this.rec(S.units[id]);
    for (const [id, r] of this.units) {
      const u = r.u, ch = r.ch; if (S.units[id] !== u) { this.scene.remove(ch.g); ch.free(); this.units.delete(id); continue; }
      const x = lerp(r.x0, u.x, al), z = lerp(r.z0, u.z, al), hy = G(x, z), far = Math.hypot(x - this.focus.x, z - this.focus.z) > (port ? 24 : 27) * Math.max(1, this.zoom), deadT = u.alive ? null : S.now - u.diedAt;
      const want = far || (deadT > 3.4 && u.kind === 'c') ? 0 : u.alive && !this.sees(u) ? 0 : 1; r.a = far ? 0 : lerp(r.a, want, 1 - Math.exp(-dt * 9)); r.x1 = x; r.z1 = z; ch.g.visible = r.a > 0.03 && this.inView(x, hy + r.h * 0.45, z, r.h * 0.6 + 2.6); if (!ch.g.visible) continue;
      const wet = hy < 0; ch.g.position.set(x, Math.max(hy, -0.45), z); r.dir += angDiff(r.dir, u.dir) * (1 - Math.exp(-dt * 22)); ch.g.rotation.y = r.dir;
      const v = Math.hypot(u.vx, u.vz); r.sp = lerp(r.sp, u.dash ? 0 : v, 1 - Math.exp(-dt * 14)); const st = { v: r.sp, rel: r.sp > 0.4 ? angDiff(u.dir, Math.atan2(u.vx, u.vz)) : 0, time: T };
      r.castT -= dt; r.hitT -= dt;
      if (u.kind === 'c') {
        const wp = u.equip.arma; if (wp !== r.wep) { r.wep = wp; if (r.wm) ch.bones.haR.remove(r.wm); r.wm = wp ? makeWeapon(wp, ch.mat, ch.line && ch.line.material) : null; if (r.wm) ch.bones.haR.add(r.wm); } st.wt = wp ? ITEMS[wp].wt : null;
        if (u.swing) { const s = u.swing, D = s.end - s.t0; st.swing = { p: clamp((now - s.t0) / D, 0, 1), hit: (s.hit - s.t0) / D, combo: s.combo }; }
        if (r.castT > 0 && !u.swing) st.cast = { p: 1 - r.castT / r.castD, aim: r.castAim }; if (u.act) st.act = u.act.k; if (u.dash && !u.dash.push) { if (u.dash.dodge) st.dodge = (now - u.dash.t0) / 0.3; else st.leap = true; } st.rest = u.rest; st.low = u.hp < sim.stats(u).maxHp * 0.25;
        if (r.wm) r.wm.visible = !st.act || st.act === 'forja';
        const fera = sim.on(u, 'fera'), bat = sim.on(u, 'intocavel'); ch.inner.scale.setScalar(ch.scale * (fera ? 1.12 : 1)); ch.u.uTint.value.setHex(fera ? 0x4a1804 : sim.on(u, 'escudo') ? 0x2a2820 : u.inMist > S.now - 0.6 ? 0x1c1830 : 0);
        if (bat && Math.random() < dt * 90) F.burst(3, x, hy + 1 + Math.random(), z, { c: [0x2a1428, 0x7a1428], v: 3, up: 1, r: 0.8, size: 0.45, life: 0.5, solid: 1, grav: 1 }); r.bat = bat; if (fera && Math.random() < dt * 24) F.burst(1, x, hy + 1.2, z, { c: 0xff8a3a, v: 0.6, up: 1.4, r: 0.5, size: 0.2, life: 0.6 }); if (sim.on(u, 'cura') && Math.random() < dt * 12) F.burst(1, x, hy + 0.6, z, { c: 0x9affa0, v: 0.4, up: 1.4, r: 0.5, size: 0.14, life: 0.8, grav: 0 });
        if (u.act && u.act.k === 'forja' && Math.random() < dt * 14) F.burst(3, x + Math.sin(u.dir) * 0.7, hy + 0.8, z + Math.cos(u.dir) * 0.7, { c: [0xffe080, 0xff7a2a], v: 2, up: 2.4, size: 0.1, life: 0.45 }); if (wet && v > 1 && Math.random() < dt * 20) F.burst(2, x, 0.05, z, { c: 0xd8f4ff, v: 1.4, up: 1.6, size: 0.14, life: 0.4, solid: 0.4 });
      } else { if (u.wind) st.wind = { p: (now - u.wind.t0) / (u.wind.at - u.wind.t0), k: r.windK }; else if (r.hitT > 0) { st.hitp = 1; st.hitk = r.hitK; } }
      if (sim.on(u, 'stun')) { st.stun = true; if (Math.random() < dt * 10) F.burst(1, x, hy + r.h, z, { c: 0xffe070, v: 1, up: 0.3, r: 0.3, size: 0.14, life: 0.5, grav: 0 }); } if (sim.on(u, 'bleed') && Math.random() < dt * 8) F.burst(1, x, hy + 1, z, { c: 0xd02038, v: 0.6, up: 0.4, r: 0.25, size: 0.15, life: 0.5, solid: 1, grav: -9 }); if (sim.on(u, 'slow') && Math.random() < dt * 7) F.burst(1, x, hy + 0.2, z, { c: 0x9ac8ff, v: 0.3, up: 0.6, r: 0.5, size: 0.14, life: 0.6, grav: 0 });
      if (deadT != null) { st.dead = deadT; st.v = 0; if (deadT > 2) ch.g.position.y -= (deadT - 2) * 0.35; }
      const stone = r.stone > S.now; r.stop = Math.max(0, (r.stop || 0) - dt); if (S.over && u.alive && u.kind === 'c' && !u.swing) st.win = true; if (!stone || !r.froze) animate(ch, r.stop > 0 && u.alive ? dt * 0.12 : dt, st); if (ch.step && u.alive && !wet && u.kind === 'c' && v > 2.4) { const a = r.dir + ch.step * 1.57; F.burst(2, x + Math.sin(a) * 0.14, hy + 0.05, z + Math.cos(a) * 0.14, { c: 0xb8a890, v: 0.5, up: 0.45, r: 0.05, size: 0.26, life: 0.42, solid: 0.4, grav: 0 }); } r.froze = stone; ch.u.uStone.value = lerp(ch.u.uStone.value, stone ? 1 : 0, Math.min(1, dt * 10));
      r.flash = Math.max(0, r.flash - dt * 7); ch.u.uFlash.value = r.flash * 0.6; const hid = u.kind === 'c' && u.bush >= 0 && u.alive ? 0.55 : 1, gh = r.a * hid * (r.bat ? 0.12 : 1) * (deadT > 2.4 ? clamp(3.4 - deadT, 0, 1) : 1); ch.u.uGhost.value = gh; if (ch.lu) ch.lu.uGhost.value = gh; ch.mesh.castShadow = gh > 0.5;
    }
    for (const f of this.stage.smokes) if (Math.random() < dt * 5 && Math.hypot(f.x - this.focus.x, f.z - this.focus.z) < 22) F.burst(1, f.x, f.y, f.z, { c: 0x9a94a4, v: 0.15, up: 0.9, r: 0.1, size: 0.75, life: 2.8, solid: 0.35, grav: 0.15 });
    /* projéteis */
    const live = new Set(); for (const p of S.proj) { live.add(p.id); let q = this.projs.get(p.id); if (!q) { q = this.mkProj(p); this.projs.set(p.id, q); } q.p = p; const x = lerp(q.x0, p.x, al), z = lerp(q.z0, p.z, al), y = G(x, z) + (p.fx === 'mare' ? -0.1 : p.y); q.o.position.set(x, y, z); q.o.rotation.set(0, p.ang, q.orb ? T * 6 : 0); q.tt += dt; const n = p.fx === 'mare' ? 70 : q.orb ? 45 : 26; if (Math.random() < dt * n) { const w = p.fx === 'mare' ? (Math.random() - 0.5) * 5.6 : 0; F.burst(p.fx === 'mare' ? 3 : 1, x + Math.cos(p.ang) * w, y + (w ? 0.5 : 0), z - Math.sin(p.ang) * w, { c: q.trail, v: 0.5, up: w ? 2.5 : 0.4, r: 0.06, size: q.orb ? q.orb * 1.6 : w ? 0.3 : 0.12, life: 0.4, grav: w ? -7 : 0 }); } if (p.fx === 'sombra' && this.units.get(p.by)) { const b = this.units.get(p.by); F.bolt(b.x1, G(b.x1, b.z1) + 1.1, b.z1, x, y, z, 0xa080ff, 0.05); } }
    for (const [id, q] of this.projs) if (!live.has(id)) { this.scene.remove(q.o); q.o.geometry.dispose(); this.projs.delete(id); }
    /* áreas */
    for (const z of S.zones) { let q = this.zones.get(z.id); if (!q) { q = { z }; this.zones.set(z.id, q); F.decal({ x: z.x, z: z.z, r: z.r, mode: 2, dur: 1, fx: z.fx, a: 0.95, hold: () => S.zones.includes(z), follow: z.follow ? () => { const r = this.units.get(z.by); return r && { x: r.x1, z: r.z1 }; } : null }); } const y = G(z.x, z.z), c = FXC[z.fx] || FXC.aco; if (Math.random() < dt * 30) { const a = Math.random() * TAU, d2 = Math.sqrt(Math.random()) * z.r, X = z.x + Math.sin(a) * d2, Z = z.z + Math.cos(a) * d2; if (z.fx === 'raio') { if (Math.random() < 0.5) F.bolt(X, y + 7, Z, X, y, Z); F.burst(4, X, y + 0.2, Z, { c, v: 2.5, up: 2, size: 0.18, life: 0.35 }); } else if (z.fx === 'eclipse') F.burst(2, X, y + 5, Z, { c, v: 0.3, up: -5, size: 0.4, life: 0.8, grav: -6 }); else if (z.fx === 'areia') F.burst(3, X, y + 0.2, Z, { c: [0x3a2a1a, 0xe8b13c], v: 2.4, up: 1.4, size: 0.16, life: 0.6, solid: 1, grav: -4 }); else F.burst(2, X, y + 0.1, Z, { c, v: 0.5, up: 1.2, size: 0.3, life: 0.7, grav: 0 }); } }
    for (const [id, q] of this.zones) if (!S.zones.includes(q.z)) this.zones.delete(id);
    /* armadilhas: as suas sempre; as dos outros só de perto */
    for (const t of S.traps) { let m = this.traps.get(t.id); if (!m) { m = new THREE.Mesh(itemGeo(t.k), plainMat); m.scale.setScalar(1.1); m.rotation.x = -0.75; m.position.set(t.x, G(t.x, t.z) + 0.12, t.z); this.scene.add(m); this.traps.set(t.id, m); } m.visible = t.by === this.watch || (me && Math.hypot(me.x - t.x, me.z - t.z) < 3); }
    for (const [id, m] of this.traps) if (!S.traps.some((t) => t.id === id)) { this.scene.remove(m); this.traps.delete(id); }
    this.lobs = this.lobs.filter((l) => { l.t += dt; const k = l.t / l.dur; if (k >= 1) { this.scene.remove(l.m); return false; } const x = lerp(l.x, l.px, k), z = lerp(l.z, l.pz, k); l.m.position.set(x, G(x, z) + 1.2 + Math.sin(k * 3.14) * 2.6 - k, z); l.m.rotation.set(T * 9, T * 6, 0); return true; });
    /* losangos sobre recipientes fechados por perto */
    let n = 0; const M = new THREE.Matrix4(), Qn = new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), T * 1.6); for (const b of S.boxes) { if ((b.open && !b.items.length) || n >= 40) continue; const dd = Math.hypot(b.x - this.focus.x, b.z - this.focus.z); if (dd > 13) continue; const s = smooth(13, 9, dd) * (b.open ? 0.6 : 1) * (this.near === b ? 1.5 : 1); M.compose(new V3(b.x, G(b.x, b.z) + 1.55 + Math.sin(T * 2.6 + b.x) * 0.1, b.z), Qn, new V3(s, s, s)); this.mark.setMatrixAt(n++, M); } this.mark.count = n; this.mark.instanceMatrix.needsUpdate = true;
    /* mira de habilidade */
    if (input && input.aim && me && me.alive) this.aimAt(me, input.aim); else if (this.aimD) { this.aimOn = false; this.aimD = null; }
    F.ambient(this.focus.x, this.focus.z, me ? me.reg : 0, dt); F.update(dt); this.draw(); this.overlay(dt, me);
  }
  aimAt(me, a) { const ab = this.sim.abilityOf(me, a.slot); if (!ab) return; this.aimS = { x: me.x, z: me.z, ang: a.ang, ...(ab.aim === 'ponto' ? { x: a.px, z: a.pz } : {}) }; if (!this.aimD || this.aimK !== a.slot) { this.aimOn = false; this.aimK = a.slot; const o = ab.ops.find((q) => q.r) || ab.ops[0], tok = (this.aimTok = {}), dir = ab.aim === 'dir', arc = dir ? (o.arc && ab.ops[0].k === 'cone' ? o.arc : o.spread && o.k === 'proj' && !o.homing ? o.spread + 0.1 : 2 * Math.atan(Math.max(0.6, o.w || 0.9) / ab.range)) : 7; this.aimD = this.fx.decal({ x: me.x, z: me.z, ang: a.ang, r: ab.aim === 'dir' ? ab.range : o.r || 4, arc, mode: 0, dur: 99, c: [0xffffff, 0x9ad8ff], fx: '', hold: () => this.aimTok === tok && !!this.aimD, follow: () => this.aimS }); } }

  /* ---------- camada 2D: barras, nomes e números ---------- */
  project(x, y, z) { const v = new V3(x, y, z).project(this.cam); return [(v.x * 0.5 + 0.5) * this.w, (0.5 - v.y * 0.5) * this.h, v.z < 1]; }
  overlay(dt, me) {
    const c = this.ctx, sim = this.sim, S = sim.S, G = this.stage.ground; c.clearRect(0, 0, this.w, this.h); c.textAlign = 'center'; c.lineJoin = 'round';
    for (const r of this.units.values()) {
      const u = r.u; if (!u.alive || r.a < 0.4 || !r.ch.g.visible || r.bat) continue; const mx = sim.stats(u).maxHp, mon = u.kind === 'm'; if (mon && u.hp >= mx && !u.tgt && !u.elite && u.mon !== 'wyrm') continue;
      const [x, y] = this.project(r.x1, r.ch.g.position.y + r.h, r.z1), big = u.mon === 'wyrm', w = big ? 130 : mon ? 40 : 58, h = mon && !big ? 4 : 6, self = u.id === this.watch; r.lag = r.lag == null ? u.hp : u.hp > r.lag ? u.hp : lerp(r.lag, u.hp, Math.min(1, dt * 4));
      c.globalAlpha = r.a; c.fillStyle = 'rgba(10,14,14,.82)'; c.fillRect(x - w / 2 - 1.5, y - h - 1.5, w + 3, h + 3 + (self ? 3 : 0)); c.fillStyle = '#f4e6c8'; c.fillRect(x - w / 2, y - h, (w * clamp(r.lag / mx, 0, 1)), h); c.fillStyle = self ? '#6fd08a' : mon ? '#e0a04a' : '#e8503e'; c.fillRect(x - w / 2, y - h, w * clamp(u.hp / mx, 0, 1), h); if (self) { c.fillStyle = '#7ab8e8'; c.fillRect(x - w / 2, y + 1, (w * u.vigor) / 100, 2); }
      if ((!mon && !self) || big || u.elite) { c.font = '600 12px "Alegreya Sans", sans-serif'; c.lineWidth = 3; c.strokeStyle = 'rgba(10,14,14,.85)'; const t = mon ? u.name + (u.elite ? ' (alfa)' : '') : `${u.level} · ${u.name}`; c.strokeText(t, x, y - h - 5); c.fillStyle = self ? '#d8f4dc' : '#f4ead8'; c.fillText(t, x, y - h - 5); }
      if (u.act && !mon) { const k = clamp((S.now - u.act.t0) / (u.act.end - u.act.t0), 0, 1), R = 13, X = x, Y = y - h - 24; c.lineWidth = 5; c.strokeStyle = 'rgba(10,14,14,.75)'; c.beginPath(); c.arc(X, Y, R, 0, TAU); c.stroke(); c.strokeStyle = '#ffb347'; c.beginPath(); c.arc(X, Y, R, -1.57, -1.57 + TAU * k); c.stroke(); }
    }
    c.globalAlpha = 1;
    this.nums = this.nums.filter((n) => { n.t += dt; const L = n.k === 'crit' ? 1.0 : 0.8; if (n.t > L) return false; const [x, y] = this.project(n.x, n.y + 0.2 + (1 - (1 - n.t / L) ** 2) * 1.1, n.z), s = n.k === 'crit' ? 27 : n.k === 'warn' ? 30 : n.k === 'miss' ? 15 : n.k === 'me' ? 21 : n.k === 'dot' ? 14 : 19, pop = 1 + Math.max(0, 0.14 - n.t) * 4; c.globalAlpha = Math.min(1, (L - n.t) * 3.5) * (n.own ? 1 : 0.55); c.font = `800 ${Math.round(s * pop)}px "Alegreya Sans", sans-serif`; c.lineWidth = 4; c.strokeStyle = 'rgba(16,12,14,.85)'; c.strokeText(n.v, x, y); c.fillStyle = { crit: '#ffc23d', me: '#ff7a66', heal: '#8ef0a0', dot: '#ff8a9a', miss: '#d8e8f0', warn: '#ffc23d' }[n.k] || '#fff6e4'; c.fillText(n.v, x, y); return true; }); c.globalAlpha = 1;
    this.tipXY = this.near ? this.project(this.near.x, G(this.near.x, this.near.z) + 2.1, this.near.z) : null;
  }
  /* ponto do chão sob o ponteiro */
  pick(px, py) { const v = new V3((px / this.w) * 2 - 1, 1 - (py / this.h) * 2, 0.5).unproject(this.cam).sub(this.cam.position).normalize(), o = this.cam.position; let y = this.focus.y; for (let i = 0; i < 3; i++) { const t = (y - o.y) / v.y, x = o.x + v.x * t, z = o.z + v.z * t; if (i === 2) return { x, z }; y = this.stage.ground(x, z); } }
}
