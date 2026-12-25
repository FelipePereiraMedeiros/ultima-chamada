/* Adversários: jogam pelas mesmas regras do jogador — mesmos recipientes, receitas, recargas e visão.
   Prioridades, nesta ordem: sair da névoa, sobreviver, lutar quando vale a pena, curar, forjar, buscar o que falta. */
import { ITEMS, AREAS, MONS } from './data.js';
import { center, neighbors } from './world.js';
import { dist, angTo, clamp, TAU } from './util.js';
import { goals } from './planner.js';
import { UNLOCK } from './sim.js';

const power = (A, u) => { const s = A.stats(u); return Math.sqrt(Math.max(1, u.hp) * (1 + s.def * 0.018)) * (u.kind === 'm' ? s.atk * 0.55 : s.atk * (s.k.mult / s.k.iv) * 0.85); };

export function think(A, u) {
  const { S, R } = A, ai = u.ai;
  u.in.atk = false; u.in.mx = u.in.mz = 0;
  if (A.on(u, 'stun') || u.dash) return;
  const st = A.stats(u), hp = u.hp / st.maxHp, last = !!S.ring;

  /* 1. névoa */
  const m = A.mistAt(u.x, u.z), danger = m === 2 || (S.areas[u.reg] === 1 && S.tollAt - S.now < 14 + 6 * (1 - hp));
  if (last) {
    const d = Math.hypot(u.x - S.ring.x, u.z - S.ring.z);
    if (d > S.ring.r - 2.5) { u.act = null; react(A, u); A.steer(u, S.ring.x, S.ring.z, 1); fightBack(A, u); return; }
  } else if (danger) {
    if (ai.safe == null || S.areas[ai.safe] !== 0) ai.safe = safest(A, u);
    if (ai.safe != null) { const h = A.W.hubs[ai.safe]; u.act = null; A.steer(u, h.x, h.z, 1, true); fightBack(A, u); return; }
  } else ai.safe = null;

  /* 2. ameaças à vista */
  let foe = null, bs = 1e9;
  for (const f of A.foes(u)) {
    if (!A.sees(u, f)) continue;
    const d = dist(u, f), near = f.kind === 'm' ? (f.tgt === u.id ? 9 : 0) : 15;
    if (d > near) continue;
    const s = d + (f.kind === 'm' ? 4 : 0) - (f.id === u.lastBy && S.now - u.hurtAt < 3 ? 5 : 0) + (f.hp / A.stats(f).maxHp) * 3;
    if (s < bs) { bs = s; foe = f; }
  }
  if (S.now < ai.fleeUntil && !last) return flee(A, u, foe);
  if (foe) {
    const mine = power(A, u), his = power(A, foe) * (foe.human ? 0.95 : 1), hit = S.now - u.hurtAt < 3 && u.lastBy === foe.id;
    const d = dist(u, foe), crowd = foe.kind === 'c' ? S.champs.filter((id) => id !== u.id && A.U(id).alive && A.U(id).ai && A.U(id).ai.tgt === foe.id).length : 0;
    /* quem ainda está se armando evita briga; depois do 4º sino a ilha encolhe e a cautela acaba */
    const calm = !hit && (S.now < 95 || S.now < (ai.peace || 0)) && S.toll < 5;
    if (hit && ai.tgt !== foe.id) ai.since = S.now;
    const tired = ai.tgt === foe.id && !hit && d > 6 && S.now - (ai.since || 0) > 9;
    if (tired) ai.peace = S.now + 14;
    const go = last || foe.kind === 'm' || (hit && (mine * 1.5 > his || d < 2.5)) || (!calm && !tired && mine * ai.aggr > his * (S.toll < 4 ? 1.12 : 0.92) && crowd < (S.toll < 4 ? 1 : 2));
    if (!last && hp < 0.4 && (his > mine * 0.8 || hp < 0.2) && d < 12) { ai.peace = S.now + 25; ai.fleeUntil = S.now + 5 + R() * 3; ai.fleeTo = null; return flee(A, u, foe); }
    if (go) { if (ai.tgt !== foe.id) ai.since = S.now; ai.tgt = foe.id; return fight(A, u, foe, st, hp); }
    if (his > mine * 1.25 && d < 11 && foe.kind === 'c') { ai.fleeUntil = S.now + 3; ai.fleeTo = null; return flee(A, u, foe); }
  }
  ai.tgt = 0;
  if (u.act) return;

  /* 3. recompor-se */
  if (hp < 0.72 && !A.on(u, 'cura')) { const k = food(u, true); if (k >= 0) return A.useItem(u, k); }
  if ((hp < 0.55 || (u.rest && hp < 0.9)) && !last && S.now - u.fightAt > 3) { u.rest = true; return; }
  u.rest = false;

  /* 4. forjar */
  const g = goals(u);
  for (const x of g.list) if (x.step != null) { if (A.startCraft(u, x.step)) return; }

  /* 5. o que perseguir */
  if (last) { const d = Math.hypot(u.x - S.ring.x, u.z - S.ring.z); if (d > 4) A.steer(u, S.ring.x, S.ring.z, 0.8); return; }
  let b = ai.box && S.boxes.find((x) => x.id === ai.box);
  if (!b || (b.open && !b.items.length) || S.areas[b.reg] !== 0 || S.now > ai.boxUntil) { b = chooseBox(A, u, g); ai.box = b ? b.id : 0; ai.boxUntil = S.now + 28; }
  const prey = hp > 0.7 && hunt(A, u, b);
  if (prey) { ai.tgt = prey.id; return fight(A, u, prey, st, hp); }
  if (b) {
    if (dist(u, b) < 1.9) { if (!A.search(u, b)) ai.box = 0; } else walk(A, u, b.x, b.z);
    return;
  }
  /* nada a buscar: anda pelas regiões abertas atrás de alguém */
  if (!ai.roam || S.areas[ai.roam.reg] !== 0 || dist(u, ai.roam) < 4) { const o = S.areas.map((a, i) => i).filter((i) => S.areas[i] === 0); const r = o[Math.floor(R() * o.length)]; if (r == null) return; ai.roam = { ...A.W.hubs[r], reg: r }; }
  walk(A, u, ai.roam.x, ai.roam.z);
}

