/* Partida, telas e laço principal. */
import { createMatch, resumeMatch } from './core/sim.js';
import { world } from './core/world.js';
import { HEROES } from './core/kits.js';
import { ITEMS } from './core/data.js';
import { View, QUALITY } from './render/view.js';
import { makeUI } from './ui/ui.js';
import { ic } from './ui/icons.js';
import { makeInput } from './input.js';
import { audio } from './audio.js';
import * as THREE from './vendor/three.module.min.js';

const $ = (i) => document.getElementById(i), CFG = 'ultima-chama-3d', SAVE = 'ultima-chama-3d-partida', STEP = 1 / 30;
const store = { get: (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* sem armazenamento: o jogo segue */ } }, del: (k) => { try { localStorage.removeItem(k); } catch { /* idem */ } } };
const coarse = matchMedia('(pointer: coarse)').matches, cfg = { hero: 0, level: 'normal', vol: 0.7, pause: true, qual: coarse ? 'media' : 'alta', seen: {}, rec: {}, ...(store.get(CFG) || {}) }; if (!QUALITY[cfg.qual]) cfg.qual = 'media';
const q = new URLSearchParams(location.search); if (q.get('q')) cfg.qual = q.get('q');

let sim = null, view, ui, input, screen = 'load', paused = false, acc = 0, prev = 0, saveT = 0, endT = -1, mapImg, saved = store.get(SAVE), counted = false; if (saved && saved.ver !== 1) saved = null;
const G = {
  cfg, faceURL: [], sim: () => sim, me: () => sim && sim.U(sim.S.me), view: () => view, input: () => input, icons: () => view.icons, mapImg: () => mapImg, inMatch: () => screen === 'hud', playing: () => screen === 'hud' && !paused && !ui.modal && G.me().alive && !sim.S.over,
  ability: (s) => sim.abilityOf(G.me(), s), saveCfg: () => store.set(CFG, cfg), saved: () => !!saved, reload: () => { persist(); location.reload(); },
  send: (c, a) => { if (!sim || screen !== 'hud') return false; if (view.watch !== sim.S.me) return false; return sim.cmd(c, a); }, paused: (on) => { paused = on; if (on && input) { input.reset(); if (sim) { sim.cmd('mover', { x: 0, z: 0 }); sim.cmd('atacar', { on: false }); } } },
  escape: () => { if (screen !== 'hud') { ui.close(); return; } if (ui.modal) ui.close(); else ui.open('pausa'); }, modalKey: (c) => ui && ui.key(c), quick: (i, a) => { const s = ui.quick(i); if (s) G.send('usar', { i: s.i, ...a }); },
  boxAt: (c) => { const u = G.me(); return sim.S.boxes.find((b) => (!b.open || b.items.length) && Math.hypot(b.x - c.px, b.z - c.pz) < 1.1 && Math.hypot(b.x - u.x, b.z - u.z) < 2.3); }, hub: (i) => { const h = world().hubs[i]; return { x: h.x, z: h.z }; },
  go: (n) => { screen = n; sim = null; paused = false; view.setMenu(true); ui.screen(n); }, start: () => begin(createMatch({ hero: cfg.hero, level: cfg.level })), resume: () => { const s = saved || store.get(SAVE); if (s) begin(resumeMatch(s)); else G.go('select'); },
  quit: () => { persist(); G.go('title'); }, watch: () => { const w = sim.champs().sort((a, b) => b.kills - a.kills)[0]; if (w) view.watch = w.id; },
};
function begin(s) { sim = s; screen = 'hud'; paused = false; acc = 0; endT = -1; counted = false; view.setMenu(false); view.setMatch(sim); ui.close(); ui.screen('hud'); input.reset(); audio.unlock(); }
function persist() { if (screen === 'hud' && sim && G.me().alive && !sim.S.over) { saved = JSON.parse(JSON.stringify(sim.S)); store.set(SAVE, saved); } }
function finish() { const u = G.me(); if (!counted) { counted = true; saved = null; store.del(SAVE); const r = cfg.rec; r.games = (r.games || 0) + 1; if (u.rank === 1) r.wins = (r.wins || 0) + 1; r.best = Math.min(r.best || 99, u.rank); G.saveCfg(); audio.play(u.rank === 1 ? 'win' : 'lose'); } ui.open('fim'); }

