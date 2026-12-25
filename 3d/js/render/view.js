/* A tela do jogador: câmera em primeira pessoa, mãos, personagens e efeitos. Lê a partida; nunca a altera.
   Os turnos chegam como lista de eventos; play() os espalha no tempo para dar para acompanhar quem fez o quê. */
import * as THREE from '../vendor/three.module.min.js';
import { HEROES, TW, TM } from '../core/moves.js';
import { ITEMS, AREAS } from '../core/data.js';
import { GS, CELL, DX, DY, at } from '../core/maps.js';
import { clamp, lerp, angDiff, smooth, TAU } from '../core/util.js';
import { Hall } from './hall.js';
import { THEME } from './themes.js';
import { makeChar, setLod, LOD } from './chars.js';
import { animate, kick } from './anim.js';
import { makeWeapon, itemGeo, iconSheet, glowOf } from './items3d.js';
import { makeFx, FXC } from './fx.js';
import { U, charMat, outlineMat, plainMat } from './materials.js';
import { Kit, cyl, cylf, gem, box, tor, sph, tube, rock } from './kit.js';

export const QUALITY = {
  /* near/far: densidade da malha dos campeões na escolha e na partida */
  baixa: { near: 0.42, far: 0.26, tex: 256, leaf: 0.5, shEvery: 2, pr: 1, shadow: 1024, shR: 17, bump: 0, grass: 0.35, mist: 2, lights: 1, parts: 900, fx: 0.5, bloom: false, aa: false },
  media: { near: 0.85, far: 0.5, tex: 512, leaf: 0.7, shEvery: 2, pr: 1.6, shadow: 1024, shR: 19, bump: 1, grass: 0.8, mist: 3, lights: 3, parts: 1800, fx: 0.8, bloom: false, aa: true },
  alta: { near: 1, far: 0.75, tex: 512, leaf: 0.8, shEvery: 2, leafShadow: true, pr: 2, shadow: 2048, shR: 25, bump: 2, grass: 1.05, mist: 5, lights: 4, parts: 3200, fx: 1, bloom: true, aa: true },
};
const V3 = THREE.Vector3, YAW = [Math.PI, Math.PI / 2, 0, -Math.PI / 2], EYE = 1.62, BACK = 0.5, ease = (t) => t * t * (3 - 2 * t), out = (t) => 1 - (1 - t) ** 3;
/* pele, manga e punho de cada campeão, para as mãos na tela */
const HANDS = { criatura: [0x8aa07a, 0x3a3230, 0x6a5a48], mumia: [0xd8c8a0, 0xcabc94, 0xe0b04a], dracula: [0xd8ccd0, 0x1e1822, 0xa01c30], lobisomem: [0x5a4a40, 0x4a3c34, 0x7a5a3e], sereia: [0x9ad0c0, 0x2a7a86, 0xe0c878], helsing: [0xc89a78, 0x4a3426, 0x8a6444], fantasma: [0xe8e0d4, 0x16141c, 0xe8e0d4], medusa: [0x9ab87a, 0x3a6a4a, 0xe0b04a], morgana: [0xd8b8a8, 0x3a2456, 0xb08ae0], noiva: [0xb8c4c8, 0xe8e4dc, 0xc8d4d8] };
const posOf = (u) => [u.x * CELL, u.y * CELL];