function walk(A, u, x, z) {
  const { S, R } = A, ai = u.ai;
  if (ai.px != null && S.now > ai.pt + 1.2) {
    if (Math.hypot(u.x - ai.px, u.z - ai.pz) < 0.5) { ai.stuck++; u.path = null; const a = R() * TAU; ai.side2 = { a, until: S.now + 0.5 }; if (ai.stuck > 4) { ai.box = 0; ai.roam = null; ai.stuck = 0; } } else ai.stuck = 0;
    ai.px = u.x; ai.pz = u.z; ai.pt = S.now;
  } else if (ai.px == null) { ai.px = u.x; ai.pz = u.z; ai.pt = S.now; }
  if (ai.side2 && ai.side2.until > S.now) { u.in.mx = Math.sin(ai.side2.a); u.in.mz = Math.cos(ai.side2.a); return; }
  A.steer(u, x, z, 1, true);
}
const food = (u, first) => { let b = -1, bv = 0; u.inv.forEach((s, i) => { const it = ITEMS[s.id]; if (it.t === 'consumivel' && it.hp > 15 && (!b || it.hp > bv || (first && bv > 60 && it.hp < bv))) { b = i; bv = it.hp; } }); return b; };

function safest(A, u) {
  const { S } = A; let best = null, bs = 1e9;
  for (let i = 0; i < 16; i++) { if (S.areas[i] !== 0) continue; const h = A.W.hubs[i], d = Math.hypot(h.x - u.x, h.z - u.z) + A.R() * 14; if (d < bs) { bs = d; best = i; } }
  if (best == null) best = S.order[15];
  return best;
}
/* Em fuga ou de passagem: bate em quem estiver no caminho, sem parar */
function fightBack(A, u) {
  const t = A.U(u.lastBy);
  if (t && t.alive && A.S.now - u.hurtAt < 2 && dist(u, t) < A.stats(u).k.range) u.in.atk = true;
}
function flee(A, u, foe) {
  const { S, R } = A, ai = u.ai;
  if (!ai.fleeTo || dist(u, ai.fleeTo) < 3) {
    let best = null, bs = -1e9;
    for (const i of [u.reg, ...neighbors(u.reg)]) { if (S.areas[i] !== 0) continue; const h = A.W.hubs[i], s = (foe ? dist(foe, h) : 0) - dist(u, h) * 0.6 + R() * 6; if (s > bs) { bs = s; best = h; } }
    ai.fleeTo = best ? { x: best.x, z: best.z } : { x: S.ring ? S.ring.x : u.x, z: S.ring ? S.ring.z : u.z };
  }
  A.steer(u, ai.fleeTo.x, ai.fleeTo.z, 1, true);
  const d = foe ? dist(u, foe) : 99;
  if (d < 4.5 && u.vigor > 30 && R() < 0.25 * A.lv.wit + 0.05) A.dodge(u);
  if (!A.on(u, 'cura') && u.hp < A.stats(u).maxHp * 0.6 && d > 4) { const k = food(u); if (k >= 0) A.useItem(u, k); }
  if (d < 3 && u.level >= 1 && R() < 0.15) A.cast(u, 'q', angTo(u, foe), foe.x, foe.z);
}
function react(A, u) {
  /* esquiva de golpes anunciados */
  const { S, R } = A;
  for (const f of A.foes(u)) {
    const w = f.kind === 'm' ? f.wind : f.cast; if (!w) continue;
    const left = w.at - S.now, d = Math.hypot(u.x - w.x || u.x - f.x, u.z - w.z || u.z - f.z);
    if (left > 0.42 || d > 6) continue;
    if (Math.abs(((angTo(f, u) - (w.ang || 0) + Math.PI * 3) % TAU) - Math.PI) > 1.2 && f.kind !== 'm') continue;
    if (R() < A.lv.wit * 0.35) { const a = angTo(f, u) + u.ai.side * 1.2; u.in.mx = Math.sin(a); u.in.mz = Math.cos(a); return A.dodge(u); }
  }
  return false;
}
function fight(A, u, t, st, hp) {
  const { S, R } = A, ai = u.ai, d = dist(u, t) - t.r, k = st.k, ranged = !!k.sp;
  if (react(A, u)) return;
  u.act = null; u.rest = false;
  if (R() < 0.03) ai.side *= -1;
  const want = ranged ? Math.min(k.range * 0.78, 8) : k.range * 0.72, a = angTo(u, t);
  if (d > want) A.steer(u, t.x, t.z, 1, true);
  else if (ranged && d < want * 0.55) { const b = a + Math.PI + ai.side * 0.6; u.in.mx = Math.sin(b) * 0.9; u.in.mz = Math.cos(b) * 0.9; }
  else { const b = a + ai.side * 1.5; u.in.mx = Math.sin(b) * 0.45; u.in.mz = Math.cos(b) * 0.45; }
  u.in.ang = a; u.in.atk = d < k.range + 0.2;
  for (const slot of ['r', 'q', 'w']) {
    if (u.level < UNLOCK[slot] || S.now < u.cd[slot]) continue;
    const ab = A.abilityOf(u, slot); if (!ab) continue;
    if (ab.cura && hp > 0.65) continue;
    if (slot === 'r' && t.kind === 'm' && t.r < 1.5) continue;
    if (slot === 'w' && (u.vigor < 34 || (ab.ops[0].k === 'blink' && d < 2.5))) continue;
    if (d > ab.range * 0.88 || R() > 0.12 + A.lv.wit * 0.22) continue;
    const err = (1 - A.lv.wit) * 0.35 * (R() - 0.5), l = ab.cast ? ab.cast + 0.25 : 0.1;
    if (A.cast(u, slot, a + err, t.x + t.vx * l, t.z + t.vz * l)) return;
  }
  if (t.kind === 'c' || t.r > 1) {
    const i = u.inv.findIndex((s) => ITEMS[s.id].t === 'arremesso');
    if (i >= 0 && d < 8 && R() < 0.06) A.useItem(u, i, a, t.x, t.z);
    if (hp < 0.45 && !A.on(u, 'cura') && R() < 0.15) { const f = food(u); if (f >= 0) A.useItem(u, f); }
  }
}
/* Recipiente fechado que mais interessa: o que falta, perto, em região que não vai fechar logo */
function chooseBox(A, u, g) {
  const { S, R } = A; let best = null, bs = -1e9;
  const val = AREAS.map((a) => { let v = 0; for (const [id, q] of a.loot) if (g.want.includes(id)) v += 1 + Math.min(1, q / 6); return v; });
  const full = u.level > 8 && g.want.length === 0;
  for (const b of S.boxes) {
    if ((b.open && !b.items.length) || S.areas[b.reg] !== 0) continue;
    if (b.open && u.ai.done && u.ai.done.includes(b.id)) continue;
    const d = dist(u, b), n = S.champs.filter((id) => id !== u.id && A.U(id).alive && A.U(id).ai && A.U(id).ai.box === b.id).length;
    let v = b.k === 'reliquia' ? 26 : b.k === 'espolio' ? (d < 30 ? 14 : 0) : 3 + val[b.reg] * 6;
    if (b.open) v = b.items.some((id) => g.want.includes(id)) ? 10 : -30;
    if (full && b.k !== 'reliquia') v -= 8;
    const s = v - d * 0.32 - n * 9 + R() * 2;
    if (s > bs) { bs = s; best = b; }
  }
  return bs > -26 ? best : null;
}
function hunt(A, u, b) {
  const { S } = A, g = b ? 5.5 : 12; let best = null, bd = 1e9;
  for (const f of A.all()) {
    if (f.kind !== 'm' || !f.alive) continue;
    const d = dist(u, f), near = d < g + (f.elite ? 5 : 0) || (f.mon === 'wyrm' && u.level >= 9 && d < 45);
    if (!near || S.areas[f.hreg] !== 0 || d > bd) continue;
    if (power(A, u) * (f.mon === 'wyrm' ? 0.75 : 1.15) < power(A, f)) continue;
    bd = d; best = f;
  }
  return best;
}