const SW = { espada: 'swing', adaga: 'swing', lanca: 'swing', machado: 'heavy', martelo: 'heavy', arco: 'shoot', cajado: 'magic' }, BM = { raio: 'zap', pedra: 'boom', fogo: 'boom', brasa: 'boom', lodo: 'mist' };
function sound(e, u, vis) {
  const me = G.me(), src = u || (e.x != null ? e : null), d = src && view ? Math.hypot(src.x - view.focus.x, src.z - view.focus.z) : 0, mine = u === me, P = (n) => audio.play(n, mine ? 0 : d);
  switch (e.t) { case 'swing': P(SW[e.wt]); break; case 'hit': P(mine ? 'hurt' : e.crit ? 'crit' : 'hit'); if (mine && navigator.vibrate) { try { navigator.vibrate(18); } catch { /* sem vibração */ } } break; case 'cast': P(e.slot === 'r' ? 'ult' : 'cast'); break; case 'cone': if (e.fx === 'raio') P('zap'); break; case 'boom': case 'slam': P(BM[e.fx] || 'boom'); break; case 'dodge': case 'blink': P('dodge'); break; case 'stun': P('stun'); break; case 'aggro': P('growl'); break; case 'wind': P('warn'); break; case 'snap': P('snap'); break; case 'shot': if (e.fx && !SW[e.fx] && u && u.kind === 'm') P('magic'); break;
    case 'loot': if (mine) audio.play(e.want.length ? 'want' : 'loot'); else P('open'); break; case 'forging': if (mine) { audio.play('anvil'); } break; case 'craft': if (mine) audio.play(ITEMS[e.id].r >= 3 ? 'legend' : 'craft'); break; case 'level': if (mine) audio.play('level'); break; case 'eat': if (mine) audio.play('eat'); break; case 'toll': audio.play('toll'); break; case 'death': P('death'); break; case 'mist': if (mine) audio.play('mist'); break; case 'log': if (e.c === 'relic') audio.play('relic'); break; }
}

/* mapa: a própria ilha, fotografada de cima */
function shootMap() {
  const N = 720, cam = new THREE.OrthographicCamera(-104, 104, 104, -104, 1, 300), rt = new THREE.WebGLRenderTarget(N, N, { samples: 4, colorSpace: THREE.SRGBColorSpace }), r = view.r, s = view.scene, st = view.stage; cam.position.set(0, 150, 0); cam.up.set(0, 0, -1); cam.lookAt(0, 0, 0);
  const f = s.fog; st.setTime(0); st.update(0, 0, 1, false, true); s.fog = null; view.menu.visible = false; st.sky.visible = false; const sh = st.sun.castShadow; st.sun.castShadow = false; st.points.forEach((p) => (p.intensity = 0)); r.setRenderTarget(rt); r.setClearColor(0x17323a, 1); r.clear(); r.render(s, cam); const b = new Uint8Array(N * N * 4); r.readRenderTargetPixels(rt, 0, 0, N, N, b); r.setRenderTarget(null); rt.dispose(); s.fog = f; st.sun.castShadow = sh; st.sky.visible = true; view.menu.visible = true;
  const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d'), im = x.createImageData(N, N); for (let j = 0; j < N; j++) im.data.set(b.subarray((N - 1 - j) * N * 4, (N - j) * N * 4), j * N * 4); for (let i = 0; i < im.data.length; i += 4) { im.data[i] = Math.min(255, im.data[i] * 1.38); im.data[i + 1] = Math.min(255, im.data[i + 1] * 1.38); im.data[i + 2] = Math.min(255, im.data[i + 2] * 1.36); im.data[i + 3] = 255; } x.putImageData(im, 0, 0); return c;
}

