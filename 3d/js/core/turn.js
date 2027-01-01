/* A partida, em turnos. Não conhece tela nem som: recebe ações, avança com tick() e publica eventos.
   O estado S é JSON puro: dá para salvar e retomar.
   Regras inspiradas no Black Survival: dez campeões, a ilha dividida em regiões, cada ação custa tempo e vigor,
   vasculhar sorteia por etapas (armadilha, alguém escondido, item, experiência), posturas, ferimentos e regiões
   que se fecham a cada sino. Quem age é o turno: enquanto o jogador pensa, ninguém se move. */
import { ITEMS, RECIPES, SLOTS, INV_CAP, AREAS, MONS, TIPOS, ALFA } from './data.js';
import { HEROES, TW, WS, HPX, FORCA, MIRA, SOBE, RECARGA_S, rankDe, pontos } from './moves.js';
import { GS, DX, DY, GATE, at, regionMap, beside, neighbors, pass, sight, flood, usaMapas } from './maps.js';
import { rngOf, shuffled, clamp } from './util.js';
import { goals, owned, canCraft, slotOf, valor } from './planner.js';
import { think, creature } from './foes.js';

export const R_ = { first: 60, gap: 42, waves: [2, 2, 2, 2, 2, 2, 1, 1, 1], travelV: 5, travelT: 2, searchV: 3, forge: 2, relic: 3, sight: 6 };
export const STACK = (id) => (ITEMS[id].t === 'arma' || ITEMS[id].t === 'armadura' ? 1 : 3);
export const UNLOCK = { q: 1, w: 2, r: 4 };
export const LEVELS = { facil: { dmg: 0.5, wit: 0.35 }, normal: { dmg: 0.76, wit: 0.65 }, dificil: { dmg: 1, wit: 0.95 } };
export const STANCE = { base: { n: 'Atento', d: 'Sem vantagem nem desvantagem.' }, ofensiva: { n: 'Ofensivo', d: '+15% de dano causado e recebido.' }, furtiva: { n: 'Furtivo', d: 'Só é visto de perto; o primeiro golpe causa +40%. Cada passo gasta 1 de vigor.' } };
export const WOUND = { cabeca: 'Cabeça ferida: erra mais', braco: 'Braço ferido: −20% de ataque', tronco: 'Tronco ferido: cura pela metade', perna: 'Perna ferida: gasta mais vigor' };
export const xpNeed = (lv) => 40 + lv * 24;

import { abilityOf, meus, pendente } from './dons.js'; export { abilityOf };

export function createMatch({ hero = 0, level = 'normal', seed = (Math.random() * 2 ** 31) | 0, allBots = false } = {}) {
  const S = { ver: 5, seed, rs: seed, t: 0, level, nextId: 1, units: {}, champs: [], boxes: [], traps: [], zones: [], floor: [], done: {}, areas: new Array(16).fill(0), order: [], wave: 0, tollAt: R_.first, final: false, relic: null, me: 0, over: false, winner: 0 };
  S.mapa = seed | 0; usaMapas(S.mapa); const R = rngOf(S);
  /* ordem da névoa: nunca parte em duas a parte habitável */
  let left = AREAS.map((_, i) => i);
  while (left.length > 1) { const ok = left.filter((i) => { const rest = left.filter((j) => j !== i), seen = new Set([rest[0]]), st = [rest[0]]; while (st.length) for (const n of neighbors(st.pop())) if (rest.includes(n) && !seen.has(n)) { seen.add(n); st.push(n); } return seen.size === rest.length; }), i = ok[Math.floor(R() * ok.length)]; S.order.push(i); left = left.filter((j) => j !== i); }
  S.order.push(left[0]);
  /* estoque finito: parte nos recipientes, parte solta pelo chão */
  AREAS.forEach((a, i) => { let pool = []; for (const [id, q] of a.loot) { const n = Math.floor(q * 1.3 + R()); for (let k = 0; k < n; k++) pool.push(id); } pool = shuffled(pool, R); const m = regionMap(i), bx = m.boxes.map((b) => ({ id: S.nextId++, k: b.k, reg: i, c: b.c, d: b.d, items: [], open: false })), nf = Math.floor(pool.length * 0.32); S.floor.push(pool.slice(0, nf)); pool.slice(nf).forEach((id, k) => bx[k % bx.length].items.push(id)); S.boxes.push(...bx); });
  const sim = makeSim(S), starts = shuffled(AREAS.map((_, i) => i).filter((i) => i !== 15 && !S.order.slice(0, R_.waves[0]).includes(i)), R), hs = [hero, ...shuffled(HEROES.map((_, i) => i).filter((i) => i !== hero), R)];
  hs.forEach((h, k) => { const u = sim.addChamp(h, k === 0 && !allBots, starts[k]); if (k === 0) S.me = u.id; });
  for (let i = 0; i < 16; i++) { if (i === 15) { sim.addMon('wyrm', 15); sim.addMon('troll', 15); } else for (let k = 0; k < 2; k++) sim.addMon(AREAS[i].mons[k % AREAS[i].mons.length], i); }
  /* ninguém começa armado, mas o recipiente mais perto de cada campeão tem uma arma comum de tipo sorteado: serve até achar a certa */
  const comuns = Object.values(TIPOS).map((q) => q[0]); for (const u of sim.champs()) { const m = regionMap(u.reg), D = flood(m, u.x, u.y), b = S.boxes.filter((q) => q.reg === u.reg && D[q.c] >= 0).sort((p, q) => D[p.c] - D[q.c])[0]; if (b) b.items.unshift(comuns[Math.floor(R() * comuns.length)]); }
  sim.condemn(); if (!allBots) sim.explore(sim.me()); return sim;
}
export const resumeMatch = (S) => { if (S.ver < 5) { for (const id of S.champs) Object.assign(S.units[id], { mastery: {}, mxp: {} }); S.ver = 5; } /* partidas de antes dos dons */ for (const id of S.champs) S.units[id].dons ||= [];
  /* e de quando os corredores eram fixos: os recipientes vão para os lugares do labirinto novo */
  if (S.mapa == null) { S.mapa = S.seed | 0; usaMapas(S.mapa); AREAS.forEach((_, i) => { const m = regionMap(i); S.boxes.filter((b) => b.reg === i && b.k !== 'espolio' && b.k !== 'reliquia').forEach((b, k) => { const q = m.boxes[k]; if (q) { b.c = q.c; b.d = q.d; } }); }); }
  usaMapas(S.mapa); return makeSim(S); };

