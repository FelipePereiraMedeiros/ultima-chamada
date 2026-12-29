/* Adversários e criaturas. Usam as mesmas ações e pagam os mesmos turnos e vigor do jogador. Devolvem o custo da ação. */
import { ITEMS, AREAS } from './data.js';
import { GS, GATE, at, regionMap, beside, neighbors, pass, flood, toward } from './maps.js';
import { goals } from './planner.js';
import { HEROES, TM } from './moves.js';

const xy = (c) => [c % GS, (c / GS) | 0];
/* anda uma casa rumo a (x,y); contorna quem estiver no caminho quando dá */
function go(A, u, x, y) { const m = regionMap(u.reg); let d = toward(m, u.x, u.y, x, y, A.blocks(u.reg, u)); if (d < 0) d = toward(m, u.x, u.y, x, y); if (d < 0) return -1; return A.step(u, d); }
/* afasta-se de quem ameaça */
function away(A, u, f) { const m = regionMap(u.reg), F = flood(m, f.x, f.y), bl = A.blocks(u.reg, u); let best = -1, bs = F[at(u.x, u.y)] - 0.5; for (let d = 0; d < 4; d++) { const n = pass(m, u.x, u.y, d); if (n === 'porta') { if (A.S.areas[beside(u.reg, d)] === 0 && u.kind === 'c' && u.vigor > 5 && bs < 50) { best = d; bs = 50; } continue; } if (!n || bl.has(at(...n))) continue; const s = F[at(...n)] + (m.deg(...n) > 1 ? 0.4 : -0.8); if (s > bs) { bs = s; best = d; } } return best < 0 ? -1 : A.step(u, best); }

/* ---------- criaturas ---------- */
export function creature(A, u) {
  const { S, R } = A, T = TM[u.mon]; if (S.areas[u.reg] === 2) return 9;
  if (u.z) { if (!u.tgt) return 1; u.z = 0; u.lost = 0; A.emit('aggro', { u: u.id }); return 1; } // só um golpe desperta, e levantar custa o turno
  let v = u.tgt && A.U(u.tgt); if (v && (!v.alive || v.reg !== u.reg)) { v = null; u.tgt = 0; u.wind = 0; }
  if (u.wind) { // desfere o golpe anunciado na direção em que preparou
    u.wind = 0; const H = T.heavy, L = H.line || 1; A.emit('slam', { u: u.id, dir: u.dir, n: L }); const dx = [0, 1, 0, -1][u.dir], dy = [-1, 0, 1, 0][u.dir];
    for (const q of A.foes(u)) { const ax = q.x - u.x, ay = q.y - u.y, f = ax * dx + ay * dy, s = Math.abs(ax * dy - ay * dx); if (f >= 1 && f <= L && s === 0) A.strike(u, q, H.m, { sure: true, skill: true, stun: H.stun, bleed: H.bleed }); } return 1 + T.slow;
  }
  if (!v) { const near = A.nearest(u, A.foes(u).filter((q) => A.gap(u, q) <= 4)); if (near && R() < (A.gap(u, near) <= 2 ? 0.8 : 0.35)) { u.tgt = near.id; u.lost = 0; A.emit('aggro', { u: u.id }); u.dir = A.dirTo(u, near); return 1; } if (R() < 0.25) { const m = regionMap(u.reg), d = Math.floor(R() * 4); if (Array.isArray(pass(m, u.x, u.y, d))) A.step(u, d); } return 1; }
  if (A.sees(u, v)) u.lost = 0; else if (++u.lost > 7) { u.tgt = 0; return 1; }
  if (A.reach(u, v)) { u.n++; if (T.heavy && u.n % 3 === 0) { u.dir = A.dirTo(u, v); u.wind = 1; A.emit('wind', { u: u.id }); return 1; } A.attack(u, v); return 1; }
  if (T.far && A.gap(u, v) <= T.far.r && A.sees(u, v) && u.n++ % 2 === 0) { u.dir = A.dirTo(u, v); A.emit('cast', { u: u.id, slot: 'm', fx: T.far.fx, at: 'alvo', r: T.far.r, tg: v.id, x: v.x, y: v.y, x0: u.x, y0: u.y, ids: [v.id], dir: u.dir }); A.strike(u, v, T.far.m, { slow: T.far.slow, skill: true }); return 1; }
  const k = go(A, u, v.x, v.y); return k < 0 ? 1 : k + T.slow;
}

/* ---------- campeões ---------- */
const power = (A, u) => { const s = A.stats(u); return Math.sqrt(Math.max(1, u.hp) * (1 + s.def * 0.017)) * s.atk * (u.kind === 'm' ? 0.75 : 1 + (u.level >= 4 && u.cd.r <= A.S.t ? 0.25 : 0)); };
const food = (u, need) => { let b = -1, bv = 1e9; u.inv.forEach((s, i) => { const it = ITEMS[s.id]; if (it.t === 'consumivel' && it.hp > 8) { const v = Math.abs(it.hp * 2 - need); if (v < bv) { b = i; bv = v; } } }); return b; };