function tick(t) {
  requestAnimationFrame(tick); const dt = Math.min(0.1, (t - prev) / 1000 || 0.016); prev = t; advance(dt);
}
function advance(dt) {
  if (screen === 'title' || screen === 'select') { view.menuFrame(dt, cfg.hero, screen); audio.tick(dt, false); return; } if (screen !== 'hud') return;
  const S = sim.S, me = G.me(); if (!paused) {
    input.frame(); acc += dt; let n = 0; while (acc >= STEP && n++ < 5) { view.snap(); sim.step(STEP); acc -= STEP; const ev = sim.drain(); if (ev.length) { view.events(ev); } } if (acc > STEP) acc = 0;
    saveT += dt; if (saveT > 8) { saveT = 0; persist(); }
    if (!me.alive || S.over) { if (endT < 0) endT = 0; endT += dt; const w = view.watch !== S.me; if (!ui.modal && ((endT > 2.6 && !w) || (S.over && endT > 2.6))) { finish(); } if (w && !S.over && !sim.U(view.watch).alive) G.watch(); }
  }
  view.frame(paused ? 0.0001 : dt, paused ? 1 : acc / STEP, input); ui.hud(dt); if (!paused) ui.hints(dt); audio.tick(dt, !!S.ring || S.now - me.fightAt < 5);
}

async function boot() {
  const bar = $('bar'), msg = $('msg'), next = () => new Promise((r) => setTimeout(r, 0)); await next(); await next();
  try { view = new View($('gl'), $('ov'), cfg.qual); } catch (e) { msg.textContent = 'Este navegador não conseguiu iniciar o 3D (WebGL 2). Tente pelo Chrome, Edge ou Safari atualizados.'; return; }
  let k = 0; const it = view.build(); for (;;) { const s = it.next(); if (s.done) break; k++; msg.textContent = s.value; bar.style.width = `${Math.min(96, 6 + (k / 28) * 90)}%`; await next(); }
  try { await Promise.race([Promise.all(['500 16px "Alegreya Sans"', '700 16px "Alegreya Sans"', '800 16px "Alegreya Sans"', '600 40px "Grenze Gotisch"'].map((f) => document.fonts.load(f))), new Promise((r) => setTimeout(r, 2500))]); } catch { /* usa a fonte do sistema */ }
  mapImg = shootMap(); document.documentElement.style.setProperty('--sheet', `url(${view.icons.canvas.toDataURL()})`); document.documentElement.style.setProperty('--cols', view.icons.cols); document.documentElement.style.setProperty('--rows', view.icons.rows); G.faceURL = view.faces.map((c) => c.toDataURL());
  document.querySelectorAll('[data-i]').forEach((e) => (e.innerHTML = ic(e.dataset.i) + e.innerHTML)); audio.volume(cfg.vol); ui = makeUI(G); ui.init(); input = makeInput(G); view.onEvent = (e, u, vis) => { sound(e, u, vis); ui.event(e, u); };
  addEventListener('resize', () => view.resize()); document.addEventListener('visibilitychange', () => { audio.suspend(document.hidden); if (document.hidden) { persist(); if (screen === 'hud' && !ui.modal && G.me().alive && !sim.S.over) ui.open('pausa'); } }); addEventListener('pagehide', persist); addEventListener('pointerdown', () => audio.unlock(), { capture: true });
  $('gl').addEventListener('webglcontextlost', (e) => { e.preventDefault(); persist(); location.reload(); }); G.go('title'); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 600);
  if (q.has('teste')) { window.G = G; window.advance = advance; window.begin = begin; window.createMatch = createMatch; window.ok = 1; } else requestAnimationFrame(tick);
}
boot();