function makeSim(S) {
  const R = rngOf(S), rnd = (a, b) => a + R() * (b - a), lv = LEVELS[S.level] || LEVELS.normal; let ev = [];
  const emit = (t, d) => ev.push({ t, ...d }), log = (to, m, c = '') => emit('log', { to, m, c }), U = (id) => S.units[id], all = () => Object.values(S.units), champs = () => S.champs.map(U).filter((u) => u.alive), me = () => U(S.me);
  const has = (u, p) => u.kind === 'c' && HEROES[u.hero].passive === p, on = (u, b) => !!u.fx[b] && u.fx[b].until > S.t;
  const here = (reg) => all().filter((u) => u.alive && u.reg === reg), unitAt = (reg, x, y) => { for (const id in S.units) { const u = S.units[id]; if (u.alive && u.reg === reg && u.x === x && u.y === y) return u; } return null; };
  const blocks = (reg, but) => { const s = new Set(); for (const id in S.units) { const u = S.units[id]; if (u.alive && u.reg === reg && u !== but) s.add(at(u.x, u.y)); } return s; };
  const wound = (u, w) => u.kind === 'c' && u.wounds.includes(w);

  /* ---------- criação ---------- */
  const base = (reg, x, y) => ({ id: S.nextId++, reg, x, y, dir: Math.floor(R() * 4), alive: true, hp: 1, fx: {}, free: 0, v: 1, hurtAt: -99, fightAt: -99, seenAt: -99, act: null });
  const freeCell = (reg, far = 0) => { const m = regionMap(reg), bl = blocks(reg), c = shuffled(m.cells, R).filter((q) => !bl.has(q)); if (!far) return c[0]; const h = here(reg).filter((u) => u.kind === 'c'); return c.find((q) => h.every((u) => Math.abs(u.x - (q % GS)) + Math.abs(u.y - ((q / GS) | 0)) >= far)) ?? c[0]; };
  function addChamp(hero, human, reg) {
    const h = HEROES[hero], c = freeCell(reg, 4), u = { ...base(reg, c % GS, (c / GS) | 0), kind: 'c', hero, human, name: h.s, level: 1, xp: 0, vigor: 100, kills: 0, beasts: 0, mastery: {}, mxp: {}, dons: [], inv: [{ id: 'pao', n: 2 }, { id: 'cantil', n: 1 }], equip: { arma: null, cabeca: null, corpo: null, maos: null, pes: null, amuleto: null }, cd: { q: 0, w: 0, r: 0 }, combo: 0, opened: {}, stance: 'base', wounds: [], pin: null, memo: {}, dealt: 0, rank: 0, seen: { [reg]: 1 }, miss: 0, ai: human ? null : { aggr: rnd(0.85, 1.25), dest: -1, tgt: 0, peace: 0, box: 0, lost: {} } };
    const m = regionMap(reg), d = [0, 1, 2, 3].filter((q) => Array.isArray(pass(m, u.x, u.y, q))); if (d.length) u.dir = d[Math.floor(R() * d.length)];
    u.hp = stats(u).maxHp; S.units[u.id] = u; S.champs.push(u.id); return u;
  }
  /* antes do primeiro sino, as duas mais fortes das regiões comuns dormem até levar um golpe. Dormem onde não fecham passagem nem cobrem recipiente */
  const SLEEP = { golem: 1, troll: 1 };
  function nook(reg) {
    const m = regionMap(reg), shut = new Set(here(reg).filter((u) => u.z).map((u) => at(u.x, u.y))), taken = new Set([...GATE.map(([x, y]) => at(x, y)), ...m.boxes.map((b) => b.c), ...blocks(reg)]), ch = here(reg).filter((u) => u.kind === 'c');
    const whole = (c) => { const no = new Set([...shut, c]), a = m.cells.find((q) => !no.has(q)), v = new Set([a]), st = [a]; while (st.length) { const q = st.pop(); for (let d = 0; d < 4; d++) { const n = pass(m, q % GS, (q / GS) | 0, d); if (!Array.isArray(n)) continue; const k = at(...n); if (!no.has(k) && !v.has(k)) { v.add(k); st.push(k); } } } return v.size === m.cells.length - no.size; };
    return shuffled(m.cells, R).find((c) => !taken.has(c) && ch.every((u) => Math.abs(u.x - (c % GS)) + Math.abs(u.y - ((c / GS) | 0)) >= 4) && whole(c)) ?? null;
  }
  function addMon(mon, reg, elite = false) { const nap = SLEEP[mon] && S.wave === 0 ? nook(reg) : null, M = MONS[mon], g = 1 + (S.t / 100) * 0.14, c = nap ?? freeCell(reg, 4); if (c == null) return null; const u = { ...base(reg, c % GS, (c / GS) | 0), kind: 'm', mon, elite, name: M.n, maxHp: Math.round(M.hp * 1.5 * g * (elite ? 1.5 : 1)), atk: M.atk * (0.85 + 0.15 * g) * (elite ? 1.15 : 1), def: M.def, tgt: 0, wind: 0, n: 0, lost: 0 }; if (nap != null) u.z = 1; u.hp = u.maxHp; S.units[u.id] = u; return u; }

  /* ---------- atributos ---------- */
  const cache = new WeakMap();
  function stats(u) {
    if (u.kind === 'm') return { atk: u.atk, def: u.def, maxHp: u.maxHp, crit: 0.05, k: { rng: 1, m: 1 }, spd: MONS[u.mon].spd, vis: 5, thorns: 0, block: 0, stun: 0, leech: 0, haste: 0 };
    let c = cache.get(u); const key = u.v + '|' + u.stance + u.wounds.length; if (c && c.key === key) return c;
    const h = HEROES[u.hero], w = u.equip.arma ? ITEMS[u.equip.arma] : null, k = w ? TW[w.wt] : TW.punho, f = { sangra: 0, vis: 0, passo: false, crit: 0, haste: 0, block: 0, stun: 0, thorns: 0, regen: 0, mist: 0, leech: 0, stride: false }; let armor = 0, hpB = 0, spd = h.spd, pieces = 0;
    for (const s of SLOTS) { if (!u.equip[s]) continue; const it = ITEMS[u.equip[s]]; if (s !== 'arma') { pieces++; armor += it.def || 0; hpB += it.hp || 0; spd += it.spd || 0; } for (const q in f) if (it[q]) f[q] = q === 'stride' || q === 'passo' ? true : f[q] + it[q]; }
    let cdx = 1, defx = 0; for (const { st } of meus(u)) if (st) { for (const q in st) if (q in f) f[q] += st[q]; hpB += st.hp || 0; defx += st.def || 0; cdx *= st.cd || 1; }
    if (h.passive === 'ferreiro') armor = Math.round(armor * 1.25); const wt = w ? w.wt : 'punho', rk = rankDe(u, wt);
    c = { key, ...f, armor, pieces, full: pieces === 5, wt, rk, k, spd, atk: Math.round((h.atk + u.level * 2 + (w ? w.atk : 0)) * FORCA[rk] * (wound(u, 'braco') ? 0.8 : 1)), def: h.def + u.level + armor + defx, maxHp: Math.round((h.hp + (u.level - 1) * 10 + hpB) * HPX), crit: 0.06 + f.crit + (k.crit || 0) + MIRA[rk] + (h.passive === 'precisao' ? 0.1 : 0), skillDmg: k.skillDmg || 1, skillCd: (k.skillCd || 1) * (h.passive === 'arcano' ? 0.8 : 1) * cdx, vis: R_.sight + f.vis + (h.passive === 'precisao' ? 1 : 0) };
    cache.set(u, c); return c;
  }
  const touch = (u) => { u.v++; u.hp = Math.min(u.hp, stats(u).maxHp); };
  function heal(u, v, show = true) { if (wound(u, 'tronco')) v *= 0.5; const b = u.hp; u.hp = Math.min(stats(u).maxHp, u.hp + v); if (show && u.hp - b >= 1) emit('heal', { u: u.id, v: Math.round(u.hp - b) }); return u.hp - b; }
  function gainXp(u, x) { if (u.kind !== 'c' || !u.alive) return; u.xp += x; while (u.xp >= xpNeed(u.level) && u.level < 15) { u.xp -= xpNeed(u.level); u.level++; u.v++; heal(u, stats(u).maxHp * 0.15, false); emit('level', { u: u.id, lv: u.level }); if (!u.human && pendente(u) >= 0) escolhe(u, R() < 0.5 ? 0 : 1); } }
  function escolhe(u, i) { if (pendente(u) < 0 || (i !== 0 && i !== 1)) return -1; const b = stats(u).maxHp; u.dons.push(i); u.v++; u.hp += Math.max(0, stats(u).maxHp - b); emit('dom', { u: u.id, n: meus(u).pop().n }); return 0; }
  /* gasta vigor; o que falta sai da vida, em dobro */
  function spend(u, v) { if (u.kind !== 'c') return; if (wound(u, 'perna')) v = Math.round(v * 1.5); const lack = Math.max(0, v - u.vigor); u.vigor = Math.max(0, u.vigor - v); if (lack > 0) { const d = Math.min(u.hp - 1, lack * 2); if (d > 0) { u.hp -= d; emit('hit', { u: u.id, by: 0, d: Math.round(d), src: 'exausto' }); } } }

  /* ---------- visão ---------- */
  function sees(a, b) { if (a.reg !== b.reg || !b.alive) return false; const d = Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)); if (b.kind === 'c' && b.stance === 'furtiva' && S.t - b.seenAt > 2 && d > 2) return false; return sight(regionMap(a.reg), a.x, a.y, b.x, b.y, stats(a).vis); }
  const foes = (u) => here(u.reg).filter((v) => v !== u && (u.kind === 'c' || v.kind === 'c') && sees(u, v));
  const front = (u, v) => { const dx = v.x - u.x, dy = v.y - u.y, f = dx * DX[u.dir] + dy * DY[u.dir], s = Math.abs(dx * DY[u.dir] - dy * DX[u.dir]); return f > 0 && s <= f; };
  const dirTo = (u, v) => { const dx = v.x - u.x, dy = v.y - u.y; return Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 1 : 3) : dy > 0 ? 2 : 0; };
  /* alcança com a arma? */
  function reach(u, v, k = stats(u).k) { if (u.reg !== v.reg) return false; const dx = Math.abs(u.x - v.x), dy = Math.abs(u.y - v.y), m = regionMap(u.reg); if (k.rng === 1 || k.line) { if (dx && dy) return false; if (dx + dy > k.rng) return false; } else if (Math.max(dx, dy) > k.rng) return false; return sight(m, u.x, u.y, v.x, v.y, 9); }
  const gap = (a, b) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
  const nearest = (u, l) => l.sort((a, b) => gap(u, a) - gap(u, b) || a.hp - b.hp)[0] || null;
  /* alvo do golpe básico do jogador: o mais próximo à frente */
  const awake = (u, l) => nearest(u, l.filter((v) => !v.z)) || nearest(u, l); // quem dorme só é alvo se não houver outro
  const aim = (u) => awake(u, foes(u).filter((v) => front(u, v) && reach(u, v)));

  /* ---------- dano ---------- */
  /* quanto um golpe tira, sem sorteio: serve ao golpe de verdade e à previsão na tela */
  function damage(def, raw, att, o = {}) {
    const sd = stats(def), sa = att ? stats(att) : null; let d = raw; if (!o.fixed) d *= 100 / (100 + sd.def * 1.7 * (1 - ((sa && sa.k.pierce) || 0)));
    if (o.crit) d *= 1.5; if (on(def, 'escudo')) d *= 1 - def.fx.escudo.v; if (has(def, 'baluarte')) d *= 0.93; if (sd.full) d *= 0.9; if (def.stance === 'ofensiva') d *= 1.15; if (def.guard > S.t && !o.fixed) d *= 0.42; else if (sd.block && att) d *= 1 - sd.block * 0.6;
    if (att && att.kind === 'c' && !att.human && def.human) d *= lv.dmg; if (att && att.kind === 'm' && def.human) d *= 0.55 + lv.dmg * 0.4;
    return Math.max(1, Math.round(d));
  }
  function hurt(def, raw, att, o = {}) {
    if (!def.alive || S.over) return 0; if (on(def, 'intocavel') && o.src !== 'nevoa') { emit('miss', { u: def.id }); return 0; }
    const sd = stats(def), sa = att ? stats(att) : null, g = def.guard > S.t && !o.fixed, d = damage(def, raw, att, o); def.hp -= d; def.hurtAt = S.t; if (o.src !== 'nevoa') def.fightAt = S.t; def.seenAt = S.t; if (def.act) { def.act = null; def.free = Math.min(def.free, S.t + 1); emit('broke', { u: def.id }); }
    /* rel: de que lado veio, visto por quem apanha (0 frente, 1 direita, 2 costas, 3 esquerda), antes de ele se virar */
    emit('hit', { u: def.id, by: att ? att.id : 0, d, crit: !!o.crit, guard: g, src: o.src || 'arma', rel: att && att.reg === def.reg && (att.x !== def.x || att.y !== def.y) ? (dirTo(def, att) - def.dir + 4) % 4 : 0 });
    if (att) { def.lastBy = att.id; att.fightAt = att.seenAt = S.t; if (att.kind === 'c') { att.dealt += d; const l = sa.leech + (has(att, 'vampirismo') ? 0.08 : 0) + (on(att, 'fera') ? 0.18 : 0) + (o.drain || 0); if (l && o.src !== 'sangue') heal(att, d * l, l > 0.3); } if (sd.thorns && !o.fixed && gap(att, def) <= 1 && att.hp > 2) { const t = Math.min(att.hp - 1, Math.max(1, Math.round(d * sd.thorns))); att.hp -= t; emit('hit', { u: att.id, by: def.id, d: t, src: 'espinho' }); } if (def.kind === 'm') { def.tgt = att.id; def.lost = 0; } }
    if (def.hp > 0) {
      if (o.stun && !(g && R() < 0.7) && !(def.kind === 'm' && (def.mon === 'wyrm'))) { const n = R() < sd.stun ? 0 : o.stun; if (n && !(S.t < (def.noStun || 0))) { def.free = Math.max(def.free, S.t + 1) + n; def.wind = 0; def.noStun = S.t + n + 3; emit('stun', { u: def.id, n, fx: o.fx }); } }
      if (o.slow) def.fx.slow = { until: S.t + o.slow + 1 }; if (o.bleed) def.fx.bleed = { until: S.t + o.bleed + 1, d: Math.max(3, Math.round(raw * 0.13)), by: att ? att.id : 0 };
      if (att && def.kind === 'c' && !o.fixed && def.wounds.length < 2 && R() < 0.035) { const w = Object.keys(WOUND).filter((q) => !def.wounds.includes(q)), q = w[Math.floor(R() * w.length)]; def.wounds.push(q); if (def.human) log(def.id, WOUND[q] + '.', 'warn'); }
      if (def.human && att && att.reg === def.reg && !foes(def).some((v) => front(def, v) && gap(def, v) <= 1)) { def.dir = dirTo(def, att); emit('face', { u: def.id }); }
    } else kill(def, att, o.src);
    return d;
  }
  function kill(u, att, src) {
    u.alive = false; u.hp = 0; u.diedAt = S.t; u.act = null; const by = src === 'nevoa' ? 'da névoa' : att ? (att.kind === 'c' ? HEROES[att.hero].de : `de ${att.name}`) : 'dos próprios ferimentos'; emit('death', { u: u.id, reg: u.reg, by: att ? att.id : 0 });
    if (u.kind === 'c') {
      u.rank = champs().length + 1; u.by = by; const items = []; for (const s of u.inv) for (let i = 0; i < s.n; i++) items.push(s.id); for (const s of SLOTS) if (u.equip[s]) items.push(u.equip[s]); drop(u, items, u.name); log(0, `${u.name} caiu diante ${by}. Restam ${champs().length}.`, 'kill');
      if (att && att.kind === 'c') { att.kills++; gainXp(att, 60 + u.level * 12); }
    } else if (att && att.kind === 'c') { att.beasts++; gainXp(att, MONS[u.mon].xp * (u.elite ? 1.5 : 1) * (has(att, 'rastreador') ? 1.5 : 1)); const M = MONS[u.mon], n = u.mon === 'wyrm' ? 4 : u.elite ? 3 : 1 + (R() < 0.5 ? 1 : 0), it = []; for (let i = 0; i < n; i++) it.push(wpick(M.drops)); if (M.certo) it[0] = M.certo; if ((M.raro || u.elite) && u.mon !== 'wyrm' && R() < (M.raro ? M.raro[1] : 0) + (u.elite ? ALFA : 0)) { const r = M.raro ? M.raro[0] : R() < 0.5 ? 'estelar' : 'escama'; it.push(r); log(att.id, `${u.name}${u.elite ? ' alfa' : ''} deixou ${ITEMS[r].n}.`, 'relic'); } if (u.mon === 'wyrm') { it[0] = 'escama'; it[1] = 'estelar'; log(0, `${att.name} derrotou a Serpe do Abismo.`, 'relic'); } drop(u, it, u.name); }
    if (att && att.kind === 'c' && att !== u) domina(att, u);
    check();
  }
  const wpick = (p) => { let t = 0; for (const e of p) t += e[1]; let r = R() * t; for (const e of p) { r -= e[1]; if (r <= 0) return e[0]; } return p[0][0]; };
  function drop(u, items, from) { if (!items.length) return; const c = at(u.x, u.y), o = S.boxes.find((b) => b.k === 'espolio' && b.reg === u.reg && b.c === c); if (o) o.items.push(...items); else S.boxes.push({ id: S.nextId++, k: 'espolio', reg: u.reg, c, d: 0, items, open: false, from }); emit('box', { reg: u.reg }); }
  function check() { if (S.over) return; const c = champs(); if (c.length <= 1) { S.over = true; if (c[0]) { c[0].rank = 1; S.winner = c[0].id; log(0, `${c[0].name} é o último de pé.`, 'sys'); } emit('over', {}); } }

  /* ---------- golpes ---------- */
  const chance = (u, v) => (v.free > S.t + 1 && v.act ? 1 : clamp(0.86 + (has(u, 'precisao') ? 0.1 : 0) + (stats(u).spd - stats(v).spd) * 0.012 - (wound(u, 'cabeca') ? 0.2 : 0), 0.5, 1));
  const boost = (u, stealth) => (stealth ? 1.4 : 1) * (u.stance === 'ofensiva' ? 1.15 : 1) * (on(u, 'fera') ? 1.25 : 1) * (has(u, 'furia') && u.hp < stats(u).maxHp * 0.5 ? 1.25 : 1);
  /* previsão do golpe básico de u em v, sem gastar sorteio: dano de uma ação (sem crítico), chance, se alcança */
  function forecast(u, v) {
    const a = stats(u), k = a.k, d = gap(u, v), back = !front(v, u) && d <= 2, stealth = u.kind === 'c' && u.stance === 'furtiva' && S.t - u.seenAt > 2; let m = k.m;
    if (k.near && d <= 1) m *= k.near; if (k.tip && d === 2) m *= k.tip; if (k.opener && !(u.opened && u.opened[v.id])) m *= k.opener;
    return { d: damage(v, a.atk * m * boost(u, stealth), u, { crit: !!(k.back && back) }) * (k.hits || 1), p: stealth ? 1 : chance(u, v), reach: reach(u, v) };
  }
  function strike(u, v, m, o = {}) { ruido(u, v);
    const a = stats(u), back = !(front(v, u)) && gap(u, v) <= 2, stealth = u.kind === 'c' && u.stance === 'furtiva' && S.t - u.seenAt > 2;
    const hit = o.sure || stealth ? 1 : chance(u, v);
    if (R() > hit) { emit('miss', { u: v.id, by: u.id }); v.fightAt = u.fightAt = S.t; if (v.kind === 'm' && !v.tgt) v.tgt = u.id; if (v.human) v.dir = foes(v).some((q) => front(v, q)) ? v.dir : dirTo(v, u); return 0; }
    const raw = a.atk * m * rnd(0.9, 1.1) * boost(u, stealth);
    const crit = o.crit || (a.k.back && back && !o.skill) || R() < a.crit, d = hurt(v, raw, u, { ...o, crit });
    if (d && v.guard > S.t && v.alive && u.alive && gap(u, v) <= 1 && !o.skill && u.reg === v.reg) { const sw = stats(v).wt === 'espada'; emit('swing', { u: v.id, tg: u.id, wt: stats(v).wt, parry: true }); hurt(u, stats(v).atk * (sw ? 0.85 : 0.6), v, { src: 'aparo' }); }
    return d;
  }
  function attack(u, v) {
    if (!v || !v.alive || !reach(u, v)) return -1; const a = stats(u), k = a.k, d = gap(u, v); u.dir = dirTo(u, v); emit('swing', { u: u.id, tg: v.id, wt: a.wt, mon: u.mon }); let m = k.m; const o = {};
    if (k.near && d <= 1) m *= k.near; if (k.tip && d === 2) m *= k.tip; if (k.opener && !u.opened[v.id]) { m *= k.opener; u.opened[v.id] = 1; } u.combo = (u.combo || 0) + 1; if (k.stun3 && u.combo % 3 === 0) o.stun = 1;
    let hits = k.hits || 1; if (a.haste && R() < a.haste) hits++; for (let i = 0; i < hits && v.alive && u.alive; i++) strike(u, v, m, i ? {} : { ...o, bleed: a.sangra && R() < a.sangra ? 3 : 0 });
    if (k.sweep) for (const q of foes(u)) if (q !== v && u.alive && gap(u, q) <= 1) strike(u, q, m * k.sweep); return 1;
  }
  /* abate com a arma na mão aproxima do rank seguinte; o que sobra passa adiante */
  function domina(u, v) { const wt = stats(u).wt; if (wt === 'punho' || !u.alive) return; u.mxp[wt] = (u.mxp[wt] || 0) + pontos(v); let k; while ((k = rankDe(u, wt)) < 4 && u.mxp[wt] >= SOBE[k]) { u.mxp[wt] -= SOBE[k]; u.mastery[wt] = (u.mastery[wt] || 0) + 1; u.v++; emit('rank', { u: u.id, wt, rk: k + 1 }); } }
  const lane = (u, r) => { const o = [], m = regionMap(u.reg); let x = u.x, y = u.y; for (let i = 0; i < r; i++) { const n = pass(m, x, y, u.dir); if (!Array.isArray(n)) break; [x, y] = n; o.push(n); } return o; };
  /* casas atingidas por uma habilidade, dado o alvo (se houver) */
  function shape(u, ab, tg) { if (ab.at === 'eu') return []; const f = foes(u); if (ab.at === 'volta') return f.filter((v) => gap(u, v) <= ab.r); if (ab.at === 'leque') return f.filter((v) => front(u, v) && gap(u, v) <= ab.r); if (ab.at === 'linha') { const l = lane(u, ab.r); return f.filter((v) => l.some(([x, y]) => x === v.x && y === v.y)); } if (ab.at === 'area') return tg ? here(u.reg).filter((v) => v !== u && (u.kind === 'c' || v.kind === 'c') && gap(v, tg) <= 1 && sight(regionMap(u.reg), tg.x, tg.y, v.x, v.y, 3)) : []; return tg ? [tg] : []; }
  const needs = (ab) => ab.at === 'alvo' || ab.at === 'area';
  function target(u, ab) { return awake(u, foes(u).filter((v) => front(u, v) && gap(u, v) <= ab.r && (!ab.dash || landing(u, v)))); }
  function landing(u, v) { if (gap(u, v) <= 1 && reach(u, v, { rng: 1 })) return [u.x, u.y]; const m = regionMap(u.reg), bl = blocks(u.reg); let best = null, bs = 99; for (let d = 0; d < 4; d++) { const n = pass(m, v.x, v.y, d); if (!Array.isArray(n) || bl.has(at(...n))) continue; const q = Math.abs(n[0] - u.x) + Math.abs(n[1] - u.y); if (q < bs) { bs = q; best = n; } } return best; }
  function castable(u, k) { const ab = abilityOf(u, k); return !!ab && u.level >= UNLOCK[k] && u.cd[k] <= S.t; }
  function cast(u, k, tg) {
    if (!castable(u, k)) return -1; const ab = abilityOf(u, k); if (needs(ab)) { tg = tg || target(u, ab); if (!tg && !ab.solo) return -1; } if (tg) u.dir = dirTo(u, tg);
    const a = stats(u), list = shape(u, ab, tg); u.cd[k] = S.t + Math.max(2, Math.round(ab.cd * a.skillCd * (k === 'w' && a.rk === 4 ? RECARGA_S : 1))); u.cdm = u.cdm || {}; u.cdm[k] = u.cd[k] - S.t; spend(u, ab.vg); u.seenAt = S.t;
    const p0 = [u.x, u.y]; if (ab.dash && tg) { const l = landing(u, tg); if (l) { u.x = l[0]; u.y = l[1]; u.dir = dirTo(u, tg); } }
    if (ab.through) { const bl = blocks(u.reg, u), l = lane(u, ab.r).filter((c) => !bl.has(at(...c))); if (l.length) [u.x, u.y] = l[l.length - 1]; }
    emit('cast', { u: u.id, slot: k, fx: ab.fx, at: ab.at, r: ab.r || 0, tg: tg ? tg.id : 0, x: tg ? tg.x : u.x, y: tg ? tg.y : u.y, x0: p0[0], y0: p0[1], ids: list.map((v) => v.id), dir: u.dir });
    if (ab.heal) heal(u, a.maxHp * ab.heal); if (ab.buff) { u.fx[ab.buff[0]] = { until: S.t + ab.buff[1] + 1, v: ab.buff[2] || 0 }; emit('buff', { u: u.id, id: ab.buff[0] }); }
    if (ab.aura) u.fx.aura = { until: S.t + ab.aura.dur + 1, r: ab.aura.r, m: ab.aura.m, fx: ab.fx }; if (ab.zone) S.zones.push({ id: S.nextId++, reg: u.reg, x: tg.x, y: tg.y, r: 1, until: S.t + ab.zone.dur + 1, m: ab.zone.m, slow: ab.zone.slow, by: u.id, fx: ab.fx });
    if (ab.m) for (const v of list) { const d = strike(u, v, ab.m * a.skillDmg, { skill: true, sure: R() < 0.5 || ab.sure, crit: ab.sure, stun: ab.stun, slow: ab.slow, bleed: ab.bleed, drain: ab.drain, fx: ab.fx }); if (d && v.alive && !(v.kind === 'm' && MONS[v.mon].spd <= 3)) { if (ab.push) shove(v, u.dir, ab.push); if (ab.pull) yank(v, u); } }
    return 1;
  }
  function shove(v, d, n) { const m = regionMap(v.reg); for (let i = 0; i < n; i++) { const c = pass(m, v.x, v.y, d); if (!Array.isArray(c) || unitAt(v.reg, ...c)) break; v.x = c[0]; v.y = c[1]; } emit('slide', { u: v.id }); trap(v); }
  function yank(v, u) { const c = landing(v, u); if (c && gap(u, v) > 1) { v.x = c[0]; v.y = c[1]; emit('slide', { u: v.id }); } }

  /* luta de campeões na região vizinha: o jogador ouve de que lado vem, sem saber quem é */
  function ruido(u, v) { const p = me(); if (!p || !p.human || !p.alive || u.kind !== 'c' || v.kind !== 'c' || u.reg === p.reg || S.t < (S.som || 0)) return; const d = [0, 1, 2, 3].find((q) => beside(p.reg, q) === u.reg); if (d == null) return; S.som = S.t + 14; log(p.id, `Barulho de luta ${['ao norte', 'a leste', 'ao sul', 'a oeste'][d]}: ${AREAS[u.reg].n}.`, 'sys'); }

  /* ---------- andar ---------- */
  /* sem ninguém acordado à vista, a passada é larga: duas casas valem um turno. A primeira sai de graça (larga), a segunda paga */
  const larga = (u) => { if (u.kind !== 'c' || u.meio || u.stance === 'furtiva' || on(u, 'slow') || S.areas[u.reg] === 2 || foes(u).some((v) => !v.z && !(stats(u).passo && gap(u, v) > 3))) { u.meio = 0; return false; } u.meio = 1; return true; };
  function step(u, d) {
    const m = regionMap(u.reg), n = pass(m, u.x, u.y, d); if (n == null) return -1; if (n === 'porta') return travel(u, d); if (unitAt(u.reg, n[0], n[1])) return -1;
    const ox = u.x, oy = u.y; u.x = n[0]; u.y = n[1]; if (!u.human) u.dir = d; u.moved = S.t; if (u.kind === 'c') { if (u.stance === 'furtiva') spend(u, 1); else if (wound(u, 'perna')) spend(u, 1); } emit('step', { u: u.id, x: ox, y: oy });
    /* dar as costas a quem está encostado tem risco */
    if (u.kind === 'c') for (const q of here(u.reg)) { if (q === u || q.free > S.t + 1 || (q.kind === 'c' ? !((q.ai && q.ai.tgt === u.id) || (q.human && front(q, { x: ox, y: oy }))) : q.tgt !== u.id)) continue; if (Math.abs(q.x - ox) + Math.abs(q.y - oy) !== 1 || m.wall(ox, oy, dirTo({ x: ox, y: oy }, q)) || gap(q, u) <= 1) continue; if (stats(q).k.rng > 2 || R() > clamp(0.4 + (stats(q).spd - stats(u).spd) * 0.04, 0.12, 0.75)) continue; emit('swing', { u: q.id, tg: u.id, wt: stats(q).wt, mon: q.mon, free: true }); strike(q, u, 0.6); if (!u.alive) return 1; }
    trap(u); if (u.alive && larga(u)) u.solto = S.t; return on(u, 'slow') ? 2 : 1;
  }
  function trap(u) { const i = S.traps.findIndex((t) => t.reg === u.reg && t.c === at(u.x, u.y) && t.by !== u.id); if (i < 0) return; const t = S.traps[i], it = ITEMS[t.id]; S.traps.splice(i, 1); emit('snap', { u: u.id, reg: u.reg }); const by = U(t.by); if (u.kind === 'c') log(u.id, 'Você pisou numa armadilha.', 'warn'); hurt(u, it.dmg * HPX * 0.8, by && by.alive ? by : null, { fixed: true, src: 'armadilha', stun: 1, bleed: it.bleed }); }
  function travel(u, d) {
    const to = beside(u.reg, d); if (to < 0 || u.kind !== 'c') return -1; const [gx, gy] = GATE[(d + 2) % 4], bl = blocks(to); let c = at(gx, gy); if (bl.has(c)) { const F = flood(regionMap(to), gx, gy); c = null; let b = 99; for (const q of regionMap(to).cells) if (F[q] > 0 && F[q] < b && !bl.has(q)) { b = F[q]; c = q; } if (c == null) return -1; }
    spend(u, stats(u).stride ? 3 : R_.travelV); const from = u.reg; u.reg = to; u.x = c % GS; u.y = (c / GS) | 0; u.dir = d; u.seen[to] = 1; u.combo = 0; emit('enter', { u: u.id, reg: to, from }); trap(u); return R_.travelT;
  }

  /* ---------- itens, busca e forja ---------- */
  const worth = (u, id) => { const it = ITEMS[id]; return (goals(u).want.includes(id) ? 10 : 0) + it.r * 3 + (it.t === 'material' ? 0 : 1); };
  const count = (u, id) => { let n = 0; for (const s of u.inv) if (s.id === id) n += s.n; return n; };
  /* vai direto para a mão o que rende mais, sem trocar o tipo do campeão por outro */
  const melhor = (u, id) => { const e = u.equip.arma; return !e || (valor(u, id) > valor(u, e) && (!u.human || rankDe(u, ITEMS[id].wt) >= rankDe(u, ITEMS[e].wt))); };
  function give(u, id, quiet) {
    const it = ITEMS[id], sl = slotOf(it); if (sl && !quiet) { const e = u.equip[sl]; if (sl === 'arma' ? melhor(u, id) : !e || ITEMS[e].r < it.r) { u.equip[sl] = id; touch(u); if (e) give(u, e, true); return true; } }
    for (const s of u.inv) if (s.id === id && s.n < STACK(id)) { s.n++; u.v++; return true; }
    if (u.inv.length >= INV_CAP) { if (u.human) return false; let w = -1, ws = 1e9; u.inv.forEach((s, i) => { const q = worth(u, s.id) + (ITEMS[s.id].t === 'consumivel' ? 5 : 0); if (q < ws) { ws = q; w = i; } }); if (ws >= worth(u, id)) return false; u.inv.splice(w, 1); }
    u.inv.push({ id, n: 1 }); u.v++; return true;
  }
  const fits = (u, id) => u.inv.length < INV_CAP || u.inv.some((s) => s.id === id && s.n < STACK(id)) || (() => { const it = ITEMS[id], sl = slotOf(it), e = sl && u.equip[sl]; return !!sl && (!e || (sl === 'arma' ? melhor(u, id) : ITEMS[e].r < it.r)); })();
  function take(u, id) { const i = u.inv.findIndex((s) => s.id === id); if (i >= 0) { if (--u.inv[i].n <= 0) u.inv.splice(i, 1); u.v++; return true; } for (const s of SLOTS) if (u.equip[s] === id) { u.equip[s] = null; touch(u); return true; } return false; }
  const boxAt = (u) => { const c = at(u.x, u.y); return S.boxes.find((b) => b.reg === u.reg && b.c === c && b.k === 'reliquia') || S.boxes.find((b) => b.reg === u.reg && b.c === c && b.k === 'espolio' && b.items.length) || S.boxes.find((b) => b.reg === u.reg && b.c === c && (!b.open || b.items.length)) || null; };
  const sought = (u) => (S.done[u.reg] || '').includes(String.fromCharCode(200 + at(u.x, u.y)));
  function search(u) {
    const b = boxAt(u), quick = has(u, 'saqueador') ? 1 : 2; u.seenAt = S.t;
    if (b && b.k === 'reliquia') { u.act = { k: 'reliquia', end: S.t + R_.relic, box: b.id }; emit('act', { u: u.id, k: 'busca' }); return R_.relic; }
    if (b && b.open && u.human && !b.items.some((id) => fits(u, id))) return -1;
    if (b) { const was = b.open; if (!was) spend(u, R_.searchV); loot(u, b); emit('act', { u: u.id, k: 'busca' }); return was || b.k === 'espolio' ? 1 : quick; }
    if (sought(u)) return -1; spend(u, R_.searchV); S.done[u.reg] = (S.done[u.reg] || '') + String.fromCharCode(200 + at(u.x, u.y)); emit('act', { u: u.id, k: 'busca' });
    /* etapas, na ordem do Black Survival: armadilha, alguém escondido, item, experiência */
    const ti = S.traps.findIndex((t) => t.reg === u.reg && t.by !== u.id && Math.abs((t.c % GS) - u.x) + Math.abs(((t.c / GS) | 0) - u.y) <= 2); if (ti >= 0 && R() < 0.7) { const t = S.traps.splice(ti, 1)[0]; give(u, t.id); emit('found', { u: u.id, m: 'Você achou e desarmou uma armadilha.', items: [t.id] }); return quick; }
    const hid = here(u.reg).find((v) => v !== u && v.kind === 'c' && v.stance === 'furtiva' && gap(u, v) <= 4 && !sees(u, v)); if (hid && R() < 0.7) { hid.seenAt = S.t + 2; emit('found', { u: u.id, m: `${hid.name} estava escondido por perto.`, items: [] }); return quick; }
    const f = S.floor[u.reg]; if (f.length && R() < 0.42 + u.miss * 0.17) { u.miss = 0; const w = goals(u).want, i = R() < 0.4 ? Math.max(0, f.findIndex((q) => w.includes(q))) : Math.floor(R() * f.length), id = f[i]; if (give(u, id)) { f.splice(i, 1); emit('loot', { u: u.id, items: [id], want: w }); } else { f.splice(i, 1); drop(u, [id], 'Sobra'); emit('loot', { u: u.id, items: [], want: [], full: true }); } gainXp(u, 5); return quick; }
    u.miss++; gainXp(u, 3); emit('found', { u: u.id, m: f.length ? 'Nada aqui.' : 'Nada aqui. O chão desta região já foi limpo.', items: [] }); return quick;
  }
  function loot(u, b) { const w = goals(u).want.slice(), got = [], rest = [], first = !b.open; b.open = true; if (first && has(u, 'saqueador') && R() < 0.25 && S.floor[b.reg].length) b.items.push(S.floor[b.reg].pop()); for (const id of b.items.slice().sort((p, q) => worth(u, q) - worth(u, p))) (give(u, id) ? got : rest).push(id); b.items = rest; if (first) gainXp(u, b.k === 'reliquia' ? 40 : 9); emit('loot', { u: u.id, items: got, want: w, full: rest.length > 0 }); if ((b.k === 'espolio' || b.k === 'reliquia') && !rest.length) S.boxes.splice(S.boxes.indexOf(b), 1); emit('box', { reg: b.reg }); }
  const forgeT = (u) => (has(u, 'ferreiro') || AREAS[u.reg].forge ? 1 : R_.forge);
  function craft(u, ri) { const r = RECIPES[ri]; if (!r || !canCraft(owned(u), r)) return -1; const n = forgeT(u); u.act = { k: 'forja', ri, end: S.t + n }; emit('act', { u: u.id, k: 'forja' }); return n; }
  function crafted(u, ri) { const r = RECIPES[ri]; if (!canCraft(owned(u), r)) return; r.ins.forEach((id) => take(u, id)); const it = ITEMS[r.out], sl = slotOf(it); if (sl) { const e = u.equip[sl]; if (sl === 'arma' ? melhor(u, it.id) : !e || ITEMS[e].r <= it.r) { u.equip[sl] = it.id; touch(u); if (e) give(u, e, true); } else if (!give(u, it.id, true)) drop(u, [it.id], 'Sobra'); } else if (!give(u, it.id)) drop(u, [it.id], 'Sobra'); if (u.pin === r.out) u.pin = null; gainXp(u, 12 + it.r * 12); emit('craft', { u: u.id, id: r.out }); if (it.r === 4) log(0, `${u.name} forjou ${it.n}.`, 'relic'); }
  function use(u, i, tg) {
    const s = u.inv[i]; if (!s) return -1; const it = ITEMS[s.id];
    if (it.t === 'consumivel') { const st = stats(u); if (u.hp >= st.maxHp && (!it.vigor || u.vigor >= 100) && !u.wounds.length) return -1; const k = has(u, 'herbalista') ? 1.4 : 1; take(u, s.id); if (it.hp) heal(u, it.hp * HPX * k); if (it.vigor) u.vigor = Math.min(100, u.vigor + it.vigor * k); if (it.r >= 1 && u.wounds.length) { u.wounds.shift(); u.v++; } emit('eat', { u: u.id, id: it.id }); return 1; }
    if (it.t === 'arma' || it.t === 'armadura') { const sl = slotOf(it), e = u.equip[sl]; u.inv.splice(i, 1); u.equip[sl] = it.id; if (e) u.inv.push({ id: e, n: 1 }); touch(u); emit('equip', { u: u.id }); return 1; }
    if (it.t === 'armadilha') { if (S.traps.some((t) => t.reg === u.reg && t.c === at(u.x, u.y))) return -1; take(u, s.id); S.traps.push({ id: it.id, reg: u.reg, c: at(u.x, u.y), by: u.id }); emit('trap', { u: u.id, reg: u.reg }); return 1; }
    if (it.t === 'arremesso') { tg = tg || awake(u, foes(u).filter((v) => front(u, v) && gap(u, v) <= 4)); if (!tg) return -1; u.dir = dirTo(u, tg); take(u, s.id); emit('throw', { u: u.id, id: it.id, tg: tg.id, x: tg.x, y: tg.y }); for (const v of here(u.reg)) if (v !== u && gap(v, tg) <= (v === tg ? 0 : 1) && (v.kind === 'm' || u.kind === 'c') && sight(regionMap(u.reg), tg.x, tg.y, v.x, v.y, 2)) hurt(v, it.dmg * HPX * 0.8 * (v === tg ? 1 : 0.6), u, { fixed: true, src: 'arremesso', stun: it.stun ? 1 : 0 }); return 1; }
    return -1;
  }
  const danger = (u) => foes(u).some((v) => v.kind === 'c' || v.tgt === u.id);
  function rest(u) { if (S.areas[u.reg] === 2) return -1; u.act = { k: 'descanso', end: S.t + 2 }; const g = AREAS[u.reg].sanctuary ? 1.8 : 1, st = stats(u); heal(u, st.maxHp * 0.05 * g, false); u.vigor = Math.min(100, u.vigor + 11 * g); u.aid = (u.aid || 0) + 1; if (u.wounds.length && u.aid >= 3) { u.wounds.shift(); u.aid = 0; u.v++; } emit('act', { u: u.id, k: 'descanso' }); return 2; }
  const guard = (u) => { u.guard = S.t + 2; u.vigor = Math.min(100, u.vigor + 3); emit('guard', { u: u.id }); return 1; };

  /* ---------- névoa, sino e relíquia ---------- */
  function condemn() { const n = R_.waves[S.wave] || 0; let k = 0; for (const i of S.order.slice(0, 15)) if (S.areas[i] === 0 && k < n) { S.areas[i] = 1; k++; } if (!n) { S.final = true; S.areas[S.order[15]] = 1; } }
  function toll() {
    for (let i = 0; i < 16; i++) if (S.areas[i] === 1) { S.areas[i] = 2; for (const id in S.units) if (S.units[id].kind === 'm' && S.units[id].reg === i) delete S.units[id]; } S.wave++; emit('toll', {}); for (const u of all()) if (u.z) u.z = 0; if (S.wave === 1) log(0, 'As criaturas que dormiam acordaram.', 'warn');
    if (S.final) { log(0, 'A última região foi tomada. Só resta lutar.', 'mist'); S.tollAt = 1e9; S.boxes = S.boxes.filter((b) => b.k !== 'reliquia'); S.relic = null; return; }
    condemn(); const nx = S.areas.map((a, i) => (a === 1 ? AREAS[i].n : null)).filter(Boolean); log(0, S.final ? `O sino tocou. ${nx[0]} é a última região, e será a próxima.` : `O sino tocou. Próximas a cair: ${nx.join(' e ')}.`, 'mist'); S.tollAt = S.t + R_.gap;
    const open = S.areas.map((a, i) => (a === 0 ? i : -1)).filter((i) => i >= 0); S.boxes = S.boxes.filter((b) => b.k !== 'reliquia'); S.relic = null;
    if (open.length) { const i = open[Math.floor(R() * open.length)], late = S.wave >= 3, items = late ? ['estelar', R() < 0.4 ? 'escama' : 'pocao_cura'] : shuffled(['prata', 'runa', 'essencia', 'pena'], R).slice(0, 2).concat('pocao_cura'), c = freeCell(i, 3); S.boxes.push({ id: S.nextId++, k: 'reliquia', reg: i, c, d: 0, items, open: false }); S.relic = { reg: i, c }; log(0, `Uma relíquia surgiu: ${AREAS[i].n}.`, 'relic'); emit('box', { reg: i }); }
    for (const i of open) { const n = here(i).filter((u) => u.kind === 'm').length; if (n < 2 && i !== 15) addMon(AREAS[i].mons[Math.floor(R() * AREAS[i].mons.length)], i, S.wave > 2 && R() < 0.25); }
  }

  /* ---------- um turno ---------- */
  function act(u, cost) { if (cost > 0) u.free = Math.max(u.free, S.t) + cost; return cost; }
  function tick() {
    if (S.over) return; S.t++;
    for (const u of all()) { if (!u.alive || !u.act || u.act.end > S.t) continue; const a = u.act; u.act = null; if (a.k === 'forja') crafted(u, a.ri); else if (a.k === 'reliquia') { const b = S.boxes.find((q) => q.id === a.box); if (b) { S.relic = null; log(0, `${u.name} ficou com a relíquia.`, 'relic'); loot(u, b); } } }
    const order = shuffled(all().filter((u) => u.alive && !u.human), R).sort((a, b) => b.fightAt - a.fightAt); for (const u of order) { if (!u.alive || u.free > S.t || S.over) continue; let c = u.kind === 'm' ? creature(A, u) : think(A, u); if (u.solto === S.t && c === 1 && u.alive) { u.solto = -1; c = think(A, u); } act(u, c > 0 ? c : 1); }
    for (const z of S.zones) for (const v of here(z.reg)) if (v.id !== z.by && gap(v, z) <= z.r && (v.kind === 'c' || U(z.by).kind === 'c')) { const b = U(z.by); hurt(v, stats(b).atk * z.m, b.alive ? b : null, { src: 'zona', slow: z.slow }); } S.zones = S.zones.filter((z) => z.until > S.t);
    for (const u of all()) {
      if (!u.alive) { if (S.t - u.diedAt > 6 && u.kind === 'm') { delete S.units[u.id]; if (u.mon !== 'wyrm' && S.areas[u.reg] === 0 && R() < 0.5) addMon(AREAS[u.reg].mons[Math.floor(R() * AREAS[u.reg].mons.length)], u.reg); } continue; }
      if (on(u, 'bleed')) hurt(u, u.fx.bleed.d, U(u.fx.bleed.by), { fixed: true, src: 'sangue' }); if (!u.alive) continue;
      if (on(u, 'aura')) { const a = u.fx.aura; emit('aura', { u: u.id, fx: a.fx }); for (const v of foes(u)) if (gap(u, v) <= a.r) hurt(v, stats(u).atk * a.m, u, { src: 'aura', fx: a.fx }); }
      if (u.kind !== 'c') continue; const st = stats(u); if (!(u.act && u.act.k === 'descanso')) u.vigor = Math.min(100, u.vigor + 0.45); if (has(u, 'regen')) heal(u, st.maxHp * 0.0035, false); if (st.regen) heal(u, st.regen * 0.8, false); if (S.t - u.fightAt > 6) heal(u, st.maxHp * 0.002, false);
      if (S.areas[u.reg] === 2) { u.mist = (u.mist || 0) + 1; hurt(u, st.maxHp * (0.05 + 0.02 * Math.min(8, u.mist)) * (1 - Math.min(0.6, st.mist)), null, { fixed: true, src: 'nevoa' }); if (S.over) return; } else u.mist = 0;
    }
    if (S.t >= S.tollAt) toll(); const p = me(); if (p && p.human && p.alive) explore(p); check();
  }

  /* o que o jogador já viu de cada região, para o mapa */
  function explore(u) { if (!u.human) return; const m = regionMap(u.reg), o = (u.map = u.map || {}), g = (o[u.reg] = o[u.reg] || new Array(GS * GS).fill(0)); for (let c = 0; c < GS * GS; c++) if (!g[c] && sight(m, u.x, u.y, c % GS, (c / GS) | 0, 5)) g[c] = 1; }
  /* ações do jogador: devolvem custo em turnos, 0 se de graça, -1 se impossível */
  function cmd(c, a = {}) {
    const u = me(); if (c === 'dom' && u.alive && !S.over) return escolhe(u, a.i); if (!u.alive || S.over || u.free > S.t) return -1; let k = -1;
    if (c === 'girar') { u.dir = (u.dir + a.d + 4) % 4; emit('turn', { u: u.id }); return 0; } if (c === 'virar') { u.dir = a.d; emit('turn', { u: u.id }); return 0; } if (c === 'postura') { u.stance = a.s; u.v++; emit('stance', { u: u.id }); return 0; } if (c === 'fixar') { u.pin = u.pin === a.id ? null : a.id; u.v++; return 0; } if (c === 'trocar') { const b = boxAt(u), id = b && b.items[a.k]; if (!id) return -1; if (fits(u, id)) { b.items.splice(a.k, 1); give(u, id); } else { const s = u.inv[a.i]; if (!s) return -1; b.items.splice(a.k, 1); u.inv.splice(a.i, 1); for (let i = 0; i < s.n; i++) b.items.push(s.id); u.v++; give(u, id); } if (b.k === 'espolio' && !b.items.length) S.boxes.splice(S.boxes.indexOf(b), 1); emit('box', { reg: u.reg }); return 0; } if (c === 'largar') { const s = u.inv[a.i]; if (!s) return -1; const n = Math.min(a.n || s.n, s.n); if (!(s.n -= n)) u.inv.splice(a.i, 1); u.v++; drop(u, new Array(n).fill(s.id), 'Largado'); return 0; }
    if (c === 'passo') { k = step(u, (u.dir + a.d) % 4); if (k === 1 && u.solto === S.t) { u.solto = -1; k = 0; } } else if (c === 'atacar') { const v = aim(u); k = v ? attack(u, v) : -1; } else if (c === 'habil') k = cast(u, a.k); else if (c === 'defender') k = guard(u); else if (c === 'vasculhar') k = search(u); else if (c === 'usar') k = use(u, a.i); else if (c === 'forjar') k = craft(u, a.ri); else if (c === 'descansar') k = rest(u); else if (c === 'esperar') k = 1;
    if (c !== 'descansar') u.aid = c === 'descansar' ? u.aid : 0; if (k > 0) act(u, k); explore(u); return k;
  }
  const A = { S, R, U, on, has, stats, sees, foes, front, gap, reach, nearest, attack, strike, cast, castable, shape, target, needs, landing, step, travel, search, craft, use, rest, guard, boxAt, blocks, dirTo, here, unitAt, lv, count, sought, abilityOf, emit, danger, wound };
  return { ...A, forecast, fits, explore, addChamp, addMon, condemn, champs, tick, cmd, me, aim, abilityOf, drain: () => { const e = ev; ev = []; return e; }, busy: () => { const u = me(); return u.alive && !S.over && u.free > S.t; } };
}
