/* A tela do jogador: câmera em primeira pessoa, mãos, personagens e efeitos. Lê a partida; nunca a altera.
   Os turnos chegam como lista de eventos; play() os espalha no tempo para dar para acompanhar quem fez o quê. */
import * as THREE from '../vendor/three.module.min.js';
import { HEROES, TW, TM } from '../core/moves.js';
import { ITEMS, AREAS } from '../core/data.js';
import { GS, CELL, DX, DY, GATE, at, beside } from '../core/maps.js';
import { clamp, lerp, angDiff, smooth, TAU } from '../core/util.js';
import { Hall } from './hall.js';
import { THEME } from './themes.js';
import { makeChar, setLod, LOD } from './chars.js';
import { animate, kick } from './anim.js';
import { ESTILO, makeWeapon, makeItem, itemGeo, iconSheet, glowOf, itemMatOf } from './items3d.js';
import { Loot } from './loot3d.js';
import { makeFx, FXC } from './fx.js';
import { makeProj } from './projeteis.js';
import { Golpes } from './golpes.js';
import { U, charMat, outlineMat, plainMat } from './materials.js';
import { Salao } from '../real/salao.js';
import { Pos } from '../real/pos.js';
import { Maos } from '../real/maos.js';
import { fantasma, cabo, armaMat } from '../real/vivos.js';
import { estudio, usaLuz } from '../real/luz.js';
import { T0, SH, VP, FL } from '../real/mat.js';
import { novoEf } from '../real/assets.js';
import { trazer, campeao, FERAS } from '../real/campeoes.js';
import { Kit, cyl, cylf, gem, box, tor, sph, tube, rock } from './kit.js';

/* regiões já refeitas no estilo realista */
export const REAIS = new Set([13]);
export const QUALITY = {
  /* near/far: densidade da malha dos campeões na escolha e na partida */
  baixa: { ico: 112, keep: 3, near: 0.42, far: 0.26, tex: 256, leaf: 0.5, shEvery: 2, pr: 1, shadow: 1024, shR: 17, bump: 0, grass: 0.35, mist: 2, lights: 1, parts: 900, fx: 0.5, bloom: false, aa: false, sombraReal: 512, msReal: 0 },
  media: { near: 0.85, far: 0.5, tex: 512, leaf: 0.7, shEvery: 2, pr: 1.6, shadow: 1024, shR: 19, bump: 1, grass: 0.8, mist: 3, lights: 3, parts: 1800, fx: 0.8, bloom: false, aa: true, sombraReal: 1024, msReal: 0 },
  alta: { near: 1, far: 0.75, tex: 512, leaf: 0.8, shEvery: 2, leafShadow: true, pr: 2, shadow: 2048, shR: 25, bump: 2, grass: 1.05, mist: 5, lights: 4, parts: 3200, fx: 1, bloom: true, aa: true, sombraReal: 1024, msReal: 4, cheio: true },
};
const V3 = THREE.Vector3, YAW = [Math.PI, Math.PI / 2, 0, -Math.PI / 2], EYE = 1.62, BACK = 0.5, ease = (t) => t * t * (3 - 2 * t), out = (t) => 1 - (1 - t) ** 3;
/* pele, manga e punho de cada campeão, para as mãos na tela */
const HANDS = { criatura: [0xa39b74, 0x9a8a6a, 0x8a7048], mumia: [0x9c8a6a, 0xa89468, 0xd8a040], dracula: [0x9a9298, 0x7a1420, 0xb08a40], lobisomem: [0x3a2e26, 0x33281f, 0x6a6460], sereia: [0x6f8680, 0x2a7a70, 0x8a7048], helsing: [0x5a3a24, 0x6e4526, 0x4a2e1c], fantasma: [0xe8e0d4, 0x16141c, 0xe8e0d4], medusa: [0x77775a, 0xc8b890, 0xb07a38], morgana: [0x3c3a38, 0x1c3a34, 0xa07a3a], noiva: [0x9aa0a8, 0xcabf9c, 0x7a1824] };
const posOf = (u) => [u.x * CELL, u.y * CELL];