export class View {
  constructor(canvas, over, qual) {
    this.canvas = canvas; this.over = over; this.ctx = over.getContext('2d'); this.Q = QUALITY[qual] || QUALITY.media; LOD.near = this.Q.near; LOD.far = this.Q.far;
    const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: this.Q.aa && !this.Q.bloom, powerPreference: 'high-performance', stencil: false }));
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.14; r.shadowMap.enabled = this.Q.shadow > 0; r.shadowMap.type = THREE.PCFSoftShadowMap;
    { // quatro leituras com mistura no lugar de dezesseis
      const C = THREE.ShaderChunk, s = C.shadowmap_pars_fragment, a = s.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'), b = s.indexOf('#elif', a + 10);
      if (a > 0 && b > a) C.shadowmap_pars_fragment = `${s.slice(0, a)}#elif defined( SHADOWMAP_TYPE_PCF_SOFT )\n vec2 tx = 1.0/shadowMapSize, uv = shadowCoord.xy*shadowMapSize-0.5, f = fract(uv); uv = (floor(uv)+0.5)*tx; shadow = mix(mix(texture2DCompare(shadowMap,uv,shadowCoord.z),texture2DCompare(shadowMap,uv+vec2(tx.x,0.0),shadowCoord.z),f.x),mix(texture2DCompare(shadowMap,uv+vec2(0.0,tx.y),shadowCoord.z),texture2DCompare(shadowMap,uv+tx,shadowCoord.z),f.x),f.y);\n${s.slice(b)}`;
    }
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(60, 1, 0.06, 130); this.units = new Map(); this.nums = []; this.queue = []; this.shots = []; this.onEvent = () => {}; this.shake = 0; this.time = 0; this.scale = 1; this.ft = 16; this.slow = 0; this.calm = matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches; this.inMenu = true; this.box = { w: innerWidth, h: innerHeight };
    this.p = new V3(20, EYE, 20); this.tp = new V3(); this.yaw = 0; this.pitch = 0; this.hand = { t: 9, k: '' }; this.fade = 0; this.hurtA = 0;
  }
  *build() {
    yield 'Erguendo a ilha'; this.hall = new Hall(this.scene, this.Q, this.r); this.fx = makeFx(this.scene, () => 0, this.Q);
    yield 'Forjando as armas'; const it = iconSheet(this.r); let s; while (!(s = it.next()).done) yield 'Forjando as armas'; this.icons = s.value;
    yield 'Chamando os amaldiçoados'; this.faces = []; for (let i = 0; i < HEROES.length; i++) { this.faces.push(this.portrait(HEROES[i].key)); if (i % 3 === 2) yield 'Chamando os amaldiçoados'; }
    yield 'Preparando o templo'; this.buildMenu(); this.buildHands(); this.post(); this.resize();
    const mark = new Kit(); mark.add(gem(0.09, 0.26, 4), 0xffe8a8, { glow: 1.4, ao: 0 }); this.mark = new THREE.InstancedMesh(mark.build(), plainMat, 24); this.mark.frustumCulled = false; this.mark.count = 0; this.scene.add(this.mark);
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
    const port = innerHeight > innerWidth * 1.05, land = !port && innerHeight < 480; this.portraitMode = port; const w = innerWidth, h = !this.inMenu && port ? Math.round(innerHeight * 0.6) : innerHeight; this.w = w; this.h = h;
    const pr = Math.min(devicePixelRatio || 1, this.Q.pr) * this.scale; this.r.setPixelRatio(pr); this.r.setSize(w, h, false); this.canvas.style.height = this.over.style.height = `${h}px`; const W = Math.floor(w * pr), H = Math.floor(h * pr); this.pr = pr; if (this.rt) { this.rt.setSize(W, H); this.b1.setSize(W >> 2, H >> 2); this.b2.setSize(W >> 2, H >> 2); }
    const o = Math.min(devicePixelRatio || 1, 2); this.over.width = w * o; this.over.height = h * o; this.ctx.setTransform(o, 0, 0, o, 0, 0); this.cam.aspect = w / h; this.cam.fov = this.inMenu ? 40 : clamp((2 * Math.atan(Math.tan(0.62) / (w / h)) * 180) / Math.PI, 56, 75); if (this.inMenu === false && land) this.cam.fov = 56; this.cam.updateProjectionMatrix(); if (this.fx) this.fx.setScale(H / (2 * Math.tan((this.cam.fov * Math.PI) / 360)));
  }
  /* reduz a resolução quando o aparelho não acompanha; volta a subir quando sobra folga */
  adapt(dt) {
    this.ft = lerp(this.ft, dt * 1000, 0.05); this.slow += this.ft > 24 ? dt : this.ft < 17.6 ? -dt * 0.35 : 0;
    if (this.slow > 1.6 && this.scale > 0.55) { this.scale = Math.max(0.55, this.scale - 0.12); this.slow = 0; this.resize(); } else if (this.slow < -6 && this.scale < 1) { this.scale = Math.min(1, this.scale + 0.08); this.slow = 0; this.resize(); }
    this.slow = clamp(this.slow, -7, 2);
  }


  /* ---------- tela inicial e escolha: os dez no templo ---------- */
  buildMenu() {
    const g = (this.menu = new THREE.Group()), cx = 20, cz = 17.4; this.mc = { x: cx, z: cz };
    const k = new Kit(); k.add(cylf(1.25, 1.5, 0.35, 10), 0x6e6886, { p: [0, 0.15, 0] }); k.add(cylf(0.42, 0.7, 1.0, 8), 0x5a5470, { p: [0, 0.8, 0] }); k.add(cylf(0.95, 0.4, 0.55, 10), 0xc98a3a, { p: [0, 1.5, 0] }); k.add(tor(0.93, 0.07, 22, 6), 0xf0c060, { p: [0, 1.78, 0], r: [1.57, 0, 0], ao: 0 }); for (let i = 0; i < 9; i++) k.add(rock(i % 5), 0x3a2426, { p: [Math.sin(i * 2.3) * 0.5, 1.78, Math.cos(i * 2.3) * 0.5], s: 0.24, ao: 0 });
    const b = new THREE.Mesh(k.build(), plainMat); b.position.set(cx, 0, cz - 1.5); b.castShadow = b.receiveShadow = true; g.add(b); this.brazier = b.position;
    this.mch = HEROES.map((h, i) => { const c = makeChar(h.key), s = i % 2 ? 1 : -1, n = Math.floor(i / 2), a = s * (0.3 + n * 0.16); c.g.position.set(cx + s * (1.75 + n * 1.12), 0, cz + 0.5 - n * 1.05); c.g.rotation.y = -a * 0.5; const w = makeWeapon(h.start, c.mat, c.line && c.line.material); c.bones.haR.add(w); g.add(c.g); c.home = c.g.position.clone(); return c; });
    this.scene.add(g); this.mpos = new V3(cx, 3, cz + 14); this.mlook = new V3(cx, 2, cz - 3); this.moff = [0, 0];
  }
  setMenu(on) { this.menu.visible = on; this.inMenu = on; this.hands.visible = !on; this.resize(); this.ctx.clearRect(0, 0, this.w, this.h); if (on) { this.clearMatch(); this.hall.enter(9); this.hall.look([at(5, 4), at(3, 5), at(7, 5)], (m) => m.elements[14] < 21); for (const k in this.hall.kinds) this.hall.kinds[k].count = 0; this.scene.fog.near = 14; this.scene.fog.far = 60; this.mt = 0; } else { this.cam.clearViewOffset(); this.moff = [0, 0]; } }
  menuFrame(dt, sel, mode) {
    this.time += dt; const t = this.time, f = this.brazier, c = this.mc; this.hall.update(new V3(c.x, 2.4, c.z + 1.5), t, dt, 0); this.hall.torch.position.set(f.x, 3.2, f.z + 0.9); this.hall.torch.intensity = 26 + Math.sin(t * 11) * 3; this.hall.torch.distance = 22;
    if (Math.random() < dt * 60) this.fx.burst(2, f.x, f.y + 1.95, f.z, { c: [0xffd070, 0xff6a20], v: 0.5, up: 3.0, r: 0.55, size: 0.55, life: 0.9, grav: 1.5, solid: 0.02 }); if (Math.random() < dt * 14) this.fx.burst(1, f.x, f.y + 2.6, f.z, { c: 0xffb050, v: 0.8, up: 2.6, r: 0.4, size: 0.09, life: 2.4, grav: 0.4 });
    this.mch.forEach((h, i) => { const on = mode === 'select' && i === sel; h.near = on ? (h.near || 0) + 1 : 0; if (h.near === 3) setLod(h, LOD.near); else if (!on) setLod(h, LOD.far); const q = h.home.clone().project(this.cam); h.g.visible = on || (Math.abs(q.x) < 1.5 && q.z < 1); animate(h, dt, { v: 0, time: t, wt: ITEMS[HEROES[i].start].wt, cast: on && this.pose > 0 ? { p: 1 - this.pose + 0.2, aim: HEROES[i].q.aim } : null }); if (on) h.g.rotation.y = lerp(h.g.rotation.y, this.turn ?? 0.25, Math.min(1, dt * 8)); }); if (this.pose > 0) this.pose -= dt * 0.8;
    let p, l, off = [0, 0]; const port = this.portraitMode, asp = this.w / this.h;
    if (mode === 'select') { const h = this.mch[sel].home, d = port ? 8.4 : 5.9, dx = h.x - c.x; p = new V3(h.x + dx * 0.12 + 0.2, 1.7, h.z + d); l = new V3(h.x, 1.02, h.z); off = port ? [0, 0.262] : [this.h < 480 ? 0.26 : 0.19, 0]; } else { const s = this.calm ? 0 : Math.sin(t * 0.13), d = port ? 14.5 : clamp(17 / asp + 1.5, 9.5, 15); p = new V3(c.x + s * 1.6, 2.7, c.z + d); l = new V3(c.x, port ? 2.9 : 2.6, c.z - 3); off = port ? [0, 0.02] : [0, 0]; }
    const k = this.mt === 0 ? 1 : 1 - Math.exp(-dt * 4.5); this.mt = 1; this.mpos.lerp(p, k); this.mlook.lerp(l, k); this.moff[0] = lerp(this.moff[0], off[0], k); this.moff[1] = lerp(this.moff[1], off[1], k);
    this.cam.position.copy(this.mpos); this.cam.lookAt(this.mlook); this.cam.setViewOffset(this.w, this.h, this.moff[0] * this.w, this.moff[1] * this.h, this.w, this.h); this.hall.sky.position.copy(this.cam.position); this.fx.update(dt); this.mark.count = 0; this.draw();
  }

  /* ---------- mãos ---------- */
  buildHands() { this.hands = new THREE.Group(); this.hands.visible = false; this.scene.add(this.hands); this.hm = charMat(); this.hm.color.setHex(0x9a9490); this.hl = outlineMat(0.006); this.right = new THREE.Group(); this.left = new THREE.Group(); this.hands.add(this.right, this.left); }
  /* braço que sai do canto da tela e fecha a mão em torno do cabo */
  arm(key, side) {
    const [sk, sl, tr] = HANDS[key], k = new Kit(); k.bones = null; const s = side;
    k.add(tube([[0.16 * s, -0.34, 0.62], [0.07 * s, -0.16, 0.3], [0.0, -0.035, 0.08]], [0.095, 0.078, 0.052], 12, 5), sl, { ao: 0 }); k.add(tor(0.057, 0.017, 18, 7), tr, { p: [0.004 * s, -0.045, 0.1], r: [0.45, 0.2 * s, 0], ao: 0 }); k.add(sph(0.05, 14, 10), sk, { p: [0, -0.008, 0.02], s: [0.95, 0.85, 1.15], ao: 0 });
    for (let i = 0; i < 4; i++) k.add(tube([[0.034 * s, 0.018 - 0.0 * i, -0.03 + i * 0.024], [-0.012 * s, 0.05, -0.034 + i * 0.024], [-0.046 * s, 0.018, -0.032 + i * 0.022], [-0.026 * s, -0.018, -0.03 + i * 0.022]], [0.0145, 0.0145, 0.013, 0.01], 7, 4), sk, { ao: 0 }); k.add(tube([[0.03 * s, -0.012, -0.01], [0.012 * s, -0.012, -0.05], [-0.024 * s, 0.004, -0.056]], [0.017, 0.015, 0.011], 7, 4), sk, { ao: 0 });
    if (key === 'lobisomem' || key === 'criatura') for (let i = 0; i < 4; i++) k.add(gem(0.009, 0.05, 5), key === 'criatura' ? 0x4a4a40 : 0x1a1614, { p: [-0.03 * s, -0.028, -0.03 + i * 0.022], r: [0, 0, 1.9 * s], ao: 0 });
    const g = k.build(true); return new THREE.Mesh(g, this.hm);
  }
  equip(u) {
    const id = u.equip.arma, key = HEROES[u.hero].key, tag = id + key; if (this.wtag === tag) return; this.wtag = tag; this.right.clear(); this.left.clear(); const wt = id ? ITEMS[id].wt : null; this.wt = wt; this.right.add(this.arm(key, 1)); if (id) { const w = makeWeapon(id, this.hm, null); this.wm = w; w.scale.setScalar(wt === 'arco' ? 0.72 : wt === 'adaga' ? 0.95 : 0.8);
      /* as armas são modeladas ao longo de +z, saindo da mão; aqui apontam para cima e para a frente */
      w.rotation.set(...({ arco: [0, Math.PI, 0], lanca: [0.32, Math.PI, 0.1], cajado: [1.05, Math.PI, 0.1], machado: [1.0, Math.PI, 0.12], martelo: [1.0, Math.PI, 0.12], espada: [0.95, Math.PI, 0.16], adaga: [0.8, Math.PI, 0.25] }[wt])); w.position.set(0, 0.0, 0); this.right.add(w); }
    this.left.add(this.arm(key, -1)); if (wt !== 'arco') { const k = new Kit(); k.add(cyl(0.02, 0.016, 0.42, 9), 0x533a28, { p: [0, 0.06, 0], ao: 0 }); k.add(cyl(0.042, 0.026, 0.09, 10), 0x3a3230, { p: [0, 0.27, 0], ao: 0 }); k.add(gem(0.03, 0.08, 6), 0xffc060, { p: [0, 0.31, 0], glow: 2, ao: 0 }); const t = new THREE.Mesh(k.build(), plainMat); this.left.add(t); this.tor = true; } else this.tor = false;
  }

  /* ---------- partida ---------- */
  clearMatch() { for (const r of this.units.values()) { this.scene.remove(r.ch.g); r.ch.free(); } this.units.clear(); this.queue = []; this.shots.forEach((s) => s.m && this.scene.remove(s.m)); this.shots = []; this.nums = []; this.fx.clear(); this.sim = null; }
  setMatch(sim) { this.clearMatch(); this.sim = sim; this.watch = sim.S.me; const u = sim.me(); this.wtag = null; this.region(u.reg); this.snapCam(u); this.fade = 1; }
  region(r) { for (const q of this.units.values()) { this.scene.remove(q.ch.g); q.ch.free(); } this.units.clear(); this.fx.clear(); this.nums = []; this.hall.enter(r); this.hall.syncBoxes(this.sim.S); this.hall.mist = this.sim.S.areas[r] === 2 ? 0.6 : 0; this.hall.torch.distance = 13; }
  who() { return this.sim.U(this.watch); }
  snapCam(u) { const [x, z] = posOf(u); this.p.set(x, EYE, z); this.yaw = YAW[u.dir]; this.look(); }
  look() { const u = this.who(), c = at(u.x, u.y), a = at(clamp(Math.round(this.p.x / CELL), 0, GS - 1), clamp(Math.round(this.p.z / CELL), 0, GS - 1)); this.hall.look(a === c ? [c] : [c, a]); }
  rec(u) { let r = this.units.get(u.id); if (r) return r; const mon = u.kind === 'm', ch = makeChar(mon ? u.mon : HEROES[u.hero].key, mon); if (u.elite) { ch.inner.scale.multiplyScalar(1.15); ch.u.uTint.value.setHex(0x3a0c10); } this.scene.add(ch.g); const [x, z] = posOf(u); r = { ch, u, x, z, dir: YAW[u.dir], a: 0, sp: 0, flash: 0, swingT: 9, castT: 9, hitT: 9, h: (mon ? TM[u.mon].h * (u.elite ? 1.15 : 1) : 1.95 * ch.scale) + 0.3, hp: u.hp }; this.units.set(u.id, r); return r; }

  /* espalha os eventos de um turno no tempo; devolve quanto dura */
  play(list) {
    let t = 0, last = 0, end = 0; const S = this.sim.S, me = this.who(), here = (id) => { const u = S.units[id]; return u && u.reg === me.reg; };
    for (const e of list) {
      const own = e.u && here(e.u), lead = own && ['swing', 'cast', 'slam', 'throw', 'aura'].includes(e.t); let d = 0;
      if (lead) { const seen = e.u === this.watch || this.near(S.units[e.u]) || e.tg === this.watch; if (seen) { if (last) t = Math.max(t, last + 0.3); last = t + 0.0001; end = Math.max(end, t + 0.42); } d = t; } else if (['hit', 'miss', 'stun', 'heal', 'slide', 'death', 'face'].includes(e.t) && last) d = t + 0.2; else d = t * 0.6;
      this.queue.push({ e, at: this.time + d, u: e.u ? S.units[e.u] : null });
    }
    return end;
  }
  near(u) { const m = this.who(); return u && u.reg === m.reg && Math.max(Math.abs(u.x - m.x), Math.abs(u.y - m.y)) <= 7 && this.hall.vis.has(at(u.x, u.y)); }
  shot(from, to, c, kind) { const m = new THREE.Mesh(kind === 'item' ? itemGeo(c) : (this.pg = this.pg || new THREE.SphereGeometry(0.1, 10, 8)), kind === 'item' ? plainMat : new THREE.MeshBasicMaterial({ color: c[0] })); if (kind === 'item') m.scale.setScalar(0.5); this.scene.add(m); this.shots.push({ m, a: from, b: to, t: 0, dur: 0.18 + from.distanceTo(to) * 0.012, c: kind === 'item' ? [0xffc060, 0xff7a2a] : c, kind }); }
  fire(e, u) {
    const S = this.sim.S, F = this.fx, me = this.who(), r = u && this.units.get(u.id), mine = u && u.id === this.watch, vis = u ? u.reg === me.reg && (mine || !!r) : true; this.onEvent(e, u, vis); if (e.t === 'loot' || e.t === 'box' || e.t === 'toll') this.hall.syncBoxes(S); if (e.t === 'craft' || e.t === 'equip' || e.t === 'loot') if (mine) this.equip(u); if (!vis || !u) return;
    const X = r && !mine ? r.x : this.p.x, Z = r && !mine ? r.z : this.p.z, fw = [Math.sin(this.yaw), Math.cos(this.yaw)], H = mine ? 1.2 : r.h, tg = e.tg ? S.units[e.tg] : null, tr = tg && this.units.get(tg.id), tx = tg ? (tr && tg.id !== this.watch ? tr.x : tg.id === this.watch ? this.p.x : tg.x * CELL) : X, tz = tg ? (tr && tg.id !== this.watch ? tr.z : tg.id === this.watch ? this.p.z : tg.y * CELL) : Z;
    const from = () => (mine ? new V3(X + fw[0] * 0.7 - fw[1] * 0.25, 1.3, Z + fw[1] * 0.7 + fw[0] * 0.25) : new V3(X, H * 0.62, Z)), aimP = () => new V3(tg && tg.id === this.watch ? tx - 0 : tx, tg && tg.id === this.watch ? 1.35 : 1.15, tz);
    switch (e.t) {
      case 'swing': { const wt = e.wt || 'garra', far = wt === 'arco' || wt === 'cajado'; if (mine) { this.hand = { t: 0, k: wt, n: (this.hand.n || 0) + 1 }; } else { r.swingT = 0; r.combo = ((r.combo || 0) + 1) % 3; r.lunge = far ? 0 : 1; }
        if (far && tg) this.shot(from(), aimP(), FXC[wt]); else if (mine) { const gl = glowOf(u.equip.arma), a = this.yaw; if (wt === 'lanca' || wt === 'adaga') F.slash(X + fw[0] * 0.6, 1.25, Z + fw[1] * 0.6, a, 2.4, 0.5, { inner: 0.2, glow: gl || 0xc8e0ff, dur: 0.18, delay: 0.06 }); else if (wt === 'martelo') F.slash(X + fw[0] * 0.5, 1.3, Z + fw[1] * 0.5, a, 2.2, 2.2, { vert: true, glow: gl || 0xe0c8a0, dur: 0.24, delay: 0.08 }); else F.slash(X + fw[0] * 0.5, 1.2, Z + fw[1] * 0.5, a, 2.4, 2.0, { rev: this.hand.n % 2, tilt: this.hand.n % 2 ? 0.45 : -0.45, glow: gl || 0xd0dcf4, dur: 0.22, delay: 0.06 }); } else { const a = Math.atan2(tx - X, tz - Z); F.slash(X + Math.sin(a), H * 0.55, Z + Math.cos(a), a, 1.9, 1.9, { fx: u.kind === 'm' ? 'garra' : null, glow: u.kind === 'c' ? glowOf(u.equip.arma) || 0xc8d4ec : null, tilt: 0.4, dur: 0.22, delay: 0.1 }); } break; }
      case 'slam': { r.hitT = 0; r.hitK = u.mon === 'wyrm' ? 'sopro' : 'circ'; r.lunge = 1.2; for (let i = 1; i <= e.n; i++) { const x = (u.x + DX[e.dir] * i) * CELL, z = (u.y + DY[e.dir] * i) * CELL; F.decal({ x, z, r: 2, mode: 1, dur: 0.5, fx: u.mon === 'wyrm' ? 'eclipse' : 'pedra' }); F.burst(22, x, 0.3, z, { c: u.mon === 'wyrm' ? [0xe0a0ff, 0x8a3aff] : [0xb8ac98, 0x8a8070], v: 3, up: 3, r: 0.8, size: 0.36, life: 0.6, solid: 0.6 }); } this.shake = Math.min(1, this.shake + 0.35); break; }
      case 'cast': this.castFx(e, u, r, mine, X, Z, tx, tz, tg, from, aimP); break;
      case 'aura': F.decal({ x: X, z: Z, r: 6, mode: 1, dur: 0.5, fx: e.fx }); for (let i = 0; i < 5; i++) { const a = mine ? this.yaw + (Math.random() - 0.5) * 1.4 : Math.random() * TAU, d = 3 + Math.random() * 3; F.bolt(X + Math.sin(a) * d, 4, Z + Math.cos(a) * d, X + Math.sin(a) * d * 1.1, 0, Z + Math.cos(a) * d * 1.1); } break;
      case 'hit': { const pw = clamp((e.d / this.sim.stats(u).maxHp) * 5, 0.15, 1), b = e.by && this.units.get(e.by); if (mine) { this.hurtA = Math.min(1, 0.35 + pw * 0.6); this.shake = Math.min(1, this.shake + 0.15 + pw * 0.5); this.hurtDir = b ? angDiff(this.yaw, Math.atan2(b.x - this.p.x, b.z - this.p.z)) : null; if (e.guard) F.burst(14, X + fw[0], 1.2, Z + fw[1], { c: [0xffffff, 0xffd080], v: 3, up: 2, size: 0.1, life: 0.35 }); this.num(X + fw[0] * 2.2, 0.75, Z + fw[1] * 2.2, `−${e.d}`, 'me'); }
        else { r.flash = 1; r.hp = Math.max(0, r.hp - e.d); const ang = b ? Math.atan2(r.x - b.x, r.z - b.z) : e.by === this.watch ? this.yaw : r.dir + Math.PI; kick(r.ch, ang, e.src === 'sangue' ? 0.12 : pw); r.stop = 0.05 + pw * 0.05; const c = e.src === 'sangue' ? [0xff4058, 0x8a1020] : ['golem', 'ogro'].includes(u.mon) ? [0xd8d0c0, 0x8a8478] : u.mon === 'espectro' ? [0xc8f0ff, 0x7ab8e0] : [0xffe0b0, 0xe04040]; F.burst(e.crit ? 20 : 10, r.x, r.h * 0.55, r.z, { c, v: e.crit ? 4 : 2.6, up: 2.4, size: 0.13, life: 0.45, solid: 0.5 }); this.num(r.x, r.h * 0.6, r.z, e.d, e.crit ? 'crit' : e.src === 'sangue' ? 'dot' : 'hit'); if (e.by === this.watch && e.crit) this.shake = Math.min(1, this.shake + 0.2); } break; }
      case 'miss': if (mine) this.num(X + fw[0] * 2.2, 0.95, Z + fw[1] * 2.2, 'errou', 'miss'); else { this.num(r.x, r.h * 0.9, r.z, 'errou', 'miss'); r.ch.push = [(Math.random() < 0.5 ? -1 : 1) * 0.45, 0]; } break;
      case 'heal': if (e.v > 4) { if (mine) { this.healA = 1; this.num(X + fw[0] * 2.2, 0.85, Z + fw[1] * 2.2, `+${e.v}`, 'heal'); } else { r.hp = u.hp; this.num(r.x, r.h * 0.9, r.z, `+${e.v}`, 'heal'); F.burst(8, r.x, 0.9, r.z, { c: [0x9affa0, 0x4ad070], v: 0.8, up: 2, r: 0.5, size: 0.14, life: 0.8, grav: -0.5 }); } } break;
      case 'stun': if (e.fx === 'pedra' && r) r.stone = S.t + e.n; if (mine) this.num(X + fw[0] * 2.2, 1.3, Z + fw[1] * 2.2, 'atordoado', 'warn'); break;
      case 'level': if (mine) F.burst(26, X + fw[0] * 1.6, 0.6, Z + fw[1] * 1.6, { c: [0xfff0b0, 0xffb040], v: 1.4, up: 3.5, r: 1, size: 0.13, life: 1.1 }); break;
      case 'craft': if (mine) { this.hand = { t: 0, k: 'forja' }; F.burst(30, X + fw[0] * 1.1, 1.1, Z + fw[1] * 1.1, { c: [0xffe080, 0xff7a2a], v: 1.8, up: 2.8, size: 0.08, life: 0.8 }); } break;
      case 'act': if (mine) this.hand = { t: 0, k: e.k }; else r.actK = e.k; break;
      case 'guard': if (mine) this.hand = { t: 0, k: 'guarda' }; else { this.num(r.x, r.h * 0.9, r.z, 'defende', 'miss'); } break;
      case 'eat': if (mine) this.hand = { t: 0, k: 'come' }; break; case 'aggro': this.num(r.x, r.h, r.z, '!', 'warn'); break;
      case 'wind': r.windT = 0; F.decal({ x: (u.x + DX[u.dir]) * CELL, z: (u.y + DY[u.dir]) * CELL, r: 1.95, mode: 0, dur: 9, fx: 'perigo', hold: () => u.alive && !!u.wind }); if (this.sim.gap(u, me) <= 3) this.num(r.x, r.h, r.z, 'prepara um golpe!', 'warn'); break;
      case 'snap': F.burst(20, X + (mine ? fw[0] : 0), 0.3, Z + (mine ? fw[1] : 0), { c: [0xd8e0f0, 0x8a94a4], v: 2, up: 3, size: 0.12, life: 0.6, solid: 0.8 }); break;
      case 'throw': this.hand = mine ? { t: 0, k: 'joga' } : this.hand; this.shot(from(), aimP(), e.id, 'item'); break;
      case 'buff': if (e.id === 'fera') F.burst(30, X, 1, Z, { c: FXC.garra, v: 3, up: 3, size: 0.2, life: 0.7 }); break;
      case 'death': if (mine) { this.deadT = 0; break; } r.deadT = 0; F.burst(34, r.x, 0.9, r.z, { c: u.kind === 'c' ? [0xffd0a0, 0xff5a3a] : [0xb8a8c8, 0x6a5a7a], v: 2.4, up: 3, r: 0.5, size: 0.24, life: 1, grav: -2 }); break;
    }
  }
  castFx(e, u, r, mine, X, Z, tx, tz, tg, from, aimP) {
    const F = this.fx, c = FXC[e.fx] || FXC.aco, a = mine ? this.yaw : Math.atan2(tx - X, tz - Z) || r.dir, S = Math.sin(a), C = Math.cos(a); if (mine) this.hand = { t: 0, k: 'magia' }; else { r.castT = 0; r.dirLock = a; }
    F.burst(12, X + S * (mine ? 1 : 0.4), 1.2, Z + C * (mine ? 1 : 0.4), { c, v: 1.2, up: 1.2, r: 0.4, size: 0.16, life: 0.5, grav: 0 });
    const ring = (x, z, R) => { F.decal({ x, z, r: R, mode: 1, dur: 0.55, fx: e.fx }); F.burst(26, x, 0.4, z, { c, v: R, up: 3, r: R * 0.4, size: 0.26, life: 0.7, solid: ['pedra', 'areia', 'aco'].includes(e.fx) ? 0.7 : 0.1 }); };
    if (e.at === 'volta' || e.at === 'eu') ring(X, Z, Math.max(2.4, e.r * 4)); if (e.at === 'volta' && e.fx === 'veu') for (const id of e.ids) { const q = this.units.get(id); if (q) this.shot(from(), new V3(q.x, 1.2, q.z), c); }
    if (e.at === 'leque') { F.decal({ x: X, z: Z, ang: a, r: e.r * 4 + 1, arc: 1.5, mode: 3, dur: 0.5, fx: e.fx }); for (let i = 0; i < 3; i++) { if (e.fx === 'som') F.slash(X, 1.2, Z, a, (e.r * 4 * (i + 1)) / 3, 1.3, { fx: 'som', inner: 0.84, dur: 0.45, delay: i * 0.08 }); F.burst(12, X + S * (2 + i * 2.4), 0.7, Z + C * (2 + i * 2.4), { c, v: 3.4, up: 1.6, dir: a, spread: 1.4, r: 0.7, size: 0.2, life: 0.55, solid: e.fx === 'pedra' ? 0.7 : 0.1 }); } if (this.wt === 'arco' && mine && e.slot === 'w') for (let i = -1; i <= 1; i++) this.shot(from(), new V3(X + Math.sin(a + i * 0.25) * 14, 1.1, Z + Math.cos(a + i * 0.25) * 14), FXC.arco); }
    if (e.at === 'linha') { const L = e.r * 4; if (e.fx === 'prata') { for (let i = 0; i < 2; i++) this.shot(from().add(new V3(C * (i ? 0.15 : -0.15), 0, -S * (i ? 0.15 : -0.15))), new V3(X + S * L, 1.2, Z + C * L), c); } else for (let i = 1; i <= e.r * 2; i++) F.burst(12, X + S * i * 2, 0.6, Z + C * i * 2, { c, v: 1.6, up: 3, dir: a, spread: 2.4, r: 0.8, h: 1.6, size: 0.3, life: 0.7, delay: i * 0.05, solid: e.fx === 'morcego' ? 0.9 : 0.1 }); }
    if (e.at === 'alvo' && tg) { if (e.fx === 'raio') for (let i = 0; i < 4; i++) F.bolt(...from().toArray(), tx + (Math.random() - 0.5), 0.6 + Math.random(), tz + (Math.random() - 0.5)); else if (e.fx === 'garra') for (const q of [-0.3, 0, 0.3]) F.slash(tx - S * 1.6, 1.1 + q, tz - C * 1.6, a, 1.9, 1.6, { fx: 'garra', inner: 0.6, tilt: 0.35, dur: 0.26, delay: 0.1 }); else if (e.fx === 'sangue') { this.shot(aimP(), from(), c); this.shot(aimP(), from().add(new V3(0, 0.25, 0)), c); } else this.shot(from(), aimP(), c); if (e.fx === 'sombra') F.bolt(...from().toArray(), tx, 1.1, tz, 0xa080ff, 0.05); }
    if (e.at === 'area' && tg) { ring(tx, tz, 3); if (e.fx === 'lustre') F.chandelier(tx, tz, 0.3); if (e.fx === 'luz') F.pillar(tx, tz, 0xfff0a0, 0.9, 1.5, 9); if (e.fx === 'fogo') F.burst(36, tx, 0.3, tz, { c, v: 0.9, up: 5, r: 1.4, size: 0.45, life: 0.8, grav: 2 }); if (e.fx === 'runa') this.shot(from(), aimP(), c); }
    if (e.slot === 'r') this.shake = Math.min(1, this.shake + 0.25);
  }
  num(x, y, z, v, k) { const q = this.nums.filter((n) => n.t < 0.45 && Math.hypot(n.x - x, n.z - z) < 1.6).length; this.nums.push({ x: x + (Math.random() - 0.5) * 0.3, y: y - q * 0.3, z, v: String(v), k, t: 0 }); if (this.nums.length > 24) this.nums.shift(); }

  frame(dt) {
    const sim = this.sim, S = sim.S, F = this.fx, me = this.who(); this.time += dt; const T = this.time; this.adapt(dt);
    if (this.queue.length) { const now = this.queue.filter((q) => q.at <= T); if (now.length) { this.queue = this.queue.filter((q) => q.at > T); for (const q of now) this.fire(q.e, q.u); } }
    /* câmera: desliza entre casas, balança com o passo */
    if (this.hall.reg !== me.reg) { this.region(me.reg); this.snapCam(me); this.fade = 1; } this.equip(me); const [mx, mz] = posOf(me), dx = mx - this.p.x, dz = mz - this.p.z, d = Math.hypot(dx, dz), sp = this.calm ? 1e3 : Math.max(9, d * 7); if (d > 9) { this.p.x = mx; this.p.z = mz; } else if (d > 0.001) { const k = Math.min(1, (sp * dt) / d); this.p.x += dx * k; this.p.z += dz * k; this.walk = (this.walk || 0) + dt * 9.5; this.bob = Math.min(1, (this.bob || 0) + dt * 8); } else this.bob = Math.max(0, (this.bob || 0) - dt * 6); const ad = angDiff(this.yaw, YAW[me.dir]); this.yaw += Math.abs(ad) < 0.004 || this.calm ? ad : ad * (1 - Math.exp(-dt * 15)); this.look();
    this.shake *= Math.exp(-dt * 6); this.hurtA = Math.max(0, this.hurtA - dt * 1.7); this.healA = Math.max(0, (this.healA || 0) - dt * 1.6); this.fade = Math.max(0, this.fade - dt * 1.8); if (me.alive) this.deadT = null; else this.deadT = (this.deadT ?? 0) + dt; const h = this.hand; h.t += dt; const jab = ['magia', 'forja', 'busca', 'guarda', 'come', 'descanso'].includes(h.k) ? 0 : Math.sin(clamp(h.t / 0.34, 0, 1) * Math.PI) * 0.4;
    const c = this.cam, s = this.calm ? 0 : this.shake * this.shake * 0.22, bb = this.calm ? 0 : this.bob, sx = Math.sin(this.yaw), cz = Math.cos(this.yaw), fall = this.deadT != null ? ease(clamp(this.deadT / 0.7, 0, 1)) : 0, back = (BACK - jab) * (1 - fall), peek = h.k === 'busca' ? Math.sin(clamp(h.t / 0.55, 0, 1) * Math.PI) : 0;
    c.position.set(this.p.x - sx * back + Math.sin(T * 61) * s, EYE - fall * 1.1 - peek * 0.22 + Math.abs(Math.sin(this.walk || 0)) * 0.055 * bb + Math.sin(T * 1.6) * 0.008 + Math.sin(T * 73 + 1) * s, this.p.z - cz * back); c.rotation.order = 'YXZ'; c.rotation.set(-0.055 - peek * 0.3 + fall * 0.12, this.yaw + Math.PI, fall * 0.35 + Math.sin(this.walk || 0) * 0.008 * bb); c.updateMatrixWorld(); U.uHero.value.set(0, -50, 0);
    this.hall.update(c.position, T, dt, S.areas[me.reg] === 2 ? 0.62 : 0); this.drawHands(dt, T, me, bb);

    /* quem está na região */
    for (const id in S.units) { const u = S.units[id]; if (u.reg === me.reg && u.id !== this.watch && (u.alive || this.units.has(u.id))) this.rec(u); }
    for (const [id, r] of this.units) {
      const u = r.u, ch = r.ch; if (S.units[id] !== u || u.id === this.watch || (u.reg !== me.reg && (r.gone = (r.gone || 0) + dt) > 0.35)) { this.scene.remove(ch.g); ch.free(); this.units.delete(id); continue; }
      if (u.reg !== me.reg) { r.a = Math.max(0, r.a - dt * 4); } const [x, z] = u.reg === me.reg ? posOf(u) : [r.x, r.z], ex = x - r.x, ez = z - r.z, dd = Math.hypot(ex, ez), v0 = Math.max(8, dd * 6), k = dd > 0.001 ? Math.min(1, (v0 * dt) / dd) : 0; r.x += ex * k; r.z += ez * k; const v = dd > 0.05 ? 4.2 : 0; r.sp = lerp(r.sp, v, 1 - Math.exp(-dt * 14));
      const deadT = u.alive ? null : (r.deadT = (r.deadT || 0) + dt), lit = this.hall.lit && this.hall.lit.has(at(clamp(Math.round(r.x / CELL), 0, 10), clamp(Math.round(r.z / CELL), 0, 10))), sneak = u.kind === 'c' && u.stance === 'furtiva' && u.alive, seen = !u.alive || !sneak || sim.sees(me, u); r.a = lerp(r.a, seen && u.reg === me.reg ? 1 : 0, 1 - Math.exp(-dt * 9)); ch.g.visible = lit && r.a > 0.03 && !(deadT > 3.4); r.vis = ch.g.visible; r.swingT += dt; r.castT += dt; r.hitT += dt; if (r.windT != null) r.windT += dt; if (!ch.g.visible) { r.hp = u.hp; continue; }
      const want = r.castT < 0.4 && r.dirLock != null ? r.dirLock : dd > 0.3 ? Math.atan2(ex, ez) : YAW[u.dir]; r.dir += angDiff(r.dir, want) * (1 - Math.exp(-dt * 14)); const lg = r.lunge && (r.swingT < 0.45 || r.hitT < 0.45) ? Math.sin(clamp(Math.min(r.swingT, r.hitT) / 0.45, 0, 1) * Math.PI) * 0.9 * r.lunge : 0; const nx = this.p.x - r.x, nz = this.p.z - r.z, nd = Math.hypot(nx, nz), cl = u.alive && u.reg === me.reg && nd > 2.5 && nd < 4.6 && Math.min(Math.abs(nx), Math.abs(nz)) < 1 ? (u.mon === 'wyrm' ? 0 : 0.85) : 0; r.cl = lerp(r.cl || 0, cl, 1 - Math.exp(-dt * 7)); ch.g.position.set(r.x + Math.sin(r.dir) * lg + (nx / (nd || 1)) * r.cl, 0, r.z + Math.cos(r.dir) * lg + (nz / (nd || 1)) * r.cl); ch.g.rotation.y = r.dir;
      const st = { v: r.sp, rel: 0, time: T }; if (u.kind === 'c') { const wp = u.equip.arma; if (wp !== r.wep) { r.wep = wp; if (r.wm) ch.bones.haR.remove(r.wm); r.wm = wp ? makeWeapon(wp, ch.mat, ch.line && ch.line.material) : null; if (r.wm) ch.bones.haR.add(r.wm); } st.wt = wp ? ITEMS[wp].wt : null; if (r.swingT < 0.45) st.swing = { p: r.swingT / 0.45, hit: 0.4, combo: r.combo || 0 }; else if (r.castT < 0.5) st.cast = { p: r.castT / 0.5, aim: 'dir' }; if (u.act) { st.act = u.act.k === 'forja' ? 'forja' : u.act.k === 'descanso' ? null : 'busca'; st.rest = u.act.k === 'descanso'; } st.low = u.hp < sim.stats(u).maxHp * 0.25; if (r.wm) r.wm.visible = !st.act || st.act === 'forja'; const fera = sim.on(u, 'fera'); ch.inner.scale.setScalar(ch.scale * (fera ? 1.1 : 1)); ch.u.uTint.value.setHex(fera ? 0x4a1804 : sim.on(u, 'escudo') ? 0x2a2820 : 0); } else { if (u.wind && u.alive) st.wind = { p: Math.min(1, (r.windT || 0) / 0.5), k: u.mon === 'wyrm' ? 'sopro' : 'circ' }; else if (r.hitT < 0.4) { st.hitp = 1; st.hitk = r.hitK; } else if (r.swingT < 0.16) st.wind = { p: r.swingT / 0.16, k: 'cone' }; else if (r.swingT < 0.45) { st.hitp = 1; st.hitk = 'cone'; } else if (r.castT < 0.4) { st.hitp = 1; st.hitk = 'proj'; } }
      const stunned = u.alive && u.free > S.t + 1 && !u.act && S.t < (u.noStun || 0); if (stunned) { st.stun = true; if (Math.random() < dt * 10) F.burst(1, r.x, r.h, r.z, { c: 0xffe070, v: 0.7, up: 0.3, r: 0.3, size: 0.1, life: 0.5, grav: 0 }); } if (sim.on(u, 'bleed') && Math.random() < dt * 8) F.burst(1, r.x, 1, r.z, { c: 0xd02038, v: 0.4, up: 0.4, r: 0.2, size: 0.09, life: 0.5, solid: 1, grav: -9 }); if (sim.on(u, 'slow') && Math.random() < dt * 7) F.burst(1, r.x, 0.3, r.z, { c: 0x9ac8ff, v: 0.3, up: 0.6, r: 0.5, size: 0.1, life: 0.6, grav: 0 });
      if (deadT != null) { st.dead = deadT; st.v = 0; if (deadT > 2) ch.g.position.y -= (deadT - 2) * 0.35; } const stone = r.stone >= S.t && u.alive; r.stop = Math.max(0, (r.stop || 0) - dt); if (S.over && u.alive && u.kind === 'c') st.win = true; if (!stone || !r.froze) animate(ch, r.stop > 0 && u.alive ? dt * 0.12 : dt, st); r.froze = stone; ch.u.uStone.value = lerp(ch.u.uStone.value, stone ? 1 : 0, Math.min(1, dt * 10)); r.flash = Math.max(0, r.flash - dt * 6); ch.u.uFlash.value = r.flash * 0.6; const gh = r.a * (sneak ? 0.55 : 1) * (sim.on(u, 'intocavel') ? 0.2 : 1) * (deadT > 2.4 ? clamp(3.4 - deadT, 0, 1) : 1); ch.u.uGhost.value = gh; if (ch.lu) ch.lu.uGhost.value = gh;
      if (this.queue.length === 0) r.hp = u.hp;
    }
    this.shots = this.shots.filter((q) => { q.t += dt; const k = q.t / q.dur; if (k >= 1) { this.scene.remove(q.m); F.burst(10, q.b.x, q.b.y, q.b.z, { c: q.c, v: 2, up: 1.4, size: 0.14, life: 0.35 }); return false; } q.m.position.lerpVectors(q.a, q.b, k); if (q.kind === 'item') { q.m.position.y += Math.sin(k * 3.14) * 1.1; q.m.rotation.set(T * 9, T * 6, 0); } F.burst(1, q.m.position.x, q.m.position.y, q.m.position.z, { c: q.c, v: 0.3, up: 0.3, r: 0.05, size: 0.15, life: 0.35, grav: 0 }); return true; });
    for (const z of S.zones) if (z.reg === me.reg) { if (!z.seen) { Object.defineProperty(z, 'seen', { value: 1, enumerable: false }); F.decal({ x: z.x * CELL, z: z.y * CELL, r: 5.6, mode: 2, dur: 1, fx: z.fx, a: 0.95, hold: () => S.zones.includes(z) }); } if (Math.random() < dt * 40) { const a = Math.random() * TAU, q = Math.sqrt(Math.random()) * 5.4; F.burst(2, z.x * CELL + Math.sin(a) * q, 0.2, z.y * CELL + Math.cos(a) * q, { c: FXC[z.fx] || FXC.aco, v: 0.6, up: 1.6, size: 0.24, life: 0.7, grav: 0 }); } }
    let n = 0; const M = new THREE.Matrix4(), Qn = new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), T * 1.6); for (const b of this.hall.marks || []) { if (n >= 24 || b.b.c == null) break; const q = Math.hypot(b.x - this.p.x, b.z - this.p.z); if (q > 15 || !this.hall.lit.has(b.b.c)) continue; const e = smooth(15, 10, q) * (b.b.open ? 0.6 : 1); M.compose(new V3(b.x, b.y + Math.sin(T * 2.6 + b.x) * 0.06, b.z), Qn, new V3(e, e, e)); this.mark.setMatrixAt(n++, M); } this.mark.count = n; this.mark.instanceMatrix.needsUpdate = true; F.relic(S.relic && S.relic.reg === me.reg && this.hall.lit.has(S.relic.c) ? { x: (S.relic.c % GS) * CELL + 0.5, z: ((S.relic.c / GS) | 0) * CELL + 0.55 } : null);
    const am = THEME[me.reg].amb; if (am && Math.random() < dt * 9 * am[1] * this.Q.fx) { const a = this.yaw + (Math.random() - 0.5) * 1.6, q = 1.5 + Math.random() * 7; F.burst(1, this.p.x + Math.sin(a) * q, 0.4 + Math.random() * 2.2, this.p.z + Math.cos(a) * q, { c: am[0], v: 0.35, up: 0.25, size: 0.05, life: 3.2, grav: 0, delay: 0 }); }
    F.update(dt); this.draw(); this.overlay(dt, me);
  }
  drawHands(dt, T, me, bb) {
    const H = this.hands, c = this.cam, h = this.hand, asp = this.w / this.h, wide = clamp(asp, 0.62, 1.7), k = Math.tan((c.fov * Math.PI) / 360); H.visible = me.alive && !this.inMenu && me.id === this.sim.S.me; if (!H.visible) return; H.position.copy(c.position); H.quaternion.copy(c.quaternion);
    const D = 0.62, X = D * k * wide * 0.56, Y = -D * k * 0.72, sway = Math.sin((this.walk || 0) * 0.5) * 0.014 * bb, br = Math.sin(T * 1.6) * 0.004; let rx = 0, ry = 0, rz = 0, px = X + sway, py = Y + br + Math.abs(Math.cos((this.walk || 0) * 0.5)) * 0.012 * bb, pz = -D, lx = -X * 1.04 + sway, ly = Y - 0.03 + br, lz = -D, lrx = 0; const R = this.right, L = this.left, sw = (d) => clamp(h.t / d, 0, 1);
    const e = h.t < 0.6 ? h.k : '', rev = (h.n || 0) % 2; if (e === 'espada' || e === 'machado') { const p = sw(e === 'machado' ? 0.42 : 0.34), w = p < 0.25 ? p / 0.25 : 1, q = p < 0.25 ? 0 : out((p - 0.25) / 0.75), b = Math.sin(clamp(p, 0, 1) * Math.PI); rz = (rev ? 1 : -1) * (0.7 * w - 2.2 * q) * b * 1.25; rx = -1.0 * b * q; px -= b * q * X * (rev ? 0.3 : 1.25); py += b * 0.2; pz -= b * 0.18; } else if (e === 'martelo') { const p = sw(0.44), b = Math.sin(p * Math.PI); rx = p < 0.35 ? 0.9 * (p / 0.35) : 0.9 - 2.5 * out((p - 0.35) / 0.65) * b * 1.2; px -= b * X * 0.7; py += b * 0.22; pz -= b * 0.16; } else if (e === 'adaga' || e === 'lanca') { const p = sw(0.32), b = Math.sin(p * Math.PI) * (e === 'adaga' && p > 0.5 ? 1 : 1); rx = -0.75 * b; pz -= b * 0.34; px -= b * X * 0.72; py += b * 0.13; } else if (e === 'arco') { const b = Math.exp(-h.t * 9); pz += b * 0.12; rx = b * 0.35; } else if (e === 'cajado' || e === 'magia') { const b = Math.sin(sw(0.5) * Math.PI); py += b * 0.12; pz -= b * 0.14; rx = -0.4 * b; ly += b * 0.18; lz -= b * 0.12; lx += b * X * 0.4; } else if (e === 'busca' || e === 'come' || e === 'joga') { const b = Math.sin(sw(0.55) * Math.PI); py -= b * 0.25; ly += b * 0.1; lz -= b * 0.1; lrx = -0.3 * b; } else if (e === 'forja') { const b = Math.abs(Math.sin(h.t * 11)) * (1 - sw(0.6)); py += b * 0.12; rx = -0.6 * b; }
    if (me.guard > this.sim.S.t) { px -= X * 0.62; py += 0.13; rz += 0.95; rx += 0.25; } if (me.act && me.act.k === 'descanso') { py -= 0.2; ly -= 0.05; } if (this.wt === 'arco') { px -= X * 0.42; lx = px - 0.05; ly = py - 0.03; lz = pz - 0.17; }
    const g = 1 - Math.exp(-dt * 22), S = this.hs || (this.hs = [px, py, pz, rx, ry, rz, lx, ly, lz, lrx]); [px, py, pz, rx, ry, rz, lx, ly, lz, lrx].forEach((v, i) => (S[i] = lerp(S[i], v, e ? 1 - Math.exp(-dt * 40) : g))); const sc = clamp(0.72 + k * 0.42, 0.9, 1.15); R.scale.setScalar(sc); L.scale.setScalar(sc); R.position.set(S[0], S[1], S[2]); R.rotation.set(S[3], S[4], S[5]); L.position.set(S[6], S[7], S[8]); L.rotation.set(S[9], 0, 0.12); this.hm.userData.u.uTint.value.setHex(this.sim.on(me, 'fera') ? 0x3a1204 : 0);
    if (this.tor) { const q = new V3(0, 0.33, 0).applyMatrix4(L.matrixWorld.compose(L.position, L.quaternion, L.scale)); q.applyQuaternion(H.quaternion).add(H.position); if (Math.random() < dt * 34) this.fx.burst(1, q.x, q.y, q.z, { c: [0xffd070, 0xff6a20], v: 0.1, up: 0.55, r: 0.012, h: 0, size: 0.085, life: 0.34, grav: 0.6, solid: 0.02 }); }
  }
  project(x, y, z) { const v = new V3(x, y, z).project(this.cam); return [(v.x * 0.5 + 0.5) * this.w, (0.5 - v.y * 0.5) * this.h, v.z < 1 && v.z > -1]; }
  overlay(dt, me) {
    const c = this.ctx, sim = this.sim; c.clearRect(0, 0, this.w, this.h); c.textAlign = 'center'; c.lineJoin = 'round'; const L = [...this.units.values()].filter((r) => r.vis && r.u.alive && r.a > 0.4 && this.near(r.u)).map((r) => [Math.hypot(r.x - this.p.x, r.z - this.p.z), r]).sort((a, b) => b[0] - a[0]);
    for (const [d, r] of L) {
      const u = r.u, mon = u.kind === 'm', mx = sim.stats(u).maxHp, [x, y0, ok] = this.project(r.ch.g.position.x, r.h + 0.12, r.ch.g.position.z); if (!ok || x < -60 || x > this.w + 60) continue; const y = Math.max(y0, 118), k = clamp(1.25 - d * 0.045, 0.62, 1.1), w = (mon ? 84 : 104) * k, h = 8 * k; r.lag = r.lag == null || r.hp > r.lag ? r.hp : lerp(r.lag, r.hp, Math.min(1, dt * 4)); c.globalAlpha = r.a; c.fillStyle = 'rgba(10,14,14,.85)'; c.fillRect(x - w / 2 - 2, y - 2, w + 4, h + 4); c.fillStyle = '#f4e6c8'; c.fillRect(x - w / 2, y, w * clamp(r.lag / mx, 0, 1), h); c.fillStyle = mon ? '#e0a04a' : '#e8503e'; c.fillRect(x - w / 2, y, w * clamp(r.hp / mx, 0, 1), h);
      if (d < 26) { c.font = `700 ${Math.round(17 * k)}px "Alegreya Sans", sans-serif`; c.lineWidth = 4; c.strokeStyle = 'rgba(10,14,14,.85)'; const t = mon ? u.name + (u.elite ? ', alfa' : '') : `${u.name}, nível ${u.level}`; c.strokeText(t, x, y - 7 * k); c.fillStyle = '#f7eddc'; c.fillText(t, x, y - 7 * k); }
    } c.globalAlpha = 1;
    this.nums = this.nums.filter((n) => { n.t += dt; const E = n.k === 'warn' ? 1.5 : 1; if (n.t > E) return false; const [x, y, ok] = this.project(n.x, n.y + (1 - (1 - n.t / E) ** 2) * 0.55, n.z); if (!ok) return true; const s = { crit: 38, warn: 21, miss: 20, me: 32, dot: 20, heal: 26 }[n.k] || 28, pop = 1 + Math.max(0, 0.14 - n.t) * 4; c.globalAlpha = Math.min(1, (E - n.t) * 3.5); c.font = `800 ${Math.round(s * pop)}px "Alegreya Sans", sans-serif`; c.lineWidth = 5; c.strokeStyle = 'rgba(16,12,14,.85)'; const X = clamp(x, 60, this.w - 60); c.strokeText(n.v, X, y); c.fillStyle = { crit: '#ffc23d', me: '#ff7a66', heal: '#8ef0a0', dot: '#ff8a9a', miss: '#d8e8f0', warn: '#ffc23d' }[n.k] || '#fff6e4'; c.fillText(n.v, X, y); return true; }); c.globalAlpha = 1;
  }
}
