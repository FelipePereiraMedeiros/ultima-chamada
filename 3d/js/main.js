/* Partida, telas e laço principal. Um turno só acontece depois que o jogador age;
   entre um turno e outro, a tela tem o tempo de mostrar o que cada um fez. */
import { createMatch, resumeMatch } from './core/turn.js';
import { HEROES } from './core/moves.js';
import { ITEMS, RECIPES } from './core/data.js';
import { GS, GATE, beside, regionMap, toward } from './core/maps.js';
import { route } from './core/foes.js';
import { View, QUALITY } from './render/view.js';
import { FOLHAS } from './real/assets.js';
import { ICONES } from './real/folhas.js';
import { makeUI } from './ui/ui.js';
import { owned, solve } from './core/planner.js';
import { ic } from './ui/icons.js';
import { makeInput } from './input.js';
import { audio } from './audio.js';
import { temCena, emCena, preparaCena, tocaCena } from './cena.js';

const $ = (i) => document.getElementById(i), CFG = 'ultima-chama-3d', SAVE = 'ultima-chama-turnos';
const store = { get: (k) => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* sem armazenamento: o jogo segue */ } }, del: (k) => { try { localStorage.removeItem(k); } catch { /* idem */ } } };
const coarse = matchMedia('(pointer: coarse)').matches, cfg = { hero: 0, level: 'normal', vol: 0.7, qual: coarse ? 'media' : 'alta', seen: {}, rec: {}, ...(store.get(CFG) || {}) }; if (!QUALITY[cfg.qual]) cfg.qual = 'media';
const q = new URLSearchParams(location.search); if (q.get('q')) cfg.qual = q.get('q');