/* caminho entre regiões, evitando as tomadas */
export function route(A, from, ok, avoid = true) { const S = A.S, P = { [from]: -1 }, q = [from]; for (let i = 0; i < q.length; i++) { if (q[i] !== from && ok(q[i])) { let r = q[i]; while (P[r] !== from) r = P[r]; return { first: r, goal: q[i] }; } for (const n of neighbors(q[i])) if (P[n] === undefined && !(avoid && S.areas[n] === 2)) { P[n] = q[i]; q.push(n); } } return null; }
function leave(A, u, to) { const d = [0, 1, 2, 3].find((q) => beside(u.reg, q) === to); if (d == null) return -1; const [gx, gy] = GATE[d]; if (u.x === gx && u.y === gy) return A.step(u, d); return go(A, u, gx, gy); }

export function think(A, u) {
  const { S, R } = A, ai = u.ai, st = A.stats(u), hp = u.hp / st.maxHp; if (S.areas[u.reg] === 2 && !(S.final && S.tollAt > 1e8)) { const r = route(A, u.reg, (i) => S.areas[i] === 0, false) || route(A, u.reg, (i) => S.areas[i] === 1, false); if (r) { const k = leave(A, u, r.first); if (k > 0) return k; } }
  const left = S.tollAt - S.t, last = S.areas.filter((a) => a !== 2).length <= 1;
  const foes = A.foes(u), hot = foes.filter((f) => f.kind === 'c' ? A.gap(u, f) <= 5 : f.tgt === u.id || (A.gap(u, f) <= 1 && !(f.z && power(A, f) > power(A, u) * 0.8))); const foe = hot.sort((a, b) => A.gap(u, a) - A.gap(u, b) + (a.kind === 'm' ? 1 : 0) - (b.kind === 'm' ? 1 : 0) + (a.hp - b.hp) * 0.002)[0]; if (u.stance !== 'base' && !foe && R() < 0.1) u.stance = 'base';
  if (S.areas[u.reg] === 1 && left < 17 && !last) { const r = route(A, u.reg, (i) => S.areas[i] === 0) || route(A, u.reg, (i) => S.areas[i] === 1); if (r) { const k = leave(A, u, r.first); if (k > 0) return k; } }

  if (foe) {
    const mine = power(A, u), his = power(A, foe), hit = S.t - u.hurtAt < 4 && u.lastBy === foe.id, d = A.gap(u, foe), crowd = foe.kind === 'c' ? S.champs.filter((i) => i !== u.id && A.U(i).alive && A.U(i).ai && A.U(i).ai.tgt === foe.id && A.U(i).reg === u.reg).length : 0;
    if (foe.wind && d <= 1 && R() < A.lv.wit) { if (R() < 0.6) return A.guard(u); const k = away(A, u, foe); if (k > 0) return k; }
    if (hp < 0.5 && (d > 1 || R() < 0.3)) { const f = food(u, st.maxHp - u.hp); if (f >= 0 && R() < 0.8) { const k = A.use(u, f); if (k > 0) return k; } }
    const calm = !hit && (S.t < 45 || S.t < ai.peace) && !last && foe.kind === 'c';
    if (!last && hp < 0.35 && his > mine * 0.8 && foe.kind === 'c' && u.fled !== foe.id + '|' + S.wave) { ai.peace = S.t + 20; ai.run = S.t + 8; ai.tgt = 0; ai.from = foe.id; u.fled = foe.id + '|' + S.wave; }
    if (S.t < (ai.run || 0)) { const k = away(A, u, foe); if (k > 0) return k; }
    if (last || hit || foe.kind === 'm' || (!calm && mine * ai.aggr > his * (S.wave < 3 ? 1.05 : 0.85) && crowd < (S.wave < 3 ? 1 : 2))) { ai.tgt = foe.id; return fight(A, u, foe, hot, hp); }
    if (his > mine * 1.3 && d <= 3) { const k = away(A, u, foe); if (k > 0) return k; }
  }
  ai.tgt = 0;
  if (hp < 0.7) { const f = food(u, st.maxHp - u.hp); if (f >= 0) { const k = A.use(u, f); if (k > 0) return k; } }
  if (u.vigor < 25) { const i = u.inv.findIndex((s) => ITEMS[s.id].t === 'consumivel' && ITEMS[s.id].vigor >= 15); if (i >= 0) { const k = A.use(u, i); if (k > 0) return k; } }
  if (S.areas[u.reg] === 0 && !last && (hp < 0.55 || u.vigor < 14 || u.wounds.length > 1 || (u.aid && (hp < 0.85 || u.vigor < 55)))) return A.rest(u); u.aid = 0;
  const g = goals(u); for (const x of g.list) if (x.step != null) { const k = A.craft(u, x.step); if (k > 0) return k; }
  const tr = u.inv.findIndex((s) => ITEMS[s.id].t === 'armadilha'); if (tr >= 0 && R() < 0.05) { const k = A.use(u, tr); if (k > 0) return k; }

  /* o que perseguir: relíquia por perto, recipientes daqui, depois a região com mais do que falta */
  const m = regionMap(u.reg), b0 = A.boxAt(u); if (b0 && (b0.k !== 'espolio' || (ai.skip || 0) !== b0.id)) { if (b0.k === 'espolio') ai.skip = b0.id; const k = b0.open && b0.k !== 'espolio' && ai.took === b0.id ? -1 : A.search(u); ai.took = b0.id; if (k > 0) return k; }
  const F = flood(m, u.x, u.y); let bx = null, bs = 1e9; for (const b of S.boxes) { if (b.reg !== u.reg || (b.open && b.k !== 'espolio') || (b.k === 'espolio' && ai.skip === b.id)) continue; const d = F[b.c] - (b.k === 'reliquia' ? 9 : 0); if (F[b.c] >= 0 && d < bs) { bs = d; bx = b; } }
  if (S.relic && S.relic.reg !== u.reg && neighbors(u.reg).includes(S.relic.reg) && hp > 0.6 && ai.dest < 0) ai.dest = S.relic.reg;
  const has = g.ideal && u.equip.arma ? AREAS[u.reg].loot.some(([id]) => g.ideal.raws.includes(id)) || S.t < 8 : AREAS[u.reg].loot.some(([id]) => g.want.includes(id));
  if (bx && ai.dest < 0 && (has || bs < (g.ideal ? 3 : 6) || S.t < 8)) { const k = go(A, u, ...xy(bx.c)); if (k > 0) return k; }
  if (S.floor[u.reg].length > 2 && has && !A.sought(u) && u.vigor > 45 && R() < 0.22) { const k = A.search(u); if (k > 0) return k; }
  if (ai.dest < 0 || ai.dest === u.reg || S.areas[ai.dest] !== 0) {
    let best = -1, q = -1e9; ai.lost[u.reg] = S.t; for (let i = 0; i < 16; i++) { if (i === u.reg || S.areas[i] !== 0) continue; const dd = Math.abs((i % 4) - (u.reg % 4)) + Math.abs((i >> 2) - (u.reg >> 2)), w = AREAS[i].loot.reduce((s, [id]) => s + (g.want.includes(id) ? 1 : 0), 0), s = Math.min(w, 4) * 2.4 + (g.ideal && AREAS[i].loot.some(([id]) => g.ideal.raws.includes(id)) ? 9 : 0) - dd * 2.2 - (ai.lost[i] && S.t - ai.lost[i] < 90 ? 6 : 0) - (i === 15 && u.level < 9 ? 12 : 0) + R() * 2 + (i === S.order[15] ? S.wave * 0.7 : 0); if (s > q) { q = s; best = i; } }
    ai.dest = best;
  }
  if (ai.dest >= 0) { const r = route(A, u.reg, (i) => i === ai.dest); if (r) { const k = leave(A, u, r.first); if (k > 0) return k; } else ai.dest = -1; }
  /* sem destino: ronda a região atrás de alguém */
  if (ai.wx == null || (u.x === ai.wx && u.y === ai.wy) || ai.wr !== u.reg || R() < 0.05) { const c = m.cells[Math.floor(R() * m.cells.length)];[ai.wx, ai.wy] = xy(c); ai.wr = u.reg; } const k = go(A, u, ai.wx, ai.wy); return k > 0 ? k : 1;
}
function fight(A, u, foe, hot, hp) {
  const { R } = A, d = A.gap(u, foe), wit = A.lv.wit, adj = hot.filter((f) => A.gap(u, f) <= 1).length; u.dir = A.dirTo(u, foe); const tough = foe.kind === 'c' || foe.maxHp > 150;
  for (const k of ['r', 'q', 'w']) { if (!A.castable(u, k) || R() > 0.35 + wit * 0.5) continue; if (k === 'r' && !(foe.kind === 'c' || foe.mon === 'wyrm')) continue; const h = HEROES[u.hero], ab = k === 'w' ? null : k === 'q' ? h.tq : h.tr, x = ab || A.abilityW(u); if (u.vigor < x.vg) continue; if (x.heal && hp > 0.75) continue; if (x.aura && d > x.aura.r) continue; if (x.dash && !A.landing(u, foe)) continue; const list = A.needs(x) ? (d <= x.r ? [foe] : []) : x.at === 'eu' ? [foe] : A.shape(u, x, foe); if (!list.length) continue; if (x.stun && foe.free > A.S.t + 1) continue; const c = A.cast(u, k, foe); if (c > 0) return c; }
  const ti = u.inv.findIndex((s) => ITEMS[s.id].t === 'arremesso'); if (ti >= 0 && tough && d <= 4 && R() < 0.4) { const k = A.use(u, ti, foe); if (k > 0) return k; }
  if (A.reach(u, foe)) { const far = A.stats(u).k.rng > 2; if (far && d <= 1 && R() < 0.3 * wit) { const k = away(A, u, foe); if (k > 0) return k; } if (hp < 0.4 && adj && R() < 0.14 * wit) return A.guard(u); return A.attack(u, foe); }
  const k = go(A, u, foe.x, foe.y); return k > 0 ? k : 1;
}