/* de que distância fotografar cada um para o retrato: quem tem coroa, galhada ou serpentes pede mais espaço */
const FOCO = { criatura: 1.62, mumia: 1.72, dracula: 1.66, lobisomem: 1.85, sereia: 1.72, helsing: 1.72, fantasma: 1.5, medusa: 1.85, morgana: 1.95, noiva: 1.85 };
export class View {
  constructor(canvas, over, qual, A = null) {
    this.A = A; this.C = {};
    this.canvas = canvas; this.over = over; this.ctx = over.getContext('2d'); this.Q = QUALITY[qual] || QUALITY.media; LOD.near = this.Q.near; LOD.far = this.Q.far;
    const r = (this.r = new THREE.WebGLRenderer({ canvas, antialias: this.Q.aa && !this.Q.bloom, powerPreference: 'high-performance', stencil: false }));
    r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.14; r.shadowMap.enabled = this.Q.shadow > 0; r.shadowMap.type = THREE.PCFSoftShadowMap;
    { // quatro leituras com mistura no lugar de dezesseis
      const C = THREE.ShaderChunk, s = C.shadowmap_pars_fragment, a = s.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'), b = s.indexOf('#elif', a + 10);
      if (a > 0 && b > a) C.shadowmap_pars_fragment = `${s.slice(0, a)}#elif defined( SHADOWMAP_TYPE_PCF_SOFT )\n vec2 tx = 1.0/shadowMapSize, uv = shadowCoord.xy*shadowMapSize-0.5, f = fract(uv); uv = (floor(uv)+0.5)*tx; shadow = mix(mix(texture2DCompare(shadowMap,uv,shadowCoord.z),texture2DCompare(shadowMap,uv+vec2(tx.x,0.0),shadowCoord.z),f.x),mix(texture2DCompare(shadowMap,uv+vec2(0.0,tx.y),shadowCoord.z),texture2DCompare(shadowMap,uv+tx,shadowCoord.z),f.x),f.y);\n${s.slice(b)}`;
    }
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(60, 1, 0.06, 130); this.units = new Map(); this.nums = []; this.queue = []; this.onEvent = () => {}; this.shake = 0; this.time = 0; this.scale = 1; this.ft = 16; this.slow = 0; this.calm = matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches; this.inMenu = true; this.box = { w: innerWidth, h: innerHeight };
    this.p = new V3(20, EYE, 20); this.tp = new V3(); this.yaw = 0; this.pitch = 0; this.hand = { t: 9, k: '' }; this.fade = 0; this.hurtA = 0;
  }
  *build() {
    yield 'Erguendo a ilha'; this.real = !!this.A; if (this.real) { this.r.shadowMap.type = THREE.PCFShadowMap; ESTILO.foto = this.est = estudio(this.r); this.pos = new Pos(this.r, T0); } this.hall = this.velha = new Hall(this.scene, this.Q, this.r, this.A); this.nevoa = this.scene.fog; this.fx = makeFx(this.scene, () => 0, this.Q, this.real, this.cam); this.proj = makeProj(this.scene, this.fx, this.cam, this.real); this.golpes = new Golpes(this);
    this.loot = new Loot(this.scene, this.fx); yield 'Forjando as armas'; const it = iconSheet(this.r, this.Q.ico || 144); let s; while (!(s = it.next()).done) yield 'Forjando as armas'; this.icons = s.value;
    yield 'Chamando os amaldiçoados'; this.faces = []; for (let i = 0; i < HEROES.length; i++) { this.faces.push(this.portrait(HEROES[i].key)); if (i % 3 === 2) yield 'Chamando os amaldiçoados'; }
    yield 'Preparando o templo'; if (this.A) { ESTILO.foto = null; this.luzes(); } this.buildMenu(); this.buildHands(); this.post(); this.resize();
    const mark = new Kit(); mark.add(gem(0.09, 0.26, 4), 0xffe8a8, { glow: 1.4, ao: 0 }); this.mark = new THREE.InstancedMesh(mark.build(), plainMat, 24); this.mark.frustumCulled = false; this.mark.count = 0; this.scene.add(this.mark);
    if (this.A) { yield 'Acendendo os lustres da Ópera'; this.salao = new Salao(this.scene, this.Q, this.r, this.A); { const L = this.A.G.lustre; this.fx.lustreReal(this.Q.cheio ? L.cheia : L.leve, L.m.map((k) => this.A.M[k])); } this.maos = new Maos(this.A); this.itemReal = armaMat(novoEf(), false); ESTILO.mat = this.itemReal; this.brilho = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(1.5, 0.85, 0.3, THREE.LinearSRGBColorSpace) }); }
    yield 'Acendendo a chama'; const am = this.proj.amostra(); this.scene.add(am); if (this.real) this.r.setRenderTarget(this.pos.cena); this.r.compile(this.scene, this.cam); this.r.setRenderTarget(null); this.scene.remove(am);
  }
  /* o campeão na melhor versão que já chegou */
  gente(key, cheio, det) { if (this.real && key === 'fantasma') return fantasma(this.A, cheio); const K = this.real && this.C[key]; return K ? campeao(K, cheio) : makeChar(key, false, det); }
  /* traz os campeões realistas depois do menu, um por vez, e troca quem já está em cena */
  async reforcos(ordem, avisa) {
    if (!this.real) return; const lado = { 256: 512, 512: 1024 }[this.Q.tex] && !this.Q.cheio ? { 256: 512, 512: 1024 }[this.Q.tex] : 2048;
    for (const key of ordem) { if (key === 'fantasma' || this.C[key]) continue; try { this.C[key] = await trazer(key, lado, this.Q.cheio ? 8 : 4); } catch (e) { console.warn('sem', key, e.message); continue; } const K = this.C[key]; delete this.C[key]; for (const t of [K.c, K.n]) { await this.calmo(); this.r.initTexture(t); } this.C[key] = K; const i = HEROES.findIndex((h) => h.key === key), v = this.mch[i], c = this.posto(i); await this.monta(c.g, this.cam, this.scene, this.pos && this.pos.cena); await this.calmo(); c.g.position.copy(v.g.position); c.g.rotation.copy(v.g.rotation); c.home = v.home; this.menu.remove(v.g); v.free(); this.menu.add(c.g); this.mch[i] = c; this.faces[i] = await this.retrato(key); avisa(i, this.faces[i]); await new Promise((r) => setTimeout(r, 60)); }
  }
  /* a criatura realista, se já chegou; senão, o modelo antigo */
  fera(mon) { const K = this.real && this.C[mon]; return K ? campeao(K, this.Q.cheio) : makeChar(mon, true); }
  /* traz as criaturas depois dos campeões, uma por vez; as texturas só sobem à placa de vídeo na região onde ela vive (prepare) */
  async feras(ordem) {
    if (!this.real) return; const lado = this.Q.cheio ? 0 : this.Q.tex >= 512 ? 1024 : 512;
    for (const m of ordem) { if (this.C[m]) continue; try { const K = await trazer(m, lado, this.Q.cheio ? 8 : 4); await this.calmo(); this.C[m] = K; this.ready?.delete(m); } catch (e) { console.warn('sem', m, e.message); } await new Promise((r) => setTimeout(r, 120)); }
  }
  /* campeão com a arma de partida na mão, para o menu */
  posto(i) { const h = HEROES[i], c = this.gente(h.key, this.Q.cheio), w = makeWeapon(h.start, c.mat, c.line && c.line.material); if (c.novo) w.children[0].geometry = cabo(h.start); c.bones.haR.add(w); return c; }
  /* cena do retrato; liga() põe a luz de estúdio no lugar da luz da região e desliga() devolve */
  foto(key) {
    const real = this.real, S = real ? 256 : 160, sc = new THREE.Scene(), c = this.gente(key, true, real ? LOD.near : LOD.far), rt = new THREE.WebGLRenderTarget(S, S, { samples: 4, colorSpace: THREE.SRGBColorSpace }), cam = new THREE.PerspectiveCamera(22, 1, 0.1, 20); sc.add(c.g); c.g.rotation.y = -0.3; animate(c, 1, { v: 0, time: 1 });
    let volta = null; const liga = () => { if (!this.est) return; volta = SH.value.map((v) => v.clone()); usaLuz(sc, this.est, 0.8); SH.value.forEach((v) => v.multiplyScalar(0.95)); VP.value.forEach((v) => v.set(0, -1e4, 0)); }, desliga = () => { if (volta) SH.value.forEach((v, i) => v.copy(volta[i])); volta = null; }; liga(); desliga(); if (this.est) { if (c.somb) c.somb.visible = false; const a = new THREE.DirectionalLight(0xffcf9c, 4.4), b = new THREE.DirectionalLight(0x86a8ff, 3.4); a.position.set(-3, 2.2, 2.2); b.position.set(3, 1.6, -2.4); sc.add(a, b); } else { sc.add(new THREE.HemisphereLight(0xd8e0ff, 0x7a5a5a, 2.2)); const d = new THREE.DirectionalLight(0xffe4c8, 3); d.position.set(-2, 3, 4); sc.add(d); } const y = 1.66 * c.scale + (key === 'morgana' ? 0.1 : key === 'medusa' ? 0.12 : 0.02); let lg = 2.6, yy = y; if (c.novo) { c.g.updateMatrixWorld(true); lg = FOCO[key] || 1.6; yy = new V3().setFromMatrixPosition(c.bones.head.matrixWorld).y + 0.075 + (lg - 1.5) * 0.09; } cam.position.set(0, yy + 0.12, lg); cam.lookAt(0, yy - 0.02, 0);
    const r = this.r, tira = () => { liga(); r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.render(sc, cam); r.setRenderTarget(null); desliga(); }, b = new Uint8Array(S * S * 4), fecha = () => { rt.dispose(); c.free(); const cv = document.createElement('canvas'); cv.width = cv.height = S; const x = cv.getContext('2d'), im = x.createImageData(S, S); for (let j = 0; j < S; j++) im.data.set(b.subarray((S - 1 - j) * S * 4, (S - j) * S * 4), j * S * 4); x.putImageData(im, 0, 0); return cv; }; return { sc, cam, rt, c, S, b, tira, fecha };
  }
  portrait(key) { const f = this.foto(key); f.tira(); this.r.readRenderTargetPixels(f.rt, 0, 0, f.S, f.S, f.b); return f.fecha(); }
  /* o mesmo retrato sem parar o jogo: programas compilados e pixels lidos em segundo plano */
  async retrato(key) { const f = this.foto(key); await this.monta(f.sc, f.cam, f.sc, f.rt); await this.calmo(); f.tira(); await this.r.readRenderTargetPixelsAsync(f.rt, 0, 0, f.S, f.S, f.b); return f.fecha(); }
  /* compila o que falta para desenhar isto, no alvo certo, sem travar o quadro */
  async monta(o, cam, cena, alvo) { const r = this.r, a = r.getRenderTarget(); r.setRenderTarget(alvo || null); const p = r.compileAsync(o, cam, cena); r.setRenderTarget(a); try { await p; } catch { /* compila no primeiro desenho */ } }
  /* espera um momento parado da partida (no máximo 5 s) para um trabalho pesado */
  calmo() { return new Promise((ok) => { const t = performance.now(), v = () => (this.inMenu || (this.idle > 0.7 && !this.queue.length) || performance.now() - t > 5000 ? requestAnimationFrame(() => ok()) : setTimeout(v, 60)); v(); }); }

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
    const r = this.r; if (this.real) { r.shadowMap.autoUpdate = false; const m = this.queue.length > 0 || (this.bob || 0) > 0.02 || this.idle < 0.3, f = this.hall.antes(this.cam, this.inMenu || m); for (const q of this.units.values()) if (q.ch.somb) q.ch.somb.visible = f; if (this.inMenu) for (const q of this.mch) if (q.somb) q.somb.visible = f; FL.v.value.copy(FL.p).applyMatrix4(this.cam.matrixWorldInverse); this.pos.render(this.scene, this.cam, 0.016); if (f) this.hall.sombra(false); return; } r.shadowMap.autoUpdate = false; this.fr = (this.fr || 0) + 1; if (this.fr % this.Q.shEvery === 0 || this.fr < 4) r.shadowMap.needsUpdate = true; if (!this.rt) return r.render(this.scene, this.cam);
    const pass = (m, to) => { this.qm.material = m; r.setRenderTarget(to); r.render(this.qs, this.qc); }, w = this.b1.width, h = this.b1.height;
    r.setRenderTarget(this.rt); r.render(this.scene, this.cam); const sh = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    this.mBright.uniforms.t.value = this.rt.texture; this.mBright.uniforms.px.value.set(1.5 / this.rt.width, 1.5 / this.rt.height); pass(this.mBright, this.b1);
    for (let i = 0; i < 3; i++) { const k = 1 + i * 1.4; this.mBlur.uniforms.t.value = this.b1.texture; this.mBlur.uniforms.d.value.set(k / w, 0); pass(this.mBlur, this.b2); this.mBlur.uniforms.t.value = this.b2.texture; this.mBlur.uniforms.d.value.set(0, k / h); pass(this.mBlur, this.b1); }
    this.mOut.uniforms.t.value = this.rt.texture; this.mOut.uniforms.b.value = this.b1.texture; pass(this.mOut, null); r.shadowMap.autoUpdate = sh;
  }
  resize() {
    const port = innerHeight > innerWidth * 1.05, land = !port && innerHeight < 480; this.portraitMode = port; const w = innerWidth, h = !this.inMenu && port ? Math.round(innerHeight * (innerHeight <= 700 ? 0.54 : 0.6)) : innerHeight; this.w = w; this.h = h;
    const pr = Math.min(devicePixelRatio || 1, this.Q.pr) * this.scale; this.r.setPixelRatio(pr); this.r.setSize(w, h, false); this.canvas.style.height = this.over.style.height = `${h}px`; const W = Math.floor(w * pr), H = Math.floor(h * pr); this.pr = pr; if (this.real) this.pos.tamanho(W, H, this.Q.msReal); if (this.rt && !this.real) { this.rt.setSize(W, H); this.b1.setSize(W >> 2, H >> 2); this.b2.setSize(W >> 2, H >> 2); }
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
    this.mch = HEROES.map((h, i) => { const c = this.posto(i), s = i % 2 ? 1 : -1, n = Math.floor(i / 2), a = s * (0.3 + n * 0.16); c.g.position.set(cx + s * (1.75 + n * 1.12), 0, cz + 0.5 - n * 1.05); c.g.rotation.y = -a * 0.5; g.add(c.g); c.home = c.g.position.clone(); return c; });
    this.scene.add(g); this.mpos = new V3(cx, 3, cz + 14); this.mlook = new V3(cx, 2, cz - 3); this.moff = [0, 0];
  }
  setMenu(on) { this.menu.visible = on; this.inMenu = on; this.hands.visible = !on; this.resize(); this.ctx.clearRect(0, 0, this.w, this.h); if (on) { this.clearMatch(); if (this.A) { const u = this.A.ef; u.uGhost.value = 1; u.uStone.value = u.uFlash.value = 0; u.uTint.value.setRGB(0, 0, 0); } this.palco(-1); this.hall.night = 0.35; this.hall.enter(9); this.hall.look([at(5, 4), at(3, 5), at(7, 5)], (m) => m.elements[14] < 21); for (const k in this.hall.kinds) this.hall.kinds[k].count = 0; this.scene.fog.near = 14; this.scene.fog.far = 60; this.mt = 0; } else { this.cam.clearViewOffset(); this.moff = [0, 0]; } }
  menuFrame(dt, sel, mode) {
    if (!this.pira) { this.pira = new THREE.Mesh(new THREE.PlaneGeometry(1.75, 2.9), this.flm.material); this.pira.renderOrder = 13; this.pira.frustumCulled = false; this.menu.add(this.pira); } this.pira.position.set(this.brazier.x, 3.05, this.brazier.z); this.pira.quaternion.copy(this.cam.quaternion); this.flm.material.uniforms.w.value = 0; const nt = mode === 'fim' ? 0.85 : 0.3; if (Math.abs(this.hall.night - nt) > 0.01) this.hall.night = lerp(this.hall.night, nt, Math.min(1, dt * 1.5));
    this.time += dt; const t = this.time, f = this.brazier, c = this.mc; this.hall.update(new V3(c.x, 2.4, c.z + 1.5), t, dt, 0); if (this.real) this.hall.chama.set(f.x, 3.0, f.z + 1.1); this.hall.torch.position.set(f.x, 3.2, f.z + 0.9); this.hall.torch.intensity = (this.real ? 46 : 26) + Math.sin(t * 11) * 3; this.hall.torch.distance = 22;
    if (Math.random() < dt * 16) this.fx.burst(1, f.x, f.y + 2.6, f.z, { c: 0xffb050, v: 0.8, up: 2.6, r: 0.4, size: 0.09, life: 2.4, grav: 0.4 });
    this.mch.forEach((h, i) => { const on = mode !== 'title' && i === sel; h.near = on ? (h.near || 0) + 1 : 0; if (h.novo) ; else if (h.near === 3) setLod(h, LOD.near); else if (!on) setLod(h, LOD.far); const q = h.home.clone().project(this.cam); h.g.visible = mode === 'fim' ? on : on || (Math.abs(q.x) < 1.5 && q.z < 1); if (mode === 'fim' && on) { h.g.position.set(c.x, 0, c.z + 1.9); h.g.rotation.y = lerp(h.g.rotation.y, 0.12, Math.min(1, dt * 4)); } else if (h.g.position.z !== h.home.z) h.g.position.copy(h.home); animate(h, dt, { v: 0, time: t, win: mode === 'fim' && on, wt: ITEMS[HEROES[i].start].wt, cast: on && this.pose > 0 ? { p: 1 - this.pose + 0.2, aim: HEROES[i].q.aim } : null }); if (on) h.g.rotation.y = lerp(h.g.rotation.y, this.turn ?? 0.25, Math.min(1, dt * 8)); }); if (this.pose > 0) this.pose -= dt * 0.8;
    if (mode === 'fim') { if (Math.random() < dt * 26) this.fx.burst(2, c.x + (Math.random() - 0.5) * 6, 0.2, c.z + 1 + (Math.random() - 0.5) * 4, { c: [0xffd070, 0xff8a30], v: 0.4, up: 2.4, size: 0.07, life: 2.6, grav: 0.35 }); this.hall.torch.intensity *= 1.35; }
    let p, l, off = [0, 0]; const port = this.portraitMode, asp = this.w / this.h;
    if (mode === 'fim') { const s = this.calm ? 0.3 : Math.sin(t * 0.22) * 0.5, d = port ? 7.6 : 6.2; p = new V3(c.x + s * 2.4, 1.35, c.z + 1.9 + d); l = new V3(c.x, 1.5, c.z + 1); off = port ? [0, 0.2] : [0.2, 0]; } else if (mode === 'select') { const h = this.mch[sel].home, d = port ? 8.4 : 5.9, dx = h.x - c.x; p = new V3(h.x + dx * 0.12 + 0.2, 1.7, h.z + d); l = new V3(h.x, 1.02, h.z); off = port ? [0, 0.262] : [this.h < 480 ? 0.26 : 0.19, 0]; } else { const s = this.calm ? 0 : Math.sin(t * 0.13), d = port ? 14.5 : clamp(17 / asp + 1.5, 9.5, 15); p = new V3(c.x + s * 1.6, 2.7, c.z + d); l = new V3(c.x, port ? 2.9 : 2.6, c.z - 3); off = port ? [0, 0.02] : [0, 0]; }
    const k = this.mt === 0 ? 1 : 1 - Math.exp(-dt * 4.5); this.mt = 1; this.mpos.lerp(p, k); this.mlook.lerp(l, k); this.moff[0] = lerp(this.moff[0], off[0], k); this.moff[1] = lerp(this.moff[1], off[1], k);
    this.cam.position.copy(this.mpos); this.cam.lookAt(this.mlook); this.cam.setViewOffset(this.w, this.h, this.moff[0] * this.w, this.moff[1] * this.h, this.w, this.h); this.hall.sky.position.copy(this.cam.position); this.fx.update(dt); this.mark.count = 0; if (this.real) { const h = mode === 'title' ? null : this.mch[sel].g.position; this.hall.extra = h ? [{ x: h.x - 1.3, y: 2.35, z: h.z + 1.7 }, { x: h.x + 1.8, y: 1.6, z: h.z + 2.2 }] : [{ x: c.x - 3, y: 2.6, z: c.z + 3 }, { x: c.x + 3, y: 2.6, z: c.z + 3 }]; } this.draw(); this.hall.extra = null;
  }

  /* ---------- mãos ---------- */
  buildHands() { this.hands = new THREE.Group(); this.hands.visible = false; this.scene.add(this.hands); this.hm = charMat(); this.hm.color.setHex(0x7e7873); itemMatOf(this.hm).color = new THREE.Color(0xa49e97); this.hl = outlineMat(0.006); this.right = new THREE.Group(); this.left = new THREE.Group(); this.hands.add(this.right, this.left);
    this.flm = new THREE.Mesh(new THREE.PlaneGeometry(0.13, 0.24), new THREE.ShaderMaterial({ uniforms: { uTime: U.uTime, w: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }', fragmentShader: 'varying vec2 vU; uniform float uTime,w; float h(vec2 p){ return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); } void main(){ vec2 p = vec2(vU.x*2.0-1.0,vU.y); float t = uTime; p.x += (n(vec2(p.y*2.6-t*2.4,t*0.6))-0.5)*1.1*p.y*p.y + w*p.y*p.y; float body = 1.0-abs(p.x)/(0.62*pow(1.0-p.y,0.75)*smoothstep(-0.05,0.22,p.y)+0.02); float tn = n(vec2(p.x*4.0,p.y*3.4-t*3.6))*0.65+n(vec2(p.x*9.0,p.y*7.0-t*5.5))*0.35; float a = smoothstep(0.0,0.5,body-(tn-0.25)*p.y*1.5); a *= smoothstep(1.0,0.75,p.y); vec3 c = mix(vec3(1.0,0.2,0.03),vec3(1.0,0.56,0.12),smoothstep(0.05,0.5,a*(1.15-p.y))); c = mix(c,vec3(1.0,0.93,0.66),smoothstep(0.45,0.95,a*(1.12-p.y*1.05))); gl_FragColor = vec4(c*a*1.15,a);\n#include <colorspace_fragment>\n}' })); this.flm.position.set(0, 0.395, 0); this.flm.renderOrder = 14; this.flm.frustumCulled = false; }
  /* braço que sai do canto da tela e fecha a mão em torno do cabo */
  arm(key, side) {
    const [sk, sl, tr] = HANDS[key], k = new Kit(); k.bones = null; const s = side;
    k.add(tube([[0.16 * s, -0.34, 0.62], [0.07 * s, -0.16, 0.3], [0.0, -0.035, 0.08]], [0.095, 0.078, 0.052], 12, 5), sl, { ao: 0 }); k.add(tor(0.057, 0.017, 18, 7), tr, { p: [0.004 * s, -0.045, 0.1], r: [0.45, 0.2 * s, 0], ao: 0 }); k.add(sph(0.05, 14, 10), sk, { p: [0, -0.008, 0.02], s: [0.95, 0.85, 1.15], ao: 0 });
    for (let i = 0; i < 4; i++) k.add(tube([[0.034 * s, 0.018 - 0.0 * i, -0.03 + i * 0.024], [-0.012 * s, 0.05, -0.034 + i * 0.024], [-0.046 * s, 0.018, -0.032 + i * 0.022], [-0.026 * s, -0.018, -0.03 + i * 0.022]], [0.0145, 0.0145, 0.013, 0.01], 7, 4), sk, { ao: 0 }); k.add(tube([[0.03 * s, -0.012, -0.01], [0.012 * s, -0.012, -0.05], [-0.024 * s, 0.004, -0.056]], [0.017, 0.015, 0.011], 7, 4), sk, { ao: 0 });
    if (key === 'lobisomem' || key === 'criatura') for (let i = 0; i < 4; i++) k.add(gem(0.009, 0.05, 5), key === 'criatura' ? 0x4a4a40 : 0x1a1614, { p: [-0.03 * s, -0.028, -0.03 + i * 0.022], r: [0, 0, 1.9 * s], ao: 0 });
    const g = k.build(true); return new THREE.Mesh(g, this.hm);
  }
  equip(u) {
    const id = u.equip.arma, key = HEROES[u.hero].key, tag = id + key; if (this.wtag === tag) return; if (this.wtag && this.hs) this.hs[1] -= 0.42; this.wtag = tag; this.right.clear(); this.left.clear(); const wt = id ? ITEMS[id].wt : null; this.wt = wt; if (this.real) { this.maos.veste(id, wt, key, HANDS[key]); this.right.add(this.maos.dir); if (this.maos.luz) this.left.add(this.maos.esq); this.wm = this.maos.arma; if (this.wm) this.wm.children[0].geometry.computeBoundingBox(); this.tor = false; return; } this.right.add(this.arm(key, 1)); if (id) { const w = makeWeapon(id, this.hm, null); this.wm = w; w.scale.setScalar(wt === 'arco' ? 0.74 : wt === 'adaga' ? 0.9 : 0.84);
      /* as armas são modeladas ao longo de +z, saindo da mão; aqui apontam para cima e para a frente */
      w.rotation.set(...({ arco: [0, Math.PI, 0], lanca: [0.4, Math.PI, 1.2], cajado: [1.05, Math.PI, 0.1], machado: [1.0, Math.PI, 0.85], martelo: [1.0, Math.PI, 0.12], espada: [0.98, Math.PI, 1.12], adaga: [0.86, Math.PI, 1.15] }[wt])); w.position.set(0, 0.0, 0); this.right.add(w); }
    this.left.add(this.arm(key, -1)); if (wt !== 'arco') { const k = new Kit(); k.add(cyl(0.02, 0.016, 0.42, 9), 0x533a28, { p: [0, 0.06, 0], ao: 0 }); k.add(cyl(0.042, 0.026, 0.09, 10), 0x3a3230, { p: [0, 0.27, 0], ao: 0 }); k.add(sph(0.026, 10, 7), 0xff9a40, { p: [0, 0.3, 0], s: [1, 0.6, 1], glow: 1.6, ao: 0 }); const t = new THREE.Mesh(k.build(), plainMat); this.left.add(t, this.flm); this.tor = true; } else this.tor = false;
  }

  /* ---------- partida ---------- */
  clearMatch() { for (const r of this.units.values()) { this.scene.remove(r.ch.g); r.ch.free(); } this.units.clear(); this.queue = []; this.proj.limpa(); this.golpes.ult.clear(); this.tremor = null; this.nums = []; this.fx.clear(); this.loot.clear(); this.hall.S = null; this.sim = null; }
  setMatch(sim) { this.clearMatch(); this.sim = sim; this.watch = sim.S.me; const u = sim.me(); this.wtag = null; this.hall.night = clamp((sim.S.t - 30) / 330, 0, 1); this.region(u.reg); this.snapCam(u); this.fade = 1; this.pt = null; }
  /* troca o salão: o antigo ou o realista, cada um com a sua luz e a sua névoa */
  palco(r) {
    const novo = !!this.salao && REAIS.has(r); if (novo === !!this.sal) return; this.sal = novo; const v = this.velha, on = !novo; for (const o of [v.hemi, v.sun, v.torch, ...v.points, v.sky, v.fm1, v.fm2]) o.visible = on; for (const k in v.kinds) v.kinds[k].count = 0; if (v.cur) v.cur.g.visible = on;
    if (novo) this.hall = this.salao; else { this.salao.leave(); this.hall = this.velha; this.scene.fog = this.nevoa; } this.hall.S = this.sim ? this.sim.S : null; this.loot.clear(); this.mark.material = this.brilho; this.luzes();
  }
  /* exposição e vinheta de cada lugar */
  luzes() { if (!this.real) return; const f = this.pos.fim.uniforms; f.uE.value = this.sal ? 1 : 1.55; f.uV.value = this.sal ? 0.75 : 0.6;
  }
  region(r) { for (const q of this.units.values()) { this.scene.remove(q.ch.g); q.ch.free(); } this.units.clear(); this.fx.clear(); this.nums = []; this.palco(r); this.hall.enter(r); this.hall.syncBoxes(this.sim.S); this.hall.mist = this.sim.S.areas[r] === 2 ? 0.6 : 0; if (!this.real) this.hall.torch.distance = 13; this.luzes(); }
  /* quem o jogador encara: o mais próximo à frente */
  focusFoe(me) { if (!me.alive) return null; let b = null, bd = 9; for (const r of this.units.values()) { const u = r.u; if (!u.alive || !r.vis || u.reg !== me.reg || !this.sim.front(me, u)) continue; const d = this.sim.gap(me, u) + (u.kind === 'c' ? 0 : 0.2); if (d < bd && d <= 6) { bd = d; b = u; } } return b; }
  who() { return this.sim.U(this.watch); }
  snapCam(u) { const [x, z] = posOf(u); this.p.set(x, EYE, z); this.yaw = YAW[u.dir]; this.look(); }
  look() { const u = this.who(), c = at(u.x, u.y), a = at(clamp(Math.round(this.p.x / CELL), 0, GS - 1), clamp(Math.round(this.p.z / CELL), 0, GS - 1)); this.hall.look(a === c ? [c] : [c, a]); }
  rec(u) { let r = this.units.get(u.id); if (r && !r.ch.novo && this.C[r.ch.id] && !this.queue.length && r.swingT > 1 && u.alive) { this.scene.remove(r.ch.g); r.ch.free(); this.units.delete(u.id); r = null; } if (r) return r; const mon = u.kind === 'm', ch = mon ? this.fera(u.mon) : this.gente(HEROES[u.hero].key, this.Q.cheio); if (u.elite) { ch.inner.scale.multiplyScalar(1.15); ch.u.uTint.value.setHex(0x3a0c10); } if (u.mon === 'wyrm') ch.inner.scale.multiplyScalar(0.82); this.scene.add(ch.g); const [x, z] = posOf(u); r = { ch, u, x, z, dir: YAW[u.dir], a: 0, sp: 0, flash: 0, swingT: 9, castT: 9, hitT: 9, h: (mon ? TM[u.mon].h * (u.elite ? 1.15 : 1) : 1.95 * ch.scale) + 0.3, hp: u.hp }; this.units.set(u.id, r); return r; }

  /* espalha os eventos de um turno no tempo; devolve quanto dura */
  play(list) {
    let t = 0, last = 0, end = 0, vo = 0.2; const S = this.sim.S, me = this.who(), here = (id) => { const u = S.units[id]; return u && u.reg === me.reg; };
    for (const e of list) {
      const own = e.u && here(e.u), lead = own && ['swing', 'cast', 'slam', 'throw', 'aura'].includes(e.t); let d = 0;
      if (lead) { const seen = e.u === this.watch || this.near(S.units[e.u]) || e.tg === this.watch; if (seen) { if (last) t = Math.max(t, last + 0.3); last = t + 0.0001; vo = Golpes.voo(e, S); end = Math.max(end, t + Math.max(0.36, vo + 0.1)); } d = t; } else if (['hit', 'miss', 'stun', 'heal', 'slide', 'death', 'face'].includes(e.t) && last) d = t + vo; else d = t * 0.6;
      this.queue.push({ e, at: this.time + d, u: e.u ? S.units[e.u] : null });
    }
    return end;
  }
  /* aproveita os momentos parados para montar o que vem a seguir */
  /* a região atrás da porta mais perto do jogador é montada primeiro */
  prepare(me) { if ((this.time - (this.prep || 0)) < (this.hall.job || this.hall.fj ? 0.09 : 0.25)) return; this.prep = this.time; this.ready = this.ready || new Set(); const perto = (d) => Math.abs(GATE[d][0] - me.x) + Math.abs(GATE[d][1] - me.y), nb = [0, 1, 2, 3].sort((a, b) => perto(a) - perto(b)).map((d) => beside(me.reg, d)).filter((q) => q >= 0 && this.sim.S.areas[q] !== 2); for (const r of [me.reg, ...nb]) for (const m of AREAS[r].mons) if (!this.ready.has(m)) { const K = this.C[m]; /* a criatura realista ainda a caminho não precisa do modelo antigo montado à toa */ if (!K && this.real && FERAS.includes(m)) continue; this.ready.add(m); if (K) { this.r.initTexture(K.c); this.r.initTexture(K.n); } else makeChar(m, true).free(); return; } if (this.Q.keep !== 3) this.hall.warm(nb); }
  near(u) { const m = this.who(); return u && u.reg === m.reg && Math.max(Math.abs(u.x - m.x), Math.abs(u.y - m.y)) <= 7 && this.hall.vis.has(at(u.x, u.y)); }
  fire(e, u) {
    const S = this.sim.S, F = this.fx, me = this.who(), r = u && this.units.get(u.id), mine = u && u.id === this.watch, vis = u ? u.reg === me.reg && (mine || !!r) : true; this.onEvent(e, u, vis); if (e.t === 'loot' || e.t === 'box' || e.t === 'toll') this.hall.syncBoxes(S); if (e.t === 'craft' || e.t === 'equip' || e.t === 'loot') if (mine) this.equip(u); if (!vis || !u) return; if (mine) this.passa(e, u);
    const X = r && !mine ? r.x : this.p.x, Z = r && !mine ? r.z : this.p.z, fw = [Math.sin(this.yaw), Math.cos(this.yaw)], H = mine ? 1.2 : r.h, tg = e.tg ? S.units[e.tg] : null, tr = tg && this.units.get(tg.id), tx = tg ? (tr && tg.id !== this.watch ? tr.x : tg.id === this.watch ? this.p.x : tg.x * CELL) : X, tz = tg ? (tr && tg.id !== this.watch ? tr.z : tg.id === this.watch ? this.p.z : tg.y * CELL) : Z;
    const from = () => (mine ? new V3(X + fw[0] * 0.7 - fw[1] * 0.25, 1.3, Z + fw[1] * 0.7 + fw[0] * 0.25) : new V3(X, H * 0.62, Z)), aimP = () => new V3(tg && tg.id === this.watch ? tx - 0 : tx, tg && tg.id === this.watch ? 1.35 : 1.15, tz);
    switch (e.t) {
      case 'swing': { const wt = e.wt || 'garra', far = wt === 'arco' || wt === 'cajado'; if (mine) { this.hand = { t: 0, k: wt, n: (this.hand.n || 0) + 1 }; } else { r.swingT = 0; r.combo = ((r.combo || 0) + 1) % 3; r.lunge = far ? 0 : 1; }
        this.golpes.arma(e, u, r, mine, tg); break; }
      case 'slam': this.golpes.pancada(e, u, r); break;
      case 'cast': this.castFx(e, u, r, mine, X, Z, tx, tz, tg, from, aimP); break;
      case 'aura': this.golpes.descarga(u, mine); break;
      case 'hit': { const pw = clamp((e.d / this.sim.stats(u).maxHp) * 5, 0.15, 1), b = e.by && this.units.get(e.by); if (mine) { this.hurtA = Math.min(1, 0.35 + pw * 0.6); this.shake = Math.min(1, this.shake + 0.15 + pw * 0.5); this.hurtDir = b ? angDiff(this.yaw, Math.atan2(b.x - this.p.x, b.z - this.p.z)) : null; this.golpes.atinge(e, u, r, true); this.num(X + fw[0] * 2.2, 0.75, Z + fw[1] * 2.2, `−${e.d}`, 'me'); }
        else { r.flash = 1; r.hp = Math.max(0, r.hp - e.d); const ang = b ? Math.atan2(r.x - b.x, r.z - b.z) : e.by === this.watch ? this.yaw : r.dir + Math.PI; kick(r.ch, ang, e.src === 'sangue' ? 0.12 : pw); r.stop = 0.05 + pw * 0.05; this.golpes.atinge(e, u, r, false); this.num(r.x, r.h * 0.6, r.z, e.d, e.crit ? 'crit' : e.src === 'sangue' ? 'dot' : 'hit'); if (e.by === this.watch && e.crit) this.shake = Math.min(1, this.shake + 0.2); } break; }
      case 'miss': if (mine) this.num(X + fw[0] * 2.2, 0.95, Z + fw[1] * 2.2, 'errou', 'miss'); else { this.num(r.x, r.h * 0.9, r.z, 'errou', 'miss'); r.ch.push = [(Math.random() < 0.5 ? -1 : 1) * 0.45, 0]; } break;
      case 'heal': if (e.v > 4) { if (mine) { this.healA = 1; this.golpes.cura(u, true, 0x7ae08a); this.num(X + fw[0] * 2.2, 0.85, Z + fw[1] * 2.2, `+${e.v}`, 'heal'); } else { r.hp = u.hp; this.num(r.x, r.h * 0.9, r.z, `+${e.v}`, 'heal'); this.golpes.cura(u, false, 0x7ae08a); } } break;
      case 'stun': if (e.fx === 'pedra' && r) r.stone = S.t + e.n; if (mine) this.num(X + fw[0] * 2.2, 1.3, Z + fw[1] * 2.2, 'atordoado', 'warn'); break;
      case 'level': if (mine) F.burst(26, X + fw[0] * 1.6, 0.6, Z + fw[1] * 1.6, { c: [0xfff0b0, 0xffb040], v: 1.4, up: 3.5, r: 1, size: 0.13, life: 1.1 }); break;
      case 'craft': if (mine) { this.hand = { t: 0, k: 'forja' }; F.burst(30, X + fw[0] * 1.1, 1.1, Z + fw[1] * 1.1, { c: [0xffe080, 0xff7a2a], v: 1.8, up: 2.8, size: 0.08, life: 0.8 }); } break;
      case 'act': if (mine) this.hand = { t: 0, k: e.k }; else r.actK = e.k; break;
      case 'guard': if (mine) this.hand = { t: 0, k: 'guarda' }; else { this.num(r.x, r.h * 0.9, r.z, 'defende', 'miss'); } break;
      case 'eat': if (mine) this.hand = { t: 0, k: 'come' }; break; case 'aggro': this.num(r.x, r.h, r.z, '!', 'warn'); break;
      case 'wind': r.windT = 0; F.decal({ x: (u.x + DX[u.dir]) * CELL, z: (u.y + DY[u.dir]) * CELL, r: 1.95, mode: 0, dur: 9, fx: 'perigo', hold: () => u.alive && !!u.wind }); if (this.sim.gap(u, me) <= 3) this.num(r.x, r.h * 0.42, r.z, 'prepara um golpe!', 'warn'); break;
      case 'snap': this.golpes.faiscas(X + (mine ? fw[0] : 0), 0.3, Z + (mine ? fw[1] : 0), 18); this.golpes.poeira(X, 0.1, Z, 4, 1); break;
      case 'throw': this.hand = mine ? { t: 0, k: 'joga' } : this.hand; this.golpes.arremessa(e, u, mine, tg); break;
      case 'buff': break;
      case 'death': if (mine) { this.deadT = 0; break; } r.deadT = 0; if (e.by === this.watch && (u.kind === 'c' || u.mon === 'wyrm' || u.elite)) { this.slowT = 0.75; this.shake = 0.7; F.pillar(r.x, r.z, 0xffb060, 1.1, 1, 7); F.decal({ x: r.x, z: r.z, r: 3.4, mode: 1, dur: 0.7, fx: 'luz' }); } this.golpes.sangra(u, r.x, r.h * 0.4, r.z, r.dir + Math.PI, 1.6); this.golpes.poeira(r.x, 0.15, r.z, 9, 1.5, { t: 0.35 }); if (u.mon === 'espectro' || (u.kind === 'c' && HEROES[u.hero].key === 'noiva')) F.burst(16, r.x, 1, r.z, { s: ['fumaca', 'fumaca2'], c: [0x8ae0f0, 0x3a90b0], i: 0.6, solid: 0.1, v: 0.7, up: 1.8, r: 0.5, h: 1.4, size: 0.8, life: 1.4, grav: 0.4, cresce: 1.8, vento: 0.2 }); break;
    }
  }
  /* o que você acha, forja ou come passa diante dos olhos */
  passa(e, u) {
    const L = this.loot; if (e.t === 'loot') { const c = at(u.x, u.y), b = this.sim.S.boxes.find((q) => q.reg === u.reg && q.c === c && q.k !== 'espolio' && q.k !== 'reliquia'), fw = b ? [DX[b.d] * 0.95, DY[b.d] * 0.95] : [Math.sin(this.yaw) * 1.1, Math.cos(this.yaw) * 1.1], de = new V3(u.x * CELL + fw[0], b ? 0.75 : 0.15, u.y * CELL + fw[1]), l = e.items.slice(0, 4); l.forEach((id, i) => L.show(id, de, { atraso: i * 0.13, lado: (i - (l.length - 1) / 2) * 0.3, para: e.want.includes(id) ? 0.55 : 0.34 })); }
    else if (e.t === 'craft') L.show(e.id, null, { para: 0.75, s: 0.4 }); else if (e.t === 'eat') L.show(e.id, null, { ate: 'boca', para: 0.16, s: 0.2 });
  }
  castFx(e, u, r, mine, X, Z, tx, tz, tg, from, aimP) {
    const ab = e.slot !== 'm' && this.sim.abilityOf(u, e.slot); if (ab) mine ? this.num(X + Math.sin(this.yaw) * 2.2, 1.55, Z + Math.cos(this.yaw) * 2.2, ab.n, 'nome') : this.num(r.x, r.h * 0.98, r.z, ab.n, 'nome'); const a = mine ? this.yaw : Math.atan2(tx - X, tz - Z) || r.dir; if (mine) this.hand = { t: 0, k: 'magia' }; else { r.castT = 0; r.dirLock = a; }
    this.golpes.magia(e, u, r, mine, tg);
  }
  num(x, y, z, v, k) { const q = this.nums.filter((n) => n.t < 0.45 && Math.hypot(n.x - x, n.z - z) < 1.6).length; this.nums.push({ x: x + (Math.random() - 0.5) * 0.3, y: y - q * 0.3, z, v: String(v), k, t: 0 }); if (this.nums.length > 24) this.nums.shift(); }

  frame(dt0) {
    this.slowT = Math.max(0, (this.slowT || 0) - dt0); const dt = this.slowT > 0 && !this.calm ? dt0 * 0.3 : dt0;
    const sim = this.sim, S = sim.S, F = this.fx, me = this.who(); this.time += dt; const T = this.time; this.adapt(dt / (this.pressa || 1));
    if (this.queue.length) { const now = this.queue.filter((q) => q.at <= T); if (now.length) { this.queue = this.queue.filter((q) => q.at > T); for (const q of now) this.fire(q.e, q.u); } }
    /* câmera: desliza entre casas, balança com o passo */
    if (this.hall.reg !== me.reg) { this.region(me.reg); this.snapCam(me); this.fade = 1; } this.equip(me); const [mx, mz] = posOf(me), dx = mx - this.p.x, dz = mz - this.p.z, d = Math.hypot(dx, dz), sp = this.calm ? 1e3 : Math.max(13, d * 9); if (d > 9) { this.p.x = mx; this.p.z = mz; } else if (d > 0.001) { const k = Math.min(1, (sp * dt) / d); this.p.x += dx * k; this.p.z += dz * k; this.walk = (this.walk || 0) + dt * 9.5; this.bob = Math.min(1, (this.bob || 0) + dt * 8); } else this.bob = Math.max(0, (this.bob || 0) - dt * 6); const ad = angDiff(this.yaw, YAW[me.dir]); this.yaw += Math.abs(ad) < 0.004 || this.calm ? ad : ad * (1 - Math.exp(-dt * 20)); this.look();
    this.shake *= Math.exp(-dt * 6); this.hurtA = Math.max(0, this.hurtA - dt * 1.7); this.healA = Math.max(0, (this.healA || 0) - dt * 1.6); this.fade = Math.max(0, this.fade - dt * 1.8); if (this.hall.revelando) this.fade = Math.max(this.fade, 0.8); if (me.alive) this.deadT = null; else this.deadT = (this.deadT ?? 0) + dt; const h = this.hand; h.t += dt; const jab = ['magia', 'forja', 'busca', 'guarda', 'come', 'descanso'].includes(h.k) ? 0 : Math.sin(clamp(h.t / 0.34, 0, 1) * Math.PI) * 0.4;
    const c = this.cam, s = this.calm || this.still ? 0 : this.shake * this.shake * 0.22, bb = this.calm ? 0 : this.bob, sx = Math.sin(this.yaw), cz = Math.cos(this.yaw), fall = this.deadT != null ? ease(clamp(this.deadT / 0.7, 0, 1)) : 0, back = (BACK - jab) * (1 - fall), peek = h.k === 'busca' ? Math.sin(clamp(h.t / 0.55, 0, 1) * Math.PI) : 0;
    c.position.set(this.p.x - sx * back + Math.sin(T * 61) * s, EYE - fall * 1.1 - peek * 0.22 + Math.abs(Math.sin(this.walk || 0)) * 0.055 * bb + Math.sin(T * 1.6) * 0.008 + Math.sin(T * 73 + 1) * s, this.p.z - cz * back); c.rotation.order = 'YXZ'; { let pt = -0.055; const fo = this.focusFoe(me); if (fo) { const r = this.units.get(fo.id); if (r) { const d2 = Math.max(1.8, Math.hypot(r.ch.g.position.x - c.position.x, r.ch.g.position.z - c.position.z)), hh = r.h - 0.3; pt = clamp(Math.atan2(hh - EYE, d2) - (this.portraitMode ? 0.13 : 0.2), -0.22, 0.42); } } if (this.real && !fo) { const b = S.boxes.find((q) => q.reg === me.reg && q.c === at(me.x, me.y)); if (b && (b.d === me.dir || b.k === 'espolio' || b.k === 'reliquia')) pt = this.portraitMode ? -0.3 : -0.36; } this.pt = lerp(this.pt ?? pt, pt, 1 - Math.exp(-dt * 5)); } c.rotation.set(this.pt - peek * 0.3 + fall * 0.12, this.yaw + Math.PI, fall * 0.35 + Math.sin(this.walk || 0) * 0.008 * bb); c.updateMatrixWorld(); U.uHero.value.set(0, -50, 0);
    this.hall.night = lerp(this.hall.night, clamp((S.t - 30) / 330, 0, 1), 1 - Math.exp(-dt * 2)); this.hall.update(c.position, T, dt, S.areas[me.reg] === 2 ? 0.62 : 0); this.drawHands(dt, T, me, bb); this.loot.sync(S, me.reg, me); this.loot.update(dt, T, c, this.hall.lit, this.calm);

    /* quem está na região */
    for (const id in S.units) { const u = S.units[id]; if (u.reg === me.reg && u.id !== this.watch && (u.alive || this.units.has(u.id))) this.rec(u); }
    for (const [id, r] of this.units) {
      const u = r.u, ch = r.ch; if (S.units[id] !== u || u.id === this.watch || (u.reg !== me.reg && (r.gone = (r.gone || 0) + dt) > 0.35)) { this.scene.remove(ch.g); ch.free(); this.units.delete(id); continue; }
      if (u.reg !== me.reg) { r.a = Math.max(0, r.a - dt * 4); } const [x, z] = u.reg === me.reg ? posOf(u) : [r.x, r.z], ex = x - r.x, ez = z - r.z, dd = Math.hypot(ex, ez), v0 = Math.max(8, dd * 6), k = dd > 0.001 ? Math.min(1, (v0 * dt) / dd) : 0; r.x += ex * k; r.z += ez * k; const v = dd > 0.05 ? 4.2 : 0; r.sp = lerp(r.sp, v, 1 - Math.exp(-dt * 14));
      const deadT = u.alive ? null : (r.deadT = (r.deadT || 0) + dt), lit = this.hall.lit && this.hall.lit.has(at(clamp(Math.round(r.x / CELL), 0, 10), clamp(Math.round(r.z / CELL), 0, 10))), sneak = u.kind === 'c' && u.stance === 'furtiva' && u.alive, seen = !u.alive || !sneak || sim.sees(me, u); r.a = lerp(r.a, seen && u.reg === me.reg ? 1 : 0, 1 - Math.exp(-dt * 9)); ch.g.visible = lit && r.a > 0.03 && !(deadT > 3.4); r.vis = ch.g.visible; r.swingT += dt; r.castT += dt; r.hitT += dt; if (r.windT != null) r.windT += dt; if (!ch.g.visible) { r.hp = u.hp; continue; }
      const want = r.castT < 0.4 && r.dirLock != null ? r.dirLock : dd > 0.3 ? Math.atan2(ex, ez) : YAW[u.dir]; r.dir += angDiff(r.dir, want) * (1 - Math.exp(-dt * 14)); const lg = r.lunge && (r.swingT < 0.45 || r.hitT < 0.45) ? Math.sin(clamp(Math.min(r.swingT, r.hitT) / 0.45, 0, 1) * Math.PI) * 0.9 * r.lunge : 0; const nx = this.p.x - r.x, nz = this.p.z - r.z, nd = Math.hypot(nx, nz), cl = u.alive && u.reg === me.reg && nd > 2.5 && nd < 4.6 && Math.min(Math.abs(nx), Math.abs(nz)) < 1 ? (u.mon === 'wyrm' ? 0 : 0.85) : 0; r.cl = lerp(r.cl || 0, u.mon === 'wyrm' && cl === 0 && nd < 4.6 ? -0.9 : cl, 1 - Math.exp(-dt * 7)); ch.g.position.set(r.x + Math.sin(r.dir) * lg + (nx / (nd || 1)) * r.cl, 0, r.z + Math.cos(r.dir) * lg + (nz / (nd || 1)) * r.cl); ch.g.rotation.y = r.dir;
      const st = { v: r.sp, rel: 0, time: T }; if (u.kind === 'c') { const wp = u.equip.arma; if (wp !== r.wep) { r.wep = wp; if (r.wm) ch.bones.haR.remove(r.wm); r.wm = wp ? makeWeapon(wp, ch.mat, ch.line && ch.line.material) : null; if (r.wm) { if (ch.novo) r.wm.children[0].geometry = cabo(wp); ch.bones.haR.add(r.wm); } } st.wt = wp ? ITEMS[wp].wt : null; if (r.swingT < 0.45) st.swing = { p: r.swingT / 0.45, hit: 0.4, combo: r.combo || 0 }; else if (r.castT < 0.5) st.cast = { p: r.castT / 0.5, aim: 'dir' }; if (u.act) { st.act = u.act.k === 'forja' ? 'forja' : u.act.k === 'descanso' ? null : 'busca'; st.rest = u.act.k === 'descanso'; } st.low = u.hp < sim.stats(u).maxHp * 0.25; if (r.wm) r.wm.visible = !st.act || st.act === 'forja'; const fera = sim.on(u, 'fera'); ch.inner.scale.setScalar(ch.scale * (fera ? 1.1 : 1)); ch.u.uTint.value.setHex(fera ? 0x4a1804 : sim.on(u, 'escudo') ? 0x2a2820 : 0); } else if (u.z && u.alive) { st.rest = st.nap = true; r.nap = (r.nap ?? Math.random() * 2) + dt; if (r.nap > 2.6) { r.nap = 0; if (this.near(u)) this.num(r.x, r.h * 0.8, r.z, 'z z z', 'miss'); } } else { if (u.wind && u.alive) st.wind = { p: Math.min(1, (r.windT || 0) / 0.5), k: u.mon === 'wyrm' ? 'sopro' : 'circ' }; else if (r.hitT < 0.4) { st.hitp = 1; st.hitk = r.hitK; } else if (r.swingT < 0.16) st.wind = { p: r.swingT / 0.16, k: 'cone' }; else if (r.swingT < 0.45) { st.hitp = 1; st.hitk = 'cone'; } else if (r.castT < 0.4) { st.hitp = 1; st.hitk = 'proj'; } }
      const stunned = u.alive && u.free > S.t + 1 && !u.act && S.t < (u.noStun || 0); if (stunned) { st.stun = true; if (Math.random() < dt * 10) F.burst(1, r.x, r.h, r.z, { c: 0xffe070, v: 0.7, up: 0.3, r: 0.3, size: 0.1, life: 0.5, grav: 0 }); } if (sim.on(u, 'bleed') && Math.random() < dt * 8) F.burst(1, r.x, 1, r.z, { c: 0xd02038, v: 0.4, up: 0.4, r: 0.2, size: 0.09, life: 0.5, solid: 1, grav: -9 }); if (sim.on(u, 'slow') && Math.random() < dt * 7) F.burst(1, r.x, 0.3, r.z, { c: 0x9ac8ff, v: 0.3, up: 0.6, r: 0.5, size: 0.1, life: 0.6, grav: 0 });
      if (deadT != null) { st.dead = deadT; st.v = 0; if (deadT > 2) ch.g.position.y -= (deadT - 2) * 0.35; } const stone = r.stone >= S.t && u.alive; r.stop = Math.max(0, (r.stop || 0) - dt); if (S.over && u.alive && u.kind === 'c') st.win = true; if (!stone || !r.froze) animate(ch, r.stop > 0 && u.alive ? dt * 0.12 : dt, st); r.froze = stone; ch.u.uStone.value = lerp(ch.u.uStone.value, stone ? 1 : 0, Math.min(1, dt * 10)); r.flash = Math.max(0, r.flash - dt * 6); ch.u.uFlash.value = r.flash * (r.acende ?? 0.2); const gh = r.a * (sneak ? 0.55 : 1) * (sim.on(u, 'intocavel') ? 0.2 : 1) * (deadT > 2.4 ? clamp(3.4 - deadT, 0, 1) : 1); ch.u.uGhost.value = gh; if (ch.lu) ch.lu.uGhost.value = gh;
      if (this.queue.length === 0) r.hp = u.hp;
    }
    this.proj.anda(dt); if (this.tremor && (this.tremor[0] -= dt) <= 0) { this.shake = Math.min(1, this.shake + this.tremor[1]); this.tremor = null; }
    for (const z of S.zones) if (z.reg === me.reg) this.golpes.zona(z, dt);
    this.idle = this.queue.length || d > 0.01 || Math.abs(ad) > 0.01 ? 0 : (this.idle || 0) + dt0; if (this.idle > 0.7) this.prepare(me);
    let n = 0; const M = new THREE.Matrix4(), Qn = new THREE.Quaternion().setFromAxisAngle(new V3(0, 1, 0), T * 1.6); for (const b of this.hall.marks || []) { if (n >= 24 || b.b.c == null) break; const q = Math.hypot(b.x - this.p.x, b.z - this.p.z); if (q > 15 || !this.hall.lit.has(b.b.c)) continue; const e = smooth(15, 10, q) * (b.b.open ? 0.6 : 1) * (this.real ? 0.55 : 1); M.compose(new V3(b.x, b.y + Math.sin(T * 2.6 + b.x) * 0.06, b.z), Qn, new V3(e, e, e)); this.mark.setMatrixAt(n++, M); } this.mark.count = n; this.mark.instanceMatrix.needsUpdate = true; F.relic(S.relic && S.relic.reg === me.reg && this.hall.lit.has(S.relic.c) ? { x: (S.relic.c % GS) * CELL + 0.5, z: ((S.relic.c / GS) | 0) * CELL + 0.55 } : null);
    const am = THEME[me.reg].amb; if (am && Math.random() < dt * 9 * am[1] * this.Q.fx) { const a = this.yaw + (Math.random() - 0.5) * 1.6, q = 1.5 + Math.random() * 7; F.burst(1, this.p.x + Math.sin(a) * q, 0.4 + Math.random() * 2.2, this.p.z + Math.cos(a) * q, { c: am[0], v: 0.35, up: 0.25, size: 0.05, life: 3.2, grav: 0, delay: 0 }); }
    F.update(dt); this.draw(); this.overlay(dt, me);
  }
  drawHands(dt, T, me, bb) {
    const H = this.hands, c = this.cam, h = this.hand, asp = this.w / this.h, wide = clamp(asp, 0.62, 1.7), k = Math.tan((c.fov * Math.PI) / 360); H.visible = me.alive && !this.inMenu && me.id === this.sim.S.me; if (this.real) this.hall.chama.set(c.position.x, 2.1, c.position.z); if (!H.visible) return; H.position.copy(c.position); H.quaternion.copy(c.quaternion);
    const D = 0.62, X = D * k * wide * 0.56, Y = -D * k * 0.72, sway = Math.sin((this.walk || 0) * 0.5) * 0.014 * bb, br = Math.sin(T * 1.6) * 0.004; let rx = 0, ry = 0, rz = 0, px = X + sway, py = Y + br + Math.abs(Math.cos((this.walk || 0) * 0.5)) * 0.012 * bb, pz = -D, lx = -X * 1.04 + sway, ly = Y - 0.03 + br, lz = -D, lrx = 0; const R = this.right, L = this.left, sw = (d) => clamp(h.t / d, 0, 1);
    const e = h.t < 0.6 ? h.k : '', rev = (h.n || 0) % 2; if (e === 'espada' || e === 'machado') { const p = sw(e === 'machado' ? 0.42 : 0.34), w = p < 0.25 ? p / 0.25 : 1, q = p < 0.25 ? 0 : out((p - 0.25) / 0.75), b = Math.sin(clamp(p, 0, 1) * Math.PI); rz = (rev ? 1 : -1) * (0.7 * w - 2.2 * q) * b * 1.25; rx = -1.0 * b * q; px -= b * q * X * (rev ? 0.3 : 1.25); py += b * 0.2; pz -= b * 0.18; } else if (e === 'martelo') { const p = sw(0.44), b = Math.sin(p * Math.PI); rx = p < 0.35 ? 0.9 * (p / 0.35) : 0.9 - 2.5 * out((p - 0.35) / 0.65) * b * 1.2; px -= b * X * 0.7; py += b * 0.22; pz -= b * 0.16; } else if (e === 'adaga' || e === 'lanca') { const p = sw(0.32), b = Math.sin(p * Math.PI) * (e === 'adaga' && p > 0.5 ? 1 : 1); rx = -0.75 * b; pz -= b * 0.34; px -= b * X * 0.72; py += b * 0.13; } else if (e === 'arco') { const b = Math.exp(-h.t * 9); pz += b * 0.12; rx = b * 0.35; } else if (e === 'cajado' || e === 'magia') { const b = Math.sin(sw(0.5) * Math.PI); py += b * 0.12; pz -= b * 0.14; rx = -0.4 * b; ly += b * 0.18; lz -= b * 0.12; lx += b * X * 0.4; } else if (e === 'busca' || e === 'come' || e === 'joga') { const b = Math.sin(sw(0.55) * Math.PI); py -= b * 0.25; ly += b * 0.1; lz -= b * 0.1; lrx = -0.3 * b; } else if (e === 'forja') { const b = Math.abs(Math.sin(h.t * 11)) * (1 - sw(0.6)); py += b * 0.12; rx = -0.6 * b; }
    if (me.guard > this.sim.S.t) { px -= X * 0.62; py += 0.13; rz += 0.95; rx += 0.25; } if (me.act && me.act.k === 'descanso') { py -= 0.2; ly -= 0.05; } if (this.wt === 'arco') { px -= X * 0.42; lx = px - 0.05; ly = py - 0.03; lz = pz - 0.17; }
    const g = 1 - Math.exp(-dt * 22), S = this.hs || (this.hs = [px, py, pz, rx, ry, rz, lx, ly, lz, lrx]); [px, py, pz, rx, ry, rz, lx, ly, lz, lrx].forEach((v, i) => (S[i] = lerp(S[i], v, e ? 1 - Math.exp(-dt * 40) : g))); const sc = clamp(0.72 + k * 0.42, 0.9, 1.15); R.scale.setScalar(sc); L.scale.setScalar(sc); R.position.set(S[0], S[1], S[2]); R.rotation.set(S[3], S[4], S[5]); L.position.set(S[6], S[7], S[8]); L.rotation.set(S[9], 0, 0.12); this.hm.userData.u.uTint.value.setHex(this.sim.on(me, 'fera') ? 0x3a1204 : 0);
    { const id = me.equip.arma, gl = id && glowOf(id); if (gl && this.wm && this.wm.parent && Math.random() < dt * (ITEMS[id].r > 3 ? 11 : 5) * this.Q.fx) { H.updateMatrixWorld(true); const B = this.wm.children[0].geometry.boundingBox, q = new V3((Math.random() - 0.5) * 0.05, B.min.y * Math.random() * 0.6, B.max.z * (0.35 + Math.random() * 0.62)).applyMatrix4(this.wm.children[0].matrixWorld); this.fx.burst(1, q.x, q.y, q.z, { c: gl, v: 0.05, up: 0.16, r: 0.01, h: 0, size: 0.013, life: 0.8, grav: 0.05 }); } } /* arma encantada solta faíscas da própria cor */
    if (this.real) { H.updateMatrixWorld(true); const q = this.maos.luz ? this.maos.esq.localToWorld(this.maos.ponta.clone()) : new V3(-0.35, 0.3, -0.5).applyQuaternion(H.quaternion).add(H.position); this.hall.chama.copy(q); if (this.maos.luz && Math.random() < dt * 6) this.fx.burst(1, q.x, q.y + 0.1, q.z, { c: 0xffa040, v: 0.12, up: 0.7, r: 0.03, h: 0, size: 0.012, life: 0.9, grav: 0.2, solid: 0.02 }); }
    if (this.tor) { const q = new V3(0, 0.33, 0).applyMatrix4(L.matrixWorld.compose(L.position, L.quaternion, L.scale)); q.applyQuaternion(H.quaternion).add(H.position); this.flm.material.uniforms.w.value = lerp(this.flm.material.uniforms.w.value, clamp((this.lyaw ?? this.yaw) - this.yaw, -0.2, 0.2) * 9 + (this.bob || 0) * 0.35, 1 - Math.exp(-dt * 8)); this.lyaw = this.yaw; if (Math.random() < dt * 5) this.fx.burst(1, q.x, q.y + 0.08, q.z, { c: 0xffa040, v: 0.12, up: 0.7, r: 0.02, h: 0, size: 0.014, life: 0.9, grav: 0.2, solid: 0.02 }); }
  }
  project(x, y, z) { const v = new V3(x, y, z).project(this.cam); return [(v.x * 0.5 + 0.5) * this.w, (0.5 - v.y * 0.5) * this.h, v.z < 1 && v.z > -1]; }
  overlay(dt, me) {
    const c = this.ctx, sim = this.sim; c.clearRect(0, 0, this.w, this.h); c.textAlign = 'center'; c.lineJoin = 'round'; const L = [...this.units.values()].filter((r) => r.vis && r.u.alive && r.a > 0.4 && this.near(r.u)).map((r) => [Math.hypot(r.x - this.p.x, r.z - this.p.z), r]).sort((a, b) => b[0] - a[0]);
    const fo = this.focusFoe(me);
    if (this.hurtA > 0.05 && this.hurtDir != null) { const R = Math.min(this.w, this.h) * 0.36, a = -this.hurtDir - Math.PI / 2, X = this.w / 2, Y = this.h * 0.5; c.save(); c.globalAlpha = Math.min(1, this.hurtA * 1.6); c.lineCap = 'round'; for (const [w, q] of [[13, 'rgba(20,6,6,.75)'], [8, '#ff4a34']]) { c.lineWidth = w; c.strokeStyle = q; c.beginPath(); c.arc(X, Y, R, a - 0.34, a + 0.34); c.stroke(); } c.restore(); c.globalAlpha = 1; }
    for (const [d, r] of L) {
      const u = r.u, mon = u.kind === 'm', mx = sim.stats(u).maxHp, [x, y0, ok] = u === fo ? [0, 0, false] : this.project(r.ch.g.position.x, r.h + 0.12, r.ch.g.position.z); if (!ok || x < -60 || x > this.w + 60) continue; const y = Math.max(y0, 118), k = clamp(1.25 - d * 0.045, 0.62, 1.1), w = (mon ? 84 : 104) * k, h = 8 * k; r.lag = r.lag == null || r.hp > r.lag ? r.hp : lerp(r.lag, r.hp, Math.min(1, dt * 4)); c.globalAlpha = r.a; c.fillStyle = 'rgba(10,14,14,.85)'; c.fillRect(x - w / 2 - 2, y - 2, w + 4, h + 4); c.fillStyle = '#f4e6c8'; c.fillRect(x - w / 2, y, w * clamp(r.lag / mx, 0, 1), h); c.fillStyle = mon ? '#e0a04a' : '#e8503e'; c.fillRect(x - w / 2, y, w * clamp(r.hp / mx, 0, 1), h);
      if (d < 26) { c.font = `700 ${Math.round(17 * k)}px "Alegreya Sans", sans-serif`; c.lineWidth = 4; c.strokeStyle = 'rgba(10,14,14,.85)'; const t = mon ? u.name + (u.elite ? ', alfa' : '') : `${u.name}, nível ${u.level}`; c.strokeText(t, x, y - 7 * k); c.fillStyle = '#f7eddc'; c.fillText(t, x, y - 7 * k); }
    } c.globalAlpha = 1;
    this.nums = this.nums.filter((n) => { n.t += dt; const E = n.k === 'warn' || n.k === 'nome' ? 1.5 : 1; if (n.t > E) return false; const [x, y, ok] = this.project(n.x, n.y + (1 - (1 - n.t / E) ** 2) * 0.55, n.z); if (!ok) return true; const s = { crit: 38, warn: 21, nome: 24, miss: 20, me: 32, dot: 20, heal: 26 }[n.k] || 28, pop = 1 + Math.max(0, 0.14 - n.t) * 4; c.globalAlpha = Math.min(1, (E - n.t) * 3.5); c.font = n.k === 'nome' ? `600 ${Math.round(s * pop)}px "Grenze Gotisch", serif` : `800 ${Math.round(s * pop)}px "Alegreya Sans", sans-serif`; c.lineWidth = 5; c.strokeStyle = 'rgba(16,12,14,.85)'; const X = clamp(x, 60, this.w - 60); c.strokeText(n.v, X, y); c.fillStyle = { crit: '#ffc23d', me: '#ff7a66', heal: '#8ef0a0', dot: '#ff8a9a', miss: '#d8e8f0', warn: '#ffc23d', nome: '#ffe2a8' }[n.k] || '#fff6e4'; c.fillText(n.v, X, y); return true; }); c.globalAlpha = 1;
  }
}