let sim = null, view, ui, screen = 'load', wait = 0, segura = [], desde = 0, fila = [], trip = -1, tripHp = 0, walk = null, serie = null, fuga = false, ferido = false, prev = 0, saveT = 0, endT = -1, saved = store.get(SAVE), counted = false, finale = false, intro = 0; if (saved && !(saved.ver === 4 || saved.ver === 5)) saved = null; /* 4: antes do domínio de arma; resumeMatch converte */
const WHY = { atacar: 'Ninguém ao alcance à sua frente.', habil: 'Ninguém ao alcance desta habilidade.', vasculhar: 'Esta casa já foi vasculhada.', descansar: 'Não dá para descansar na névoa.', usar: 'Não dá para usar isso agora.', forjar: 'Faltam materiais.' };
const G = {
  cfg, sim: () => sim, me: () => sim && sim.me(), view: () => view, icons: () => ICONES, inMatch: () => screen === 'hud', playing: () => screen === 'hud' && intro <= 0 && !view.esperando && !ui.modal && G.me().alive && !sim.S.over, saveCfg: () => store.set(CFG, cfg), saved: () => !!saved, reload: () => { persist(); location.reload(); },
  /* o que está sendo segurado: a tecla, o botão ou o dedo mais recente manda; soltou, volta o anterior */
  hold: (c, id = 0) => { const topo = segura[segura.length - 1]; segura = segura.filter((h) => h.id !== id); if (c) segura.push({ c, id }); const h = segura[segura.length - 1]; if (h !== topo) desde = c ? 0 : 9; }, soltaTudo: () => { segura = []; }, escape: () => { if (screen !== 'hud') { ui.close(); return; } if (ui.modal) ui.close(); else ui.open('pausa'); }, menuKey: (c) => ui && ui.key(c), quick: (i) => { const s = ui.quick(i); if (s) G.send('usar', { i: s.i }); },
  /* uma ação do jogador; se um turno ainda está na tela, entra na fila, na ordem em que foi pedida */
  send: (c, a) => { if (!sim || intro > 0 || view.esperando || screen !== 'hud' || !G.me().alive || sim.S.over) return false; if (c !== 'auto') { trip = -1; walk = null; serie = null; } if (c === 'dom') { const k = sim.cmd(c, a); flush(); return k >= 0; } if (['postura', 'fixar', 'largar', 'trocar'].includes(c)) { if (sim.busy()) return false; const k = sim.cmd(c, a); flush(); return k >= 0; } if (wait > 0.06 || sim.busy()) { if (c === 'atacar' && fila.length && fila[fila.length - 1][0] === 'atacar') return true; if (fila.length < 3) fila.push([c, a]); else fila[2] = [c, a]; return true; } return doit(c, a); },
  travel: (r, foge = false) => { trip = r; walk = null; fuga = foge; ferido = false; tripHp = G.me().hp; fila = []; }, walk: (c) => startWalk(c), correndo: () => !!(walk && walk.corre) || trip >= 0,
  /* corre até o próximo baú, canto novo ou região; tocar de novo para */
  corre: () => { if (!G.playing()) return; if (G.correndo()) { walk = null; trip = -1; return; } const r = ui.rumo(); if (!r) return; if (r.r != null) G.travel(r.r); else if (startWalk(r.c)) { walk.corre = true; audio.play('tap'); } },
  /* faz em sequência os passos que faltam para uma peça, enquanto ninguém atrapalhar */
  serie: (id) => { trip = -1; walk = null; fila = []; ferido = false; serie = id; }, dest: () => (walk && sim && walk.reg === G.me().reg ? walk.c : -1),
  /* o final em vídeo: depois de vencer, e de novo quando o jogador quiser */
  temCena: (i) => temCena(HEROES[i].key), cena: (i, fim = () => {}) => tocaCena(HEROES[i].key, HEROES[i].wish, cfg.vol, fim),
  /* região segura mais próxima de quem está numa região condenada */
  refuge: () => { const S = sim.S, u = G.me(); if (!S.areas[u.reg]) return -1; const r = route(sim, u.reg, (i) => S.areas[i] === 0) || (S.areas[u.reg] === 2 ? route(sim, u.reg, (i) => S.areas[i] === 0, false) || route(sim, u.reg, (i) => S.areas[i] === 1, false) : null); return r ? r.goal : -1; }, swap: () => ui.swapOpen(), skip: () => { if (intro > 0) { endIntro(); return true; } return false; }, skipIntro: () => { if (intro > 0) endIntro(); }, go: (n) => { document.body.classList.remove('fallen', 'win'); finale = false; intro = 0; ui && ui.intro(null); $('hud').style.visibility = ''; sceneReg = -1; screen = n; sim = null; layout(); view.setMenu(true); ui.screen(n); }, start: () => { begin(createMatch({ hero: cfg.hero, level: cfg.level })); intro = 6.4; ui.intro(G.me().hero); }, resume: () => { const s = saved || store.get(SAVE); if (s) begin(resumeMatch(s)); else G.go('select'); }, quit: () => { persist(); G.go('title'); }, again: () => { begin(createMatch({ hero: cfg.hero, level: cfg.level })); }, prefs: () => prefs(), watch: () => { const w = sim.champs().sort((a, b) => b.kills - a.kills)[0]; if (w) view.watch = w.id; },
};
const prefs = () => { document.body.classList.toggle('grande', !!cfg.grande); document.body.classList.toggle('canhoto', !!cfg.canhoto); };
const layout = () => document.body.classList.toggle('port', innerHeight > innerWidth * 1.05);
function flush() { const ev = sim.drain(), eu = G.me().id; if (ev.some((e) => e.t === 'hit' && e.u === eu && (e.by || e.src === 'armadilha'))) ferido = true; /* levou golpe: só vale o próximo comando, o resto foi pedido sem saber disso */ if (fila.length > 1 && ev.some((e) => e.t === 'hit' && e.u === eu)) fila.length = 1; return ev.length ? view.play(ev) : 0; }
/* a sobra do quadro anterior conta: sem isso, cada ação atrasa até um quadro inteiro */
const espera = (s) => { wait = s + Math.max(-0.05, Math.min(0, wait)); };
function doit(c, a) {
  if (sim.S.areas[G.me().reg] === 2 && c === 'descansar') { ui.toast(WHY.descansar); return false; } const k = sim.cmd(c, a); if (k < 0) { if (c === 'habil') { const u = G.me(), r = u.cd[a.k] - sim.S.t; ui.toast(u.level < { q: 1, w: 2, r: 4 }[a.k] ? 'Habilidade ainda não liberada.' : r > 0 ? `Recarrega em ${r} ${r === 1 ? 'turno' : 'turnos'}.` : WHY.habil); } else if (c === 'vasculhar' && sim.boxAt(G.me())) ui.toast('Mochila cheia: use ou largue algo primeiro.'); else if (WHY[c]) ui.toast(WHY[c]); else if (c === 'passo') { audio.play('bump'); view.shake = Math.max(view.shake, 0.18); if (fila.length && fila[0][0] === 'passo' && fila[0][1].d === a.d) fila = []; } espera(0.05); return false; }
  const d = flush(); if (k === 0) { espera(c === 'passo' ? Math.max(d, 0.15) : 0.11); return true; } /* passo e resposta dos outros andam juntos */ if (d < 0.1) turn(c === 'passo' ? 0.2 : 0.18); else espera(d); return true;
}
function turn(min) { if (!sim.busy() && G.me().alive) { espera(min); return; } sim.tick(); espera(Math.max(flush(), min)); }
/* viagem pedida no mapa: segue casa a casa e para ao primeiro sinal de gente */
function stepTrip() {
  const u = G.me(), S = sim.S; if (u.reg === trip || S.areas[trip] === 2 || (fuga ? ferido : u.hp < tripHp - 1 || sim.foes(u).some((v) => v.kind === 'c' || v.tgt === u.id))) { if (u.reg !== trip) ui.toast('Você parou: há perigo por perto.'); trip = -1; return; }
  tripHp = u.hp; const r = route(sim, u.reg, (i) => i === trip); if (!r) { trip = -1; return; } const d = [0, 1, 2, 3].find((k) => beside(u.reg, k) === r.first), [gx, gy] = GATE[d]; let go = d; if (u.x !== gx || u.y !== gy) { const m = regionMap(u.reg), b = sim.blocks(u.reg, u); go = toward(m, u.x, u.y, gx, gy, b); if (go < 0) go = toward(m, u.x, u.y, gx, gy); if (go < 0) { trip = -1; ui.toast('O caminho até a saída está bloqueado.'); return; } } if (u.dir !== go) { sim.cmd('virar', { d: go }); flush(); wait = 0.16; return; } if (!doit('passo', { d: 0 })) { trip = -1; ui.toast('Alguém fecha a passagem.'); }
}
/* caminhada pedida no mapa da região: um passo por turno, e para sozinha ao primeiro sinal de gente, golpe ou achado */
const ameacas = (u) => sim.foes(u).filter((v) => !v.z && (v.kind === 'c' || v.tgt === u.id || sim.gap(u, v) <= 2)).map((v) => v.id);
const achados = (u) => sim.S.boxes.filter((b) => b.reg === u.reg && (b.k === 'espolio' ? b.items.length : !b.open) && u.map && u.map[u.reg] && u.map[u.reg][b.c]).map((b) => b.id);
function startWalk(c) { const u = G.me(); if (screen !== 'hud' || !u.alive || sim.S.over) return false; if (c === u.x + u.y * GS) return false; walk = { c, reg: u.reg, gente: new Set(ameacas(u)), visto: new Set(achados(u)) }; trip = -1; fila = []; ferido = false; return true; }
function stepWalk() {
  const u = G.me(), para = (m) => { const w = walk; walk = null; if (m) ui.toast(m); else if (w.corre && ui.rumo) { const r = ui.rumo(); if (r && r.c != null && !sim.boxAt(u) && startWalk(r.c)) walk.corre = true; } };
  if (u.reg !== walk.reg) return para(); if (ferido) return para('Você parou: levou um golpe.'); if (ameacas(u).some((i) => !walk.gente.has(i))) return para('Você parou: há alguém à vista.');
  const x = walk.c % GS, y = (walk.c / GS) | 0, m = regionMap(u.reg);
  if (u.x === x && u.y === y) { const d = GATE.findIndex(([gx, gy], k) => gx === x && gy === y && m.gates[k] >= 0); if (d >= 0 && u.dir !== d) { sim.cmd('virar', { d }); flush(); } return para(); }
  if (achados(u).some((i) => !walk.visto.has(i) && sim.S.boxes.find((b) => b.id === i).c !== walk.c)) return para(walk.corre ? '' : 'Você parou: há um achado à vista.');
  let go = toward(m, u.x, u.y, x, y, sim.blocks(u.reg, u)); if (go < 0) go = toward(m, u.x, u.y, x, y); if (go < 0) return para('O caminho está bloqueado.'); if (u.dir !== go) { sim.cmd('virar', { d: go }); flush(); wait = 0.14; return; } if (!doit('passo', { d: 0 })) para();
}
function stepSerie() { const u = G.me(), p = solve(owned(u), serie); if (ferido || ameacas(u).length || p.step == null || p.raws.length) { serie = null; return; } const fim = RECIPES[p.step].out === serie; if (!doit('forjar', { ri: p.step }) || fim) serie = null; }
function begin(s) { finale = false; conhece = new Set(); fraco = new Set(); avisou = -1; document.body.classList.remove('fallen', 'win'); $('hud').style.visibility = ''; sceneReg = -1; sim = s; screen = 'hud'; endT = -1; counted = false; wait = 0.4; fila = []; segura = []; trip = -1; walk = null; serie = null; layout(); view.setMenu(false); view.setMatch(sim); ui.close(); ui.screen('hud'); audio.unlock(); audio.preparaVoz([HEROES[G.me().hero].key]); flush(); ui.event({ t: 'enter', reg: G.me().reg }, G.me()); }
function persist() { if (screen === 'hud' && sim && G.me().alive && !sim.S.over) { saved = JSON.parse(JSON.stringify(sim.S)); store.set(SAVE, saved); } }
function endIntro() { intro = 0; audio.fala(HEROES[G.me().hero].key, 'inicio', 0, true); ui.intro(null); view.fade = 1; ui.event({ t: 'enter', reg: G.me().reg }, G.me()); }
function finish() { const u = G.me(); if (!counted) { counted = true; saved = null; store.del(SAVE); const r = cfg.rec; r.games = (r.games || 0) + 1; if (u.rank === 1) r.wins = (r.wins || 0) + 1; r.best = Math.min(r.best || 99, u.rank); r.h = r.h || {}; const q = (r.h[u.hero] = r.h[u.hero] || { g: 0, w: 0, b: 99 }); q.g++; if (u.rank === 1) q.w++; q.b = Math.min(q.b, u.rank); G.saveCfg(); const c = u.rank === 1 && temCena(HEROES[u.hero].key); if (!c) audio.play(u.rank === 1 ? 'win' : 'lose'); if (u.rank === 1 && !c) setTimeout(() => audio.fala(HEROES[u.hero].key, 'vitoria', 0, true), 900); }
  if (u.rank === 1 && !finale) { finale = true; document.body.classList.add('win'); view.setMenu(true); $('hud').style.visibility = 'hidden'; if (temCena(HEROES[u.hero].key)) return G.cena(u.hero, () => ui.open('fim')); } ui.open('fim'); }

const S_me = () => sim.S.me, FLOOR_ = ['areia', 'pedra', 'grama', 'pedra', 'terra', 'grama', 'grama', 'terra', 'terra', 'pedra', 'pedra', 'grama', 'terra', 'madeira', 'areia', 'pedra'];
let sceneReg = -1;
const SW = { punho: 'swing', espada: 'swing', adaga: 'swing', lanca: 'swing', machado: 'heavy', martelo: 'heavy', arco: 'shoot', cajado: 'magic' }, BM = { raio: 'zap', pedra: 'boom', fogo: 'boom', lustre: 'boom', eclipse: 'mist', aranha: 'magic', espectro: 'magic' };
/* quem fala o quê, e quando. Roteiro em VOZES.md; sem gravação, audio.fala ignora */
const GRANDES = new Set(['ogro', 'golem', 'troll', 'wyrm']); let conhece = new Set(), fraco = new Set(), avisou = -1;
const longe = (a, me, w) => (a === me ? 0 : a.reg === w.reg ? Math.hypot(a.x - w.x, a.y - w.y) * 3.2 : 40), chave = (u) => HEROES[u.hero].key;
function fala(e, u, me, mine, vis, d, w) {
  const champ = u && u.kind === 'c', eu = chave(me), ate = (ms, n) => setTimeout(() => me.alive && audio.fala(eu, n, 0, true), ms);
  if (champ && (mine || vis)) {
    const k = chave(u); if (e.t === 'swing') audio.fala(k, 'golpe', d); else if (e.t === 'death') audio.fala(k, 'morte', d); else if (e.t === 'miss') audio.fala(k, 'esquiva', d); else if (e.t === 'cast') audio.fala(k, e.slot === 'r' && audio.tem(k, 'supremo') ? 'supremo' : 'magia', d);
    else if (e.t === 'hit' && u.alive) { const p = u.hp / sim.stats(u).maxHp; if (p > 0.5) fraco.delete(u.id); if (p < 0.3 && !fraco.has(u.id) && audio.tem(k, 'fraco')) { fraco.add(u.id); audio.fala(k, 'fraco', d); } else audio.fala(k, 'dano', d); }
    /* primeiro encontro com cada rival: fala quem joga; se ele não tem voz, fala o outro. Alguns pares têm fala própria */
    if (!mine && u.alive && me.alive && !conhece.has(u.id)) { conhece.add(u.id); const [a, b] = audio.tem(eu, 'encontro') ? [me, u] : [u, me], q = 'encontro_' + chave(b); audio.fala(chave(a), audio.tem(chave(a), q) ? q : 'encontro', a === me ? 0 : d); }
  }
  if (e.t === 'death' && u && e.by && e.by !== e.u) { const a = sim.U(e.by); if (champ && a?.kind === 'c') setTimeout(() => audio.fala(chave(a), 'abate', longe(a, me, w)), 1700); else if (a === me && GRANDES.has(u.mon) && !fraco.has('m')) { fraco.add('m'); ate(1700, 'monstro'); } }
  if (e.t === 'death' && champ && !mine && me.alive && sim.champs().length === 2) preparaCena(HEROES[me.hero].key), ate(e.by === me.id ? 6000 : 2500, 'final');
  if (e.t === 'craft' && mine && ITEMS[e.id].r >= 3) ate(900, 'lendario');
  if (e.t === 'toll' && sim.S.areas[me.reg] === 1 && avisou !== me.reg) { avisou = me.reg; ate(2200, 'nevoa'); }
}
function sound(e, u, vis) {
  if (e.u && !u) return;
  const me = G.me(), mine = u === me, w = sim.U(view.watch), d = u && !mine ? (u.reg === w.reg ? Math.hypot(u.x - w.x, u.y - w.y) * 3.2 : 40) : 0, P = (n) => audio.play(n, d);
  fala(e, u, me, mine, vis, d, w);
  switch (e.t) { case 'swing': if (e.mon) audio.play('voz', d + 4, e.mon); else P(SW[e.wt] || 'swing'); break; case 'hit': P(mine ? 'hurt' : e.crit ? 'crit' : 'hit'); if (mine && cfg.vib !== false && navigator.vibrate) { try { navigator.vibrate(20); } catch { /* sem vibração */ } } break; case 'cast': P(e.slot === 'r' ? 'ult' : BM[e.fx] || 'cast'); break; case 'aura': P('zap'); break; case 'slam': P('boom'); break; case 'stun': P('stun'); break; case 'aggro': audio.play('voz', d, u && u.mon); break; case 'wind': P('warn'); break; case 'snap': P('snap'); break; case 'enter': if (mine) audio.play('porta'); else P('dodge'); break; case 'miss': P('dodge'); break; case 'guard': P('open'); break;
    case 'act': if (mine) audio.play(e.k === 'forja' ? 'anvil' : e.k === 'busca' ? 'open' : 'tap'); break; case 'loot': if (mine) audio.play(e.items.some((i) => e.want.includes(i)) ? 'want' : 'loot'); break; case 'craft': if (mine) audio.play(ITEMS[e.id].r >= 3 ? 'legend' : 'craft'); break; case 'level': if (mine) audio.play('level'); break; case 'rank': if (mine) setTimeout(() => audio.play('level'), 1900); break; case 'dom': if (mine) audio.play('legend'); break; case 'eat': if (mine) audio.play('eat'); break; case 'toll': audio.play('toll'); break; case 'death': if (e.by === S_me() && u && (u.kind === 'c' || u.mon === 'wyrm')) audio.play('final'); else if (u && u.kind === 'm') audio.play('voz', d, u.mon); P('death'); break; case 'step': if (mine) audio.play('passo', 0, FLOOR_[me.reg]); else if (vis) audio.play('passo', d + 5, FLOOR_[u.reg]); break; case 'log': if (e.c === 'relic') audio.play('relic'); break; }
}
function tick(t) { requestAnimationFrame(tick); const dt = Math.min(0.1, (t - prev) / 1000 || 0.016); prev = t; advance(dt); }
function advance(dt) {
  if (emCena()) return; /* a placa fica livre para o vídeo */
  view.passos = !!cfg.passos; if (screen === 'title' || screen === 'select') { view.menuFrame(dt, cfg.hero, screen); audio.tick(dt, false); return; } if (screen !== 'hud') return; const S = sim.S, me = G.me(); if (finale) { view.menuFrame(dt, me.hero, 'fim'); audio.tick(dt, false); return; } if (intro > 0) { intro -= dt; view.frame(dt); ui.hud(dt); if (intro <= 0) endIntro(); return; } if (view.esperando) { view.frame(dt); ui.hud(dt); audio.tick(dt, false); return; }
  /* com comando na fila, o turno em cena corre mais depressa: quem tem pressa não espera a animação */
  const ritmo = !ui.modal && view.slowT <= 0 && me.alive ? Math.max(cfg.ritmo || 1, fila.length || walk || trip >= 0 ? 1.7 : 1) : 1; view.pressa = ritmo; dt *= ritmo; desde += dt;
  if (!ui.modal) { wait -= view.slowT > 0 ? dt * 0.3 : dt; if (wait <= 0 && !S.over) { if (!me.alive) { if (view.watch !== S.me || endT < 1.4) { sim.tick(); wait = Math.max(flush(), 0.3); if (view.watch !== S.me && !sim.U(view.watch).alive) G.watch(); } } else if (sim.busy()) turn(0.2); else if (fila.length) doit(...fila.shift()); else if (segura.length) { const h = segura[segura.length - 1].c; if (desde >= (h[0] === 'girar' ? 0.34 : 0.27)) { const ok = doit(...h); if (h[0] === 'girar') espera(0.24); else if (!ok) espera(0.3); } } else if (serie) stepSerie(); else if (trip >= 0) stepTrip(); else if (walk) stepWalk(); }
    saveT += dt; if (saveT > 5 && !sim.busy()) { saveT = 0; persist(); } if (!me.alive || S.over) { endT = Math.max(0, endT) + dt; if ((endT > 2.6 && view.watch === S.me) || (S.over && endT > 2.6 && wait < 0)) finish(); } }
  if (finale) return; { const r = sim.U(view.watch).reg; if (r !== sceneReg) { sceneReg = r; audio.scene(r); } } view.still = cfg.shake === false; document.body.classList.toggle('fallen', !me.alive && view.watch === S.me); view.frame(dt); ui.hud(dt); if (!ui.modal) ui.hints(dt); audio.tick(dt, S.final || S.t - me.fightAt < 6);
}
async function boot() {
  const bar = $('bar'), msg = $('msg'), nx = () => new Promise((r) => setTimeout(r, 0)); await nx(); await nx(); layout();
  const falha = (m, denovo) => { msg.textContent = m; if (denovo) { const b = document.createElement('button'); b.className = 'btn go'; b.textContent = 'Tentar de novo'; b.onclick = () => location.reload(); $('load').append(b); } };
  try { view = new View($('gl'), $('ov'), cfg.qual); } catch (e) { falha('Este navegador não conseguiu iniciar o 3D (WebGL 2). Tente pelo Chrome, Edge ou Safari atualizados.'); return; }
  try { await view.base((p) => { bar.style.width = `${4 + p * 76}%`; }); } catch (e) { console.warn(e); falha('A conexão caiu antes de a ilha chegar.', true); return; }
  let k = 0; const it = view.build(); for (;;) { const s = it.next(); if (s.done) break; k++; msg.textContent = s.value; bar.style.width = `${80 + k * 6}%`; await nx(); }
  try { await Promise.race([Promise.all(['500 16px "Alegreya Sans"', '700 16px "Alegreya Sans"', '800 16px "Alegreya Sans"', '600 40px "Grenze Gotisch"'].map((f) => document.fonts.load(f))), new Promise((r) => setTimeout(r, 2500))]); } catch { /* usa a fonte do sistema */ }
  { const s = document.documentElement.style, u = (n) => `url("${FOLHAS[n]}")`; s.setProperty('--icones', u('icones')); s.setProperty('--caras', u('caras')); s.setProperty('--cols', ICONES.cols); s.setProperty('--rows', ICONES.rows); }
  document.querySelectorAll('[data-i]').forEach((e) => (e.innerHTML = ic(e.dataset.i) + e.innerHTML)); audio.volume(cfg.vol); audio.vozes(cfg.vozes !== false); prefs(); ui = makeUI(G); ui.init(); makeInput(G); view.onEvent = (e, u, vis) => { sound(e, u, vis); ui.event(e, u); };
  addEventListener('resize', () => { layout(); view.resize(); }); document.addEventListener('visibilitychange', () => { audio.suspend(document.hidden); if (document.hidden) persist(); }); addEventListener('pagehide', persist); addEventListener('pointerdown', () => audio.unlock(), { capture: true });
  $('gl').addEventListener('webglcontextlost', (e) => { e.preventDefault(); persist(); location.reload(); }); G.go('title'); $('load').style.opacity = 0; setTimeout(() => $('load').remove(), 600);
  view.quer([HEROES[cfg.hero].key]); view.queroTudo();
  if (q.has('teste')) { Object.assign(window, { G, advance, begin, createMatch, resumeMatch, regionMap, toward, aberto: 1 }); /* nos testes, ok só com a ilha inteira carregada */ while (view.vindo || view.espera.length || !view.tem('opera')) await new Promise((r) => setTimeout(r, 60)); window.ok = 1; } else requestAnimationFrame(tick);
}
boot();
