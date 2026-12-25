/* Simulação da partida. Não conhece tela nem som: recebe comandos, avança com step(dt) e publica eventos em S.ev.
   O estado S é JSON puro (sem funções nem referências cruzadas), então dá para salvar e retomar uma partida. */
import { ITEMS, RECIPES, SLOTS, INV_CAP, AREAS, MONS } from './data.js';
import { HEROES, ATK, WSKILL, MKIT, HPX } from './kits.js';
import { world, center, neighbors, regionAt, height } from './world.js';
import { TAU, clamp, dist, angTo, angDiff, rngOf, shuffled } from './util.js';
import { goals, owned, canCraft, slotOf } from './planner.js';
import { think } from './bots.js';

export const T = {
  first: 85, tolls: [80, 75, 70, 65, 60, 55, 50, 45], ringTime: 75, search: 1.0, relic: 3, rest: 1,
  dodge: 0.3, dodgeCd: 0.9, dodgeCost: 20, wCost: 14, combat: 4.5, respawn: 75,
};
export const STACK = (id) => (ITEMS[id].t === 'arma' || ITEMS[id].t === 'armadura' ? 1 : 3);
export const UNLOCK = { q: 1, w: 2, r: 4 };
export const LEVELS = { facil: { dmg: 0.65, wit: 0.35 }, normal: { dmg: 0.85, wit: 0.6 }, dificil: { dmg: 1.05, wit: 0.9 } };
export const xpNeed = (lv) => 45 + lv * 28;
const mxpNeed = (lv) => 6 + lv * 4;
const BASE_DMG = 1.0;

export function abilityOf(u, slot) {
  const h = HEROES[u.hero];
  if (slot === 'w') { const w = ITEMS[u.equip.arma]; return w ? WSKILL[w.wt] : null; }
  return h[slot];
}

export function createMatch({ hero = 0, name = '', level = 'normal', seed = (Math.random() * 2 ** 31) | 0, allBots = false } = {}) {
  const S = {
    ver: 1, seed, rs: seed, now: 0, level, nextId: 1, units: {}, boxes: [], proj: [], zones: [], traps: [], queue: [],
    areas: new Array(16).fill(0), order: [], oi: 0, tollAt: T.first, toll: 0, ring: null, relic: null, infest: -1,
    respawns: [], over: false, winner: 0, me: 0, total: 0, wyrmDead: false, champs: [],
  };
  const R = rngOf(S);
  /* Ordem da névoa: tira regiões uma a uma sem nunca partir em duas a parte habitável */
  let left = AREAS.map((_, i) => i);
  while (left.length > 1) {
    const ok = left.filter((i) => {
      const rest = left.filter((j) => j !== i), seen = new Set([rest[0]]), st = [rest[0]];
      while (st.length) for (const n of neighbors(st.pop())) if (rest.includes(n) && !seen.has(n)) { seen.add(n); st.push(n); }
      return seen.size === rest.length;
    });
    const i = ok[Math.floor(R() * ok.length)];
    S.order.push(i); left = left.filter((j) => j !== i);
  }
  S.order.push(left[0]);

  const W = world();
  /* Estoque finito: cada região tem uma quantidade de cada item, repartida entre os recipientes */
  AREAS.forEach((a, i) => {
    let pool = [];
    for (const [id, q] of a.loot) { const n = Math.floor(q * 1.3 + R()); for (let k = 0; k < n; k++) pool.push(id); }
    pool = shuffled(pool, R);
    const bx = W.boxes.filter((b) => b.reg === i).map((b) => ({ id: S.nextId++, k: b.k, x: b.x, z: b.z, rot: b.rot, reg: i, items: [], open: false }));
    pool.forEach((id, k) => bx[k % bx.length].items.push(id));
    S.boxes.push(...bx);
  });
  W.camps.forEach((c, k) => {
    const ms = AREAS[c.reg].mons, q = k % 3;
    const mon = c.reg === 15 ? (q ? 'troll' : 'wyrm') : ms[q % ms.length];
    S.respawns.push({ at: 0, x: c.x, z: c.z, reg: c.reg, mon });
  });

  const sim = makeSim(S);
  const starts = shuffled(AREAS.map((_, i) => i).filter((i) => i !== 15), R);
  const heroes = [hero, ...shuffled(HEROES.map((_, i) => i).filter((i) => i !== hero), R)];
  heroes.forEach((h, k) => {
    const u = sim.addChamp(h, k === 0 && !allBots, starts[k]);
    if (k === 0) { S.me = u.id; if (name) u.name = name; }
  });
  S.total = 10;
  sim.log(0, 'A Névoa Cinzenta se fecha sobre a Ilha de Vharun. Um único desejo, para o último de pé.', 'sys');
  return sim;
}
export const resumeMatch = (S) => makeSim(S);

function makeSim(S) {
  const W = world(), R = rngOf(S), rnd = (a, b) => a + R() * (b - a), pick = (a) => a[Math.floor(R() * a.length)];
  const wpick = (p) => { let t = 0; for (const e of p) t += e[1]; let r = R() * t; for (const e of p) { r -= e[1]; if (r <= 0) return e[0]; } return p[0][0]; };
  const lv = LEVELS[S.level] || LEVELS.normal;
  const ev = [];
  const emit = (t, d) => { ev.push({ t, ...d }); if (ev.length > 600) ev.shift(); };
  const log = (to, m, c = '') => emit('log', { to, m, c, at: S.now });
  const U = (id) => S.units[id];
  const all = () => Object.values(S.units);
  const champs = () => S.champs.map(U).filter((u) => u.alive);
  const has = (u, p) => u.kind === 'c' && HEROES[u.hero].passive === p;
  const on = (u, b) => u.fx[b] && u.fx[b].until > S.now;

  /* ---------- criação ---------- */
  const base = (x, z) => ({
    id: S.nextId++, x, z, dir: R() * TAU, vx: 0, vz: 0, alive: true, hp: 1, fx: {}, in: { mx: 0, mz: 0, atk: false, ang: null },
    atkAt: 0, swing: null, dash: null, act: null, hurtAt: -99, fightAt: -99, seenUntil: 0, path: null, reg: regionAt(x, z),
  });
  function addChamp(hero, human, area) {
    const h = HEROES[hero], c = W.hubs[area];
    const a = R() * TAU, k = W.nav.nearestFree(c.x + Math.sin(a) * 6, c.z + Math.cos(a) * 6);
    const u = {
      ...base(W.nav.cx(k), W.nav.cz(k)), kind: 'c', hero, human, name: h.s, level: 1, xp: 0, vigor: 100, kills: 0, mastery: {}, mxp: {}, r: 0.45, v: 1,
      inv: [{ id: 'pao', n: 2 }, { id: 'cantil', n: 1 }], equip: { arma: h.start, cabeca: null, corpo: null, maos: null, pes: null, amuleto: null },
      cd: { q: 0, w: 0, r: 0, dodge: 0, item: 0 }, combo: 0, comboAt: 0, rest: false, pin: null, memo: {}, dealt: 0, rank: 0, seen: {},
      ai: human ? null : { at: R() * 0.5, st: 'loot', tgt: 0, box: 0, aggr: rnd(0.8, 1.25), side: R() < 0.5 ? 1 : -1, stuck: 0, fleeTo: null, fleeUntil: 0 },
    };
    u.hp = stats(u).maxHp;
    S.units[u.id] = u; S.champs.push(u.id);
    return u;
  }
  function addMon(sp, elite = false) {
    const m = MONS[sp.mon], k = MKIT[sp.mon], g = 1 + Math.floor(S.now / 120) * 0.16;
    const u = {
      ...base(sp.x, sp.z), kind: 'm', mon: sp.mon, name: m.n, elite, hx: sp.x, hz: sp.z, hreg: sp.reg, sp, r: k.rad * (elite ? 1.2 : 1),
      maxHp: Math.round(m.hp * HPX * g * (elite ? 1.7 : 1)), atk: m.atk * (0.8 + 0.2 * g) * (elite ? 1.2 : 1), def: m.def, tgt: 0, cds: k.atk.map(() => 0), wind: null, wanderAt: rnd(1, 6),
    };
    u.hp = u.maxHp; S.units[u.id] = u;
    return u;
  }

  /* ---------- atributos ---------- */
  const cache = new WeakMap();
  function stats(u) {
    if (u.kind === 'm') return { atk: u.atk, def: u.def, maxHp: u.maxHp, crit: 0.05, sp: MKIT[u.mon].sp, thorns: 0, block: 0, stun: 0 };
    let c = cache.get(u);
    if (c && c.v === u.v) return c;
    const h = HEROES[u.hero], w = u.equip.arma ? ITEMS[u.equip.arma] : null, k = w ? ATK[w.wt] : ATK.adaga;
    let armor = 0, hpB = 0, spd = h.spd, pieces = 0;
    const f = { crit: 0, haste: 0, block: 0, stun: 0, thorns: 0, regen: 0, mist: 0, leech: 0, stride: false };
    for (const s of SLOTS) {
      if (!u.equip[s]) continue;
      const it = ITEMS[u.equip[s]];
      if (s !== 'arma') { pieces++; armor += it.def || 0; hpB += it.hp || 0; spd += it.spd || 0; }
      for (const q in f) if (it[q]) f[q] = q === 'stride' ? true : f[q] + it[q];
    }
    if (h.passive === 'ferreiro') armor = Math.round(armor * 1.25);
    const ml = w ? u.mastery[w.wt] || 0 : 0;
    c = {
      v: u.v, ...f, armor, pieces, full: pieces === 5, wt: w ? w.wt : null, k, ml,
      atk: h.atk + u.level * 2 + (w ? Math.round(w.atk * (1 + ml * 0.04)) : 0), def: h.def + u.level + armor,
      maxHp: Math.round((h.hp + (u.level - 1) * 12 + hpB) * HPX), sp: 5.3 + Math.min(16, spd) * 0.13, spd,
      crit: 0.08 + f.crit + (k.crit || 0) + (h.passive === 'precisao' ? 0.15 : 0), iv: k.iv * (1 - Math.min(0.35, f.haste)),
      skillDmg: k.skillDmg || 1, skillCd: (k.skillCd || 1) * (h.passive === 'arcano' ? 0.8 : 1), vis: h.passive === 'precisao' ? 21 : 17.5,
    };
    cache.set(u, c);
    return c;
  }
  const touch = (u) => { u.v++; u.hp = Math.min(u.hp, stats(u).maxHp); };
  function speedOf(u) {
    let s = stats(u).sp;
    if (on(u, 'slow')) s *= 1 - u.fx.slow.v;
    if (on(u, 'fera')) s *= 1.25;
    if (u.kind === 'c') { if (S.now - u.fightAt > T.combat) s *= 1.18; if (u.act && u.act.k === 'busca') s = 0; }
    if (height(u.x, u.z) < -0.05) s *= 0.78;
    if (u.swing) s *= u.kind === 'c' && stats(u).k.sp ? 0.62 : 0.5;
    if (u.cast) s *= 0.3;
    return s;
  }
  function heal(u, v, show = true) {
    const b = u.hp; u.hp = Math.min(stats(u).maxHp, u.hp + v);
    if (show && u.hp - b >= 1) emit('heal', { u: u.id, v: Math.round(u.hp - b) });
    return u.hp - b;
  }
  function gainXp(u, x) {
    if (u.kind !== 'c' || !u.alive) return;
    u.xp += x;
    while (u.xp >= xpNeed(u.level) && u.level < 15) {
      u.xp -= xpNeed(u.level); u.level++; u.v++;
      heal(u, stats(u).maxHp * 0.12 + 12 * HPX, false);
      emit('level', { u: u.id, lv: u.level });
    }
  }

  /* ---------- visão ---------- */
  function sees(a, b) {
    const d = dist(a, b);
    if (d > stats(a).vis) return false;
    if (b.kind === 'c' && b.bush >= 0 && b.seenUntil < S.now && d > 2.6 && a.bush !== b.bush) return false;
    return true;
  }

  /* ---------- dano ---------- */
  const immune = (u) => on(u, 'intocavel') || (u.dash && u.dash.dodge && S.now < u.dash.t0 + T.dodge);
  function hurt(def, raw, att, o = {}) {
    if (!def.alive || S.over) return 0;
    if (immune(def)) { emit('miss', { u: def.id }); return 0; }
    const sd = stats(def), sa = att ? stats(att) : null;
    let d = raw - (o.fixed ? 0 : sd.def * 0.6 * (1 - ((sa && sa.k && sa.k.pierce) || 0)));
    d = Math.max(raw * 0.15, d);
    if (o.crit) d *= 1.6;
    if (on(def, 'escudo')) d *= 1 - def.fx.escudo.v;
    if (has(def, 'baluarte')) d *= 0.88;
    if (sd.full) d *= 0.9;
    if (sd.block && att && Math.abs(angDiff(def.dir, angTo(def, att))) < 1.1) d *= 1 - sd.block;
    if (att && att.kind === 'c' && !att.human && def.human) d *= lv.dmg;
    if (att && att.kind === 'm' && def.human) d *= 0.6 + lv.dmg * 0.4;
    d = Math.max(1, Math.round(d));
    def.hp -= d; def.hurtAt = S.now; def.fightAt = S.now; def.rest = false; def.seenUntil = S.now + 2;
    if (def.act && def.act.k !== 'forja') def.act = null;
    emit('hit', { u: def.id, by: att ? att.id : 0, d, crit: !!o.crit, src: o.src || 'arma', ang: att ? angTo(att, def) : 0 });
    if (att) {
      def.lastBy = att.id; att.fightAt = S.now;
      if (att.kind === 'c') {
        att.seenUntil = S.now + 1.5; att.dealt += d;
        let l = sa.leech + (has(att, 'vampirismo') ? 0.08 : 0) + (on(att, 'fera') ? 0.15 : 0) + (o.drain || 0);
        if (l && o.src !== 'sangue') heal(att, d * l, l > 0.3);
      }
      if (sd.thorns && !o.fixed && dist(att, def) < 6 && att.hp > 2) {
        const t = Math.min(att.hp - 1, Math.max(1, Math.round(d * sd.thorns)));
        att.hp -= t; emit('hit', { u: att.id, by: def.id, d: t, src: 'espinho', ang: 0 });
      }
      if (def.kind === 'm' && !def.tgt) def.tgt = att.id;
    }
    if (o.stun) stun(def, o.stun);
    if (o.slow) { const f = def.fx.slow; if (!f || f.until < S.now || f.v <= o.slow[0]) def.fx.slow = { until: S.now + o.slow[1], v: o.slow[0] }; }
    if (o.bleed) def.fx.bleed = { until: S.now + o.bleed, next: S.now + 1, d: Math.max(3, Math.round(raw * 0.14)), by: att ? att.id : 0 };
    if (o.knock && att && !(def.kind === 'm' && def.r > 1)) push(def, angTo({ x: o.fx ?? att.x, z: o.fz ?? att.z }, def), o.knock, 0.18);
    if (o.pull && att && !(def.kind === 'm' && def.r > 1)) push(def, angTo(def, att), Math.max(0, dist(def, att) - 1.6), 0.22);
    if (def.hp <= 0) kill(def, att, o.cause);
    return d;
  }
  function stun(u, s) {
    if (u.kind === 'm' && u.r > 1.5) s *= 0.35;
    s *= 1 - Math.min(0.8, stats(u).stun || 0);
    if (on(u, 'firme')) s *= 0.3; // quem acabou de ser atordoado resiste ao próximo
    u.fx.stun = { until: Math.max(S.now + s, on(u, 'stun') ? u.fx.stun.until : 0) };
    u.fx.firme = { until: S.now + s + 3 };
    u.swing = null; u.cast = null; u.act = null; if (u.wind) u.wind = null;
    if (u.dash && !u.dash.push) u.dash = null;
    emit('stun', { u: u.id, s });
  }
  const push = (u, ang, d, t) => { u.dash = { vx: (Math.sin(ang) * d) / t, vz: (Math.cos(ang) * d) / t, t0: S.now, until: S.now + t, push: true }; };

  /* quem u pode ferir */
  const foes = (u) => all().filter((x) => x.alive && x !== u && (u.kind === 'c' || x.kind === 'c'));
  function rollHit(att, def, m, o = {}) {
    const sa = stats(att);
    let raw = sa.atk * m * BASE_DMG * rnd(0.92, 1.08), crit = R() < sa.crit;
    if (has(att, 'furia') && att.hp < sa.maxHp / 2) raw *= 1.25;
    if (on(att, 'certeiro') && o.src !== 'zona') { crit = true; att.fx.certeiro.until = 0; }
    if (o.crit) crit = true;
    return hurt(def, raw, att, { ...o, crit });
  }
  function hitCone(att, x, z, ang, r, arc, m, o) {
    let n = 0;
    for (const f of foes(att)) {
      const d = Math.hypot(f.x - x, f.z - z);
      if (d > r + f.r) continue;
      const slack = d > 0.1 ? Math.asin(Math.min(1, f.r / d)) : 3;
      if (d > f.r + 0.4 && Math.abs(angDiff(ang, Math.atan2(f.x - x, f.z - z))) > arc / 2 + slack) continue;
      n++; o.each ? o.each(f, d) : rollHit(att, f, m, o);
    }
    return n;
  }

  /* ---------- ataque básico ---------- */
  function assist(u, ang, range, wide) {
    let best = null, bs = 1e9;
    for (const f of foes(u)) {
      if (!sees(u, f)) continue;
      const d = dist(u, f) - f.r;
      if (d > range) continue;
      const da = ang == null ? 0 : Math.abs(angDiff(ang, angTo(u, f)));
      if (da > wide) continue;
      const s = d + da * 4 + (f.kind === 'm' ? 1.5 : 0) - (f.id === u.tgtId ? 1.2 : 0);
      if (s < bs) { bs = s; best = f; }
    }
    return best;
  }
  function attack(u) {
    const st = stats(u), k = st.k;
    if (S.now < u.atkAt || u.cast || (u.dash && !u.dash.push)) return;
    if (u.act) u.act = null; u.rest = false;
    const t = assist(u, u.in.ang, k.range + 1.5, u.in.ang == null ? 9 : 0.55);
    const ang = t ? angTo(u, t) : u.in.ang ?? u.dir;
    u.tgtId = t ? t.id : 0; u.dir = ang;
    u.combo = S.now - u.comboAt < 1.6 ? (u.combo + 1) % 3 : 0; u.comboAt = S.now;
    const iv = st.iv * (on(u, 'fera') ? 0.65 : 1) * (on(u, 'slow') ? 1.1 : 1);
    u.swing = { t0: S.now, hit: S.now + k.wind * (iv / k.iv), end: S.now + iv * 0.72, ang, tgt: u.tgtId, combo: u.combo, done: false };
    u.atkAt = S.now + iv;
    emit('swing', { u: u.id, wt: st.wt || 'adaga', combo: u.combo, ang, iv });
  }
  function landSwing(u) {
    const st = stats(u), k = st.k, s = u.swing, c3 = s.combo === 2, t = U(s.tgt);
    s.done = true;
    if (k.sp) {
      if (t && t.alive) s.ang = lead(u, t, k.sp);
      return shoot(u, { ang: s.ang, sp: k.sp, range: k.range + 1.5, m: k.mult * (c3 ? 1.2 : 1), w: 0.45, homing: k.homing || 0, tgt: s.tgt, fx: st.wt, basic: true });
    }
    let n = 0;
    hitCone(u, u.x, u.z, s.ang, k.range, k.arc, 0, { each: (f, d) => {
      let m = k.mult * (c3 ? 1.25 : 1) * (n ? 0.75 : 1), o = { src: 'arma' };
      if (k.tip && d > k.range * 0.62) { m *= k.tip; o.slow = [0.2, 0.6]; }
      if (k.back && Math.abs(angDiff(f.dir, s.ang)) < 0.9 && f.kind === 'c') o.crit = true;
      if (k.stun3 && c3) o.stun = k.stun3;
      if (c3 && !o.stun) o.knock = 0.7;
      n++; rollHit(u, f, m, o);
    } });
    if (n) mastery(u);
  }
  function mastery(u) {
    const wt = stats(u).wt; if (!wt) return;
    const l = u.mastery[wt] || 0; if (l >= 10) return;
    u.mxp[wt] = (u.mxp[wt] || 0) + 1;
    if (u.mxp[wt] >= mxpNeed(l)) { u.mxp[wt] = 0; u.mastery[wt] = l + 1; u.v++; if (u.human) log(u.id, `Maestria ${l + 1}: a arma responde melhor à sua mão.`, 'good'); }
  }
  function lead(u, t, sp) { const d = dist(u, t) / sp; return Math.atan2(t.x + t.vx * d * 0.7 - u.x, t.z + t.vz * d * 0.7 - u.z); }
  function shoot(u, o) {
    const h = u.kind === 'm' ? MKIT[u.mon].h * 0.6 : 1.1;
    const p = { id: S.nextId++, by: u.id, x: u.x + Math.sin(o.ang) * 0.6, z: u.z + Math.cos(o.ang) * 0.6, y: h, left: o.range, hits: [], ...o };
    S.proj.push(p); emit('shot', { p: p.id, u: u.id, fx: o.fx });
  }

  /* ---------- habilidades ---------- */
  function cast(u, slot, ang, px, pz) {
    const ab = abilityOf(u, slot);
    if (!ab || u.cast || u.level < UNLOCK[slot] || S.now < u.cd[slot] || on(u, 'stun') || (u.dash && !u.dash.push)) return false;
    if (slot === 'w') { if (u.vigor < T.wCost) { if (u.human) log(u.id, 'Sem fôlego.', 'warn'); return false; } u.vigor -= T.wCost; }
    if (u.human && ang == null) {
      const t = assist(u, null, ab.range + 1, 9);
      ang = t ? angTo(u, t) : u.dir;
      if (ab.aim === 'ponto') { const d = t ? Math.min(ab.range, dist(u, t)) : ab.range * 0.6; px = u.x + Math.sin(ang) * d; pz = u.z + Math.cos(ang) * d; if (t) { px += t.vx * 0.3; pz += t.vz * 0.3; } }
    }
    ang = ang ?? u.dir;
    if (px == null) { px = u.x + Math.sin(ang) * ab.range * 0.7; pz = u.z + Math.cos(ang) * ab.range * 0.7; }
    const d = Math.hypot(px - u.x, pz - u.z);
    if (d > ab.range) { px = u.x + ((px - u.x) / d) * ab.range; pz = u.z + ((pz - u.z) / d) * ab.range; }
    u.cd[slot] = S.now + ab.cd * stats(u).skillCd; u.cdMax = { ...(u.cdMax || {}), [slot]: ab.cd * stats(u).skillCd };
    u.act = null; u.rest = false; u.swing = null; u.dir = ang; u.fightAt = S.now; u.seenUntil = S.now + 1.5;
    u.cast = { slot, t0: S.now, at: S.now + (ab.cast || 0.02), ang, px, pz };
    emit('cast', { u: u.id, slot, fx: ab.fx, ang, px, pz, aim: ab.aim, dur: ab.cast || 0 });
    return true;
  }
  function release(u) {
    const c = u.cast; u.cast = null;
    const ab = abilityOf(u, c.slot); if (!ab) return;
    let at = S.now;
    for (const o of ab.ops) {
      const n = o.k === 'proj' ? o.n : 1;
      for (let i = 0; i < n; i++) S.queue.push({ at: at + i * (o.gap || 0), u: u.id, o, i, ang: c.ang, px: c.px, pz: c.pz, fx: ab.fx });
      if (o.k === 'dash') at += o.t;
    }
    u.act = null; u.atkAt = Math.max(u.atkAt, at + 0.15);
  }
  const FX = ['stun', 'slow', 'bleed', 'knock', 'pull', 'drain'];
  const effects = (o, src = 'hab') => { const e = { src }; for (const k of FX) if (o[k]) e[k] = o[k]; return e; };
  function runOp(e) {
    const u = U(e.u), o = e.o; if (!u || !u.alive) return;
    const sk = stats(u).skillDmg || 1;
    if (o.k === 'dash') u.dash = { vx: (Math.sin(e.ang) * o.d) / o.t, vz: (Math.cos(e.ang) * o.d) / o.t, t0: S.now, until: S.now + o.t, m: o.m ? o.m * sk : 0, w: o.w || 1, hits: [], e: effects(o), fx: e.fx };
    else if (o.k === 'blink') {
      emit('blink', { u: u.id, x: u.x, z: u.z, fx: e.fx });
      for (let d = o.d; d > 0.5; d -= 0.5) { const p = { x: u.x + Math.sin(e.ang) * d, z: u.z + Math.cos(e.ang) * d }; const c = W.nav.cell(p.x, p.z); if (c >= 0 && !W.nav.blocked[c]) { u.x = p.x; u.z = p.z; break; } }
    } else if (o.k === 'cone') { emit('cone', { x: u.x, z: u.z, ang: e.ang, r: o.r, arc: o.arc, fx: e.fx, u: u.id }); hitCone(u, u.x, u.z, e.ang, o.r, o.arc, o.m * sk, effects(o)); }
    else if (o.k === 'circ') {
      let x = u.x, z = u.z;
      if (o.at === 'ponto') { x = e.px; z = e.pz; } else if (o.at === 'frente') { x += Math.sin(e.ang) * o.d; z += Math.cos(e.ang) * o.d; }
      if (o.delay && !e.ready) { S.queue.push({ ...e, at: S.now + o.delay, ready: true }); return emit('mark', { x, z, r: o.r, dur: o.delay, fx: e.fx, u: u.id }); }
      emit('boom', { x, z, r: o.r, fx: e.fx, u: u.id }); hitCone(u, x, z, 0, o.r, 7, o.m * sk, { ...effects(o), fx: x, fz: z });
    } else if (o.k === 'proj') {
      let ang = e.ang + (o.n > 1 && o.spread ? (e.i / (o.n - 1) - 0.5) * o.spread : 0), tgt = 0;
      if (o.homing) { const near = foes(u).filter((f) => sees(u, f) && dist(u, f) < 13).sort((a, b) => (a.kind === 'm') - (b.kind === 'm') || dist(u, a) - dist(u, b)); if (near.length) tgt = near[e.i % Math.min(near.length, 3)].id; }
      shoot(u, { ang, sp: o.sp, range: o.range, m: o.m * sk, w: o.w, pierce: o.pierce, boom: o.boom, homing: o.homing || 0, tgt, fx: e.fx, e: effects(o), skill: true });
    } else if (o.k === 'zona') {
      const x = o.at === 'eu' ? u.x : e.px, z = o.at === 'eu' ? u.z : e.pz;
      S.zones.push({ id: S.nextId++, by: u.id, x, z, r: o.r, until: S.now + o.dur, t0: S.now, tick: o.tick, next: S.now + 0.1, m: o.m * sk, follow: !!o.follow, fx: e.fx, e: effects(o, 'zona') });
    } else if (o.k === 'cura') heal(u, stats(u).maxHp * o.v);
    else if (o.k === 'buff') { u.fx[o.id] = { until: S.now + o.dur, v: o.v }; emit('buff', { u: u.id, id: o.id, dur: o.dur, fx: e.fx }); }
  }
  function dodge(u) {
    const cost = T.dodgeCost * (stats(u).stride ? 0.5 : 1);
    if (S.now < u.cd.dodge || on(u, 'stun') || (u.dash && !u.dash.push)) return false;
    if (u.vigor < cost) { if (u.human) log(u.id, 'Sem fôlego para esquivar.', 'warn'); return false; }
    u.vigor -= cost; u.cd.dodge = S.now + T.dodgeCd;
    const m = Math.hypot(u.in.mx, u.in.mz), a = m > 0.15 ? Math.atan2(u.in.mx, u.in.mz) : u.dir;
    u.swing = null; u.cast = null; u.act = null; u.rest = false; u.dir = a;
    u.dash = { vx: (Math.sin(a) * 4.3) / T.dodge, vz: (Math.cos(a) * 4.3) / T.dodge, t0: S.now, until: S.now + T.dodge, dodge: true };
    emit('dodge', { u: u.id, ang: a });
    return true;
  }

  /* ---------- mochila ---------- */
  function give(u, id, quiet) {
    const it = ITEMS[id], sl = slotOf(it), eq = sl && u.equip[sl] && ITEMS[u.equip[sl]];
    if (sl && !eq && it.t === 'armadura') { u.equip[sl] = id; touch(u); return true; }
    if (sl === 'arma' && eq && it.wt === eq.wt && it.r > eq.r) { u.equip.arma = id; touch(u); return true; }
    const st = u.inv.find((s) => s.id === id && s.n < STACK(id));
    if (st) { st.n++; u.v++; return true; }
    if (u.inv.length >= INV_CAP) { if (!u.human && dropJunk(u)) return give(u, id, quiet); return false; }
    u.inv.push({ id, n: 1 }); u.v++;
    return true;
  }
  function take(u, id) {
    const k = u.inv.findIndex((s) => s.id === id);
    if (k >= 0) { if (--u.inv[k].n <= 0) u.inv.splice(k, 1); u.v++; return true; }
    for (const s of SLOTS) if (u.equip[s] === id) { u.equip[s] = null; u.v++; return true; }
    return false;
  }
  function dropJunk(u) {
    const w = goals(u), need = new Set(w.want);
    const val = (s) => { const it = ITEMS[s.id]; return need.has(s.id) ? 50 : it.mid ? 40 : it.t === 'consumivel' ? 30 : it.t === 'arremesso' ? 25 : it.r * 8 + (it.t === 'material' ? 4 : 0); };
    const k = u.inv.map((s, i) => [val(s), i]).sort((a, b) => a[0] - b[0])[0];
    if (!k || k[0] >= 30) return false;
    u.inv.splice(k[1], 1); u.v++;
    return true;
  }
  function startCraft(u, ri) {
    const rec = RECIPES[ri]; if (!rec || on(u, 'stun') || !canCraft(owned(u), rec)) return false;
    let d = 1.1 + ITEMS[rec.out].r * 0.45;
    if (has(u, 'ferreiro')) d /= 2; if (AREAS[u.reg].forge) d /= 2;
    u.act = { k: 'forja', ri, t0: S.now, end: S.now + d }; u.rest = false; u.path = null;
    emit('forging', { u: u.id, d });
    return true;
  }
  function doCraft(u, ri) {
    const rec = RECIPES[ri]; if (!canCraft(owned(u), rec)) return;
    const out = ITEMS[rec.out], sl = slotOf(out);
    rec.ins.forEach((id) => take(u, id));
    if (sl && (!u.equip[sl] || (ITEMS[u.equip[sl]].r < out.r && (sl !== 'arma' || !u.human || ITEMS[u.equip[sl]].wt === out.wt)))) {
      const old = u.equip[sl]; u.equip[sl] = out.id; if (old && u.human) give(u, old, true);
    } else if (!give(u, out.id)) spill(u, [out.id]);
    if (u.pin === out.id) u.pin = null;
    touch(u); gainXp(u, 10 + out.r * 12);
    emit('craft', { u: u.id, id: out.id });
    if (u.human) log(u.id, `Você forjou ${out.n}.`, out.r >= 2 ? 'good' : '');
    else if (out.r === 4) log(0, `${u.name} forjou uma arma lendária: ${out.n}.`, 'warn');
  }
  function spill(u, items) { S.boxes.push({ id: S.nextId++, k: 'espolio', x: u.x, z: u.z, rot: R() * TAU, reg: u.reg, items: items.slice(), open: false, from: u.name, at: S.now }); }
  function useItem(u, i, ang, px, pz) {
    const s = u.inv[i]; if (!s || on(u, 'stun')) return;
    const it = ITEMS[s.id];
    if (it.t === 'arma' || it.t === 'armadura') return equip(u, i);
    if (S.now < u.cd.item) return;
    if (it.t === 'consumivel') {
      const st = stats(u), k = (has(u, 'herbalista') ? 1.4 : 1);
      if (it.hp && !it.vigor && u.hp >= st.maxHp - 1) { if (u.human) log(u.id, 'Sua vida já está cheia.', 'warn'); return; }
      take(u, s.id); u.cd.item = S.now + 1.2;
      const f = u.fx.cura, rest = f && f.until > S.now ? f.v * (f.until - S.now) : 0, dur = 3;
      if (it.hp) u.fx.cura = { until: S.now + dur, v: (it.hp * HPX * k + rest) / dur };
      u.vigor = Math.min(100, u.vigor + it.vigor * k);
      emit('eat', { u: u.id, id: it.id });
    } else if (it.t === 'arremesso') {
      const t = assist(u, ang, 10, ang == null ? 9 : 0.5);
      if (px == null) { if (t) { px = t.x + t.vx * 0.35; pz = t.z + t.vz * 0.35; } else { const a = ang ?? u.dir; px = u.x + Math.sin(a) * 6; pz = u.z + Math.cos(a) * 6; } }
      const d = Math.hypot(px - u.x, pz - u.z); if (d > 10) { px = u.x + ((px - u.x) / d) * 10; pz = u.z + ((pz - u.z) / d) * 10; }
      take(u, s.id); u.cd.item = S.now + 1; u.dir = Math.atan2(px - u.x, pz - u.z);
      const dl = 0.3 + Math.min(10, d) * 0.03;
      S.queue.push({ at: S.now + dl, u: u.id, bomb: { x: px, z: pz, r: it.id === 'bomba_brasa' ? 3 : 2.5, dmg: (it.dmg + u.level * 3) * HPX * 0.8, stun: it.stun ? 0.9 : 0, fx: it.id === 'bomba_brasa' ? 'brasa' : 'benta' } });
      emit('lob', { u: u.id, id: it.id, x: u.x, z: u.z, px, pz, dur: dl });
    } else if (it.t === 'armadilha') {
      if (S.traps.filter((t) => t.by === u.id).length >= 3) { if (u.human) log(u.id, 'Você já tem três armadilhas armadas.', 'warn'); return; }
      take(u, s.id); u.cd.item = S.now + 1;
      S.traps.push({ id: S.nextId++, by: u.id, x: u.x, z: u.z, k: it.id, dmg: (it.dmg + u.level * 3) * HPX * 0.8, bleed: it.bleed, at: S.now + 0.8 });
      emit('trapset', { u: u.id, x: u.x, z: u.z });
    }
  }
  function equip(u, i) {
    const s = u.inv[i], it = s && ITEMS[s.id], sl = it && slotOf(it); if (!sl) return;
    const old = u.equip[sl]; u.equip[sl] = it.id; u.inv.splice(i, 1);
    if (old) u.inv.push({ id: old, n: 1 });
    touch(u); emit('equip', { u: u.id });
  }

  /* ---------- recipientes ---------- */
  const nearBox = (u, r = 2.1) => { let b = null, bd = r; for (const x of S.boxes) { if (!x.items.length && x.open) continue; const d = dist(u, x); if (d < bd) { bd = d; b = x; } } return b; };
  const boxTime = (u, b) => (b.k === 'reliquia' ? T.relic : b.open ? 0.35 : T.search) * (has(u, 'saqueador') ? 0.6 : 1);
  function search(u, b) {
    if (!b || on(u, 'stun') || u.act || u.dash) return false;
    u.rest = false; u.path = null; u.swing = null; u.dir = angTo(u, b);
    u.act = { k: 'busca', box: b.id, t0: S.now, end: S.now + boxTime(u, b) };
    return true;
  }
  function loot(u, b) {
    if (!b.open) {
      b.open = true; u.vigor = Math.max(0, u.vigor - 2);
      if (b.k !== 'espolio') { gainXp(u, 7); if (has(u, 'saqueador') && R() < 0.4) b.items.push(wpick(AREAS[b.reg].loot)); }
      if (b.k === 'reliquia') { log(0, `${u.name} ficou com a relíquia.`, 'sys'); S.relic = null; gainXp(u, 40); }
    }
    const want = goals(u).want, got = [], rank = (id) => (want.includes(id) ? 10 : 0) + ITEMS[id].r + (ITEMS[id].t === 'consumivel' ? 1.5 : 0);
    const rest = [];
    for (const id of b.items.slice().sort((p, q) => rank(q) - rank(p))) (give(u, id) ? got : rest).push(id);
    b.items = rest;
    emit('loot', { u: u.id, box: b.id, items: got, want: got.filter((id) => want.includes(id)), full: rest.length });
    if (u.human && rest.length) log(u.id, 'Mochila cheia: parte ficou no lugar.', 'warn');
  }

  /* ---------- morte ---------- */
  function kill(u, by, cause) {
    if (!u.alive) return;
    if (by && by.kind === 'm' === false && by === u) by = null;
    u.alive = false; u.hp = 0; u.act = u.cast = u.swing = u.dash = null; u.diedAt = S.now;
    if (u.kind === 'm') {
      emit('death', { u: u.id, by: by ? by.id : 0, mon: true });
      if (by && by.kind === 'c') {
        const m = MONS[u.mon];
        gainXp(by, m.xp * (u.elite ? 1.6 : 1) * (has(by, 'rastreador') ? 1.5 : 1));
        let items = [wpick(m.drops)];
        if (R() < 0.45 || u.elite) items.push(wpick(m.drops));
        if (u.elite) items.push(pick(['runa', 'essencia', 'cristal', 'prata']));
        if (u.mon === 'wyrm') { items = ['escama', 'escama', 'estelar', 'elixir']; S.wyrmDead = true; log(0, `${by.name} abateu a Serpe do Abismo.`, 'sys'); }
        spill(u, items);
      }
      if (u.sp && u.mon !== 'wyrm' && S.areas[u.hreg] === 0) S.respawns.push({ ...u.sp, at: S.now + T.respawn });
      return;
    }
    const n = champs().length;
    u.rank = n + 1; u.by = by ? (by.kind === 'c' ? HEROES[by.hero].de : `de ${by.name}`) : cause === 'mist' ? 'da Névoa Cinzenta' : 'de uma criatura'; u.lifetime = S.now;
    if (by && by.kind === 'c') { by.kills++; gainXp(by, 60 + u.level * 18); heal(by, stats(by).maxHp * 0.15); }
    const how = cause === 'mist' ? 'foi consumido pela névoa' : by ? `caiu diante ${by.kind === 'c' ? HEROES[by.hero].de : `de ${by.name}`}` : 'caiu';
    log(0, `${u.name} ${how}. Restam ${n}.`, 'kill');
    emit('death', { u: u.id, by: by ? by.id : 0, left: n });
    const items = u.inv.flatMap((s) => Array(s.n).fill(s.id)).concat(SLOTS.map((s) => u.equip[s]).filter((id) => id && ITEMS[id].r > 0));
    if (items.length) spill(u, items.sort((a, b) => ITEMS[b].r - ITEMS[a].r).slice(0, 9));
    if (n === 1) { const w = champs()[0]; w.rank = 1; w.lifetime = S.now; S.over = true; S.winner = w.id; log(0, `${w.name} alcança a Última Chama.`, 'sys'); emit('end', { w: w.id }); }
  }

  /* ---------- névoa ---------- */
  function toll() {
    S.toll++;
    const gone = [];
    S.areas.forEach((a, i) => { if (a === 1) { S.areas[i] = 2; gone.push(i); } });
    if (gone.length) for (const u of all()) if (u.kind === 'm' && u.alive && S.areas[u.hreg] === 2) { u.alive = false; u.diedAt = S.now; emit('death', { u: u.id, by: 0, mon: true, mist: true }); }
    const rest = 16 - S.oi, k = rest > 2 ? 2 : rest === 2 ? 1 : 0, doom = [];
    for (let j = 0; j < k; j++) { const a = S.order[S.oi++]; S.areas[a] = 1; doom.push(a); }
    if (doom.length) {
      S.tollAt = S.now + T.tolls[Math.min(S.toll - 1, T.tolls.length - 1)];
      log(0, `O sino toca. A névoa vai tomar ${doom.map((a) => AREAS[a].n).join(' e ')}.`, 'mist');
      const open = S.areas.map((a, i) => (a === 0 ? i : -1)).filter((i) => i >= 0);
      placeRelic(pick(open));
      const o2 = open.filter((a) => a !== (S.relic && S.relic.reg) && a !== 15);
      S.infest = o2.length && open.length > 2 ? pick(o2) : -1;
      if (S.infest >= 0) W.camps.filter((c) => c.reg === S.infest).slice(0, 2).forEach((c) => { const ms = AREAS[S.infest].mons; addMon({ x: c.x + rnd(-2, 2), z: c.z + rnd(-2, 2), reg: S.infest, mon: pick(ms) }, true); });
    } else {
      const f = S.order[15], c = W.hubs[f];
      S.tollAt = Infinity; S.ring = { x: c.x, z: c.z, r: 30, r0: 30, t0: S.now, area: f };
      log(0, `Só resta ${AREAS[f].n}. A névoa fecha o cerco.`, 'mist');
    }
    emit('toll', { gone, doom, last: !doom.length });
  }
  function placeRelic(reg) {
    if (reg == null) return;
    if (S.relic) { const o = S.boxes.findIndex((b) => b.id === S.relic.id); if (o >= 0 && !S.boxes[o].open) S.boxes.splice(o, 1); }
    const h = W.hubs[reg]; let k = -1;
    for (let t = 0; t < 30 && k < 0; t++) { const a = R() * TAU, d = rnd(3, 9), c = W.nav.cell(h.x + Math.sin(a) * d, h.z + Math.cos(a) * d); if (c >= 0 && !W.nav.blocked[c] && W.reg[c] === reg) k = c; }
    if (k < 0) k = W.nav.nearestFree(h.x, h.z);
    const leg = S.toll >= 3 && R() < 0.35 + S.toll * 0.07;
    const items = leg ? [pick(['escama', 'estelar']), pick(['pocao_cura', 'talisma'])] : [pick(['talisma', 'lente', 'liga_prata', 'aco_frio', 'amalgama']), pick(['runa', 'essencia', 'cristal']), 'pocao_cura'];
    const b = { id: S.nextId++, k: 'reliquia', x: W.nav.cx(k), z: W.nav.cz(k), rot: 0, reg, items, open: false };
    S.boxes.push(b); S.relic = { id: b.id, x: b.x, z: b.z, reg };
    log(0, `Uma relíquia surgiu em ${AREAS[reg].n}.`, 'relic');
  }
  /* 0 seguro, 1 condenado, 2 na névoa */
  const mistAt = (x, z) => { if (S.ring && Math.hypot(x - S.ring.x, z - S.ring.z) > S.ring.r) return 2; const c = W.nav.cell(x, z); return c < 0 ? 0 : S.areas[W.reg[c]]; };

  /* ---------- criaturas ---------- */
  function monThink(u, dt) {
    const k = MKIT[u.mon];
    u.in.mx = u.in.mz = 0;
    if (u.wind) {
      const w = u.wind;
      if (S.now >= w.at) { u.wind = null; monHit(u, k.atk[w.i], w); }
      return;
    }
    let t = u.tgt ? U(u.tgt) : null;
    const home = Math.hypot(u.x - u.hx, u.z - u.hz), big = u.mon === 'wyrm';
    if (t && (!t.alive || dist(u, t) > 15 || home > (big ? 16 : 20) || on(t, 'intocavel'))) { t = null; u.tgt = 0; u.back = true; }
    if (!t && !u.back) { let bd = big ? 8.5 : 6.5; for (const id of S.champs) { const c = U(id); if (!c.alive || (c.bush >= 0 && c.seenUntil < S.now)) continue; const d = dist(u, c); if (d < bd) { bd = d; t = c; } } if (t) { u.tgt = t.id; emit('aggro', { u: u.id }); } }
    if (!t) {
      if (u.back) { if (home < 1.5) { u.back = false; } else return steer(u, u.hx, u.hz, 1); heal(u, u.maxHp * 0.12 * dt, false); return; }
      heal(u, u.maxHp * 0.04 * dt, false);
      if (S.now > u.wanderAt) { u.wanderAt = S.now + rnd(3, 8); const a = R() * TAU; u.wx = u.hx + Math.sin(a) * 3; u.wz = u.hz + Math.cos(a) * 3; }
      if (u.wx != null && Math.hypot(u.wx - u.x, u.wz - u.z) > 0.6) steer(u, u.wx, u.wz, 0.4);
      return;
    }
    const d = dist(u, t) - t.r;
    for (let i = k.atk.length - 1; i >= 0; i--) {
      const a = k.atk[i]; if (S.now < u.cds[i]) continue;
      const reach = a.k === 'proj' || a.k === 'poca' ? a.r : a.k === 'circ' ? a.r * 0.75 + (u.r > 1 ? 0.4 : 0) : a.k === 'sopro' ? a.r * 0.7 : a.r * 0.85 + (a.dash || 0);
      if (d > reach) continue;
      u.dir = angTo(u, t); u.cds[i] = S.now + a.cd * rnd(0.9, 1.2);
      for (let j = 0; j < u.cds.length; j++) if (j !== i) u.cds[j] = Math.max(u.cds[j], S.now + 0.9);
      u.wind = { i, t0: S.now, at: S.now + a.wind, ang: u.dir, x: a.k === 'poca' ? t.x : u.x, z: a.k === 'poca' ? t.z : u.z };
      emit('wind', { u: u.id, k: a.k, x: u.wind.x, z: u.wind.z, ang: u.dir, r: a.k === 'poca' ? a.area : a.r + (a.dash || 0), arc: a.arc, dur: a.wind, i });
      return;
    }
    const keep = k.atk[0].k === 'proj' ? 6 : k.atk[0].r * 0.7;
    if (d > keep) steer(u, t.x, t.z, 1); else u.dir = angTo(u, t);
  }
  function monHit(u, a, w) {
    const o = { ...effects(a, 'mon') };
    if (a.dash) push(u, w.ang, a.dash, 0.12);
    if (a.k === 'cone' || a.k === 'sopro') { emit(a.k === 'sopro' ? 'breath' : 'claw', { u: u.id, x: u.x, z: u.z, ang: w.ang, r: a.r, arc: a.arc }); hitCone(u, u.x, u.z, w.ang, a.r + (a.dash || 0), a.arc, a.m, o); }
    else if (a.k === 'circ') { emit('slam', { u: u.id, x: u.x, z: u.z, r: a.r }); hitCone(u, u.x, u.z, 0, a.r, 7, a.m, o); }
    else if (a.k === 'proj') shoot(u, { ang: w.ang, sp: a.sp, range: a.r + 5, m: a.m, w: a.w, homing: a.homing || 0, tgt: u.tgt, fx: u.mon, e: o });
    else if (a.k === 'poca') { emit('boom', { x: w.x, z: w.z, r: a.area, fx: 'lodo', u: u.id }); S.zones.push({ id: S.nextId++, by: u.id, x: w.x, z: w.z, r: a.area, until: S.now + a.dur, t0: S.now, tick: 0.5, next: S.now, m: a.m, follow: false, fx: 'lodo', e: { src: 'zona', slow: [0.3, 0.6] } }); }
  }

  /* ---------- movimento ---------- */
  /* Vai na direção de um ponto: em linha reta se houver passagem, por caminho calculado se não */
  function steer(u, x, z, f = 1, avoidMist = false) {
    const p = u.path, far = Math.hypot(x - u.x, z - u.z);
    if (far < 0.3) { u.in.mx = u.in.mz = 0; return true; }
    if (far < 14 && W.nav.clear(u.x, u.z, x, z)) { u.path = null; return go(u, x, z, f); }
    if (!p || Math.hypot(p.x - x, p.z - z) > 2.5 || S.now > p.at + 6) {
      const pts = W.nav.find(u.x, u.z, x, z, avoidMist ? (i) => (S.areas[W.reg[i]] === 2 ? 5 : S.areas[W.reg[i]] === 1 && S.tollAt - S.now < 10 ? 2 : 0) : null);
      if (!pts) { u.path = null; return go(u, x, z, f); }
      u.path = { x, z, at: S.now, pts, i: 0 };
    }
    const q = u.path, n = q.pts[q.i];
    if (Math.hypot(n[0] - u.x, n[1] - u.z) < 0.7 && q.i < q.pts.length - 1) q.i++;
    go(u, q.pts[q.i][0], q.pts[q.i][1], f);
    return false;
  }
  function go(u, x, z, f) { const d = Math.hypot(x - u.x, z - u.z) || 1; u.in.mx = ((x - u.x) / d) * f; u.in.mz = ((z - u.z) / d) * f; return false; }
  function move(u, dt) {
    const ox = u.x, oz = u.z;
    if (u.dash) {
      const d = u.dash;
      u.x += d.vx * dt; u.z += d.vz * dt;
      if (d.m) for (const f of foes(u)) if (!d.hits.includes(f.id) && dist(u, f) < d.w + f.r) { d.hits.push(f.id); rollHit(u, f, d.m, d.e); if (!u.dash) break; }
      if (u.dash && S.now >= d.until) u.dash = null;
    } else if (!on(u, 'stun') && !u.wind) {
      let { mx, mz } = u.in; const m = Math.hypot(mx, mz);
      if (m > 1) { mx /= m; mz /= m; }
      const s = speedOf(u);
      u.x += mx * s * dt; u.z += mz * s * dt;
      if (m > 0.1 && !u.swing && !u.cast) { const a = Math.atan2(mx, mz); u.dir += angDiff(u.dir, a) * Math.min(1, dt * 14); }
    }
    /* unidades não se atravessam */
    for (const f of all()) { if (f === u || !f.alive) continue; const dx = u.x - f.x, dz = u.z - f.z, m = (u.r + f.r) * 0.85, d2 = dx * dx + dz * dz; if (d2 < m * m && d2 > 1e-5) { const d = Math.sqrt(d2), k = ((m - d) / d) * (f.r > u.r * 1.4 ? 0.9 : 0.4); u.x += dx * k; u.z += dz * k; } }
    W.resolve(u, Math.min(u.r, 0.8));
    if (!W.walk(u.x, u.z)) { if (W.walk(u.x, oz)) u.z = oz; else if (W.walk(ox, u.z)) u.x = ox; else { u.x = ox; u.z = oz; if (!W.walk(ox, oz)) { const k = W.nav.nearestFree(ox, oz); if (k >= 0) { u.x += clamp(W.nav.cx(k) - ox, -0.2, 0.2); u.z += clamp(W.nav.cz(k) - oz, -0.2, 0.2); } } } }
    u.vx = (u.x - ox) / dt; u.vz = (u.z - oz) / dt;
    const c = W.nav.cell(u.x, u.z);
    if (c >= 0 && W.reg[c] !== u.reg) { u.reg = W.reg[c]; if (u.kind === 'c') { u.seen[u.reg] = true; if (u.human) emit('enter', { reg: u.reg }); } }
  }

  /* ---------- campeões ---------- */
  function champStep(u, dt) {
    const st = stats(u);
    if (u.human) {
      const m = Math.hypot(u.in.mx, u.in.mz);
      if (u.go) { if (u.manual) u.go = null; else if (steer(u, u.go.x, u.go.z, 1, true) || dist(u, u.go) < 1) { u.go = null; u.in.mx = u.in.mz = 0; } }
      else if (!u.manual) u.in.mx = u.in.mz = 0;
      if (m > 0.15 && u.act && u.manual) { u.act = null; }
      if (u.manual) u.rest = false;
    } else if (S.now >= u.ai.at) { u.ai.at = S.now + 0.14 + R() * 0.1; think(api, u); }
    if (on(u, 'stun')) return;
    if (u.cast && S.now >= u.cast.at) release(u);
    if (u.swing) { if (!u.swing.done && S.now >= u.swing.hit) landSwing(u); if (u.swing && S.now >= u.swing.end) u.swing = null; }
    else if (u.in.atk) attack(u);
    if (u.act && S.now >= u.act.end) {
      const a = u.act; u.act = null;
      if (a.k === 'forja') doCraft(u, a.ri);
      else { const b = S.boxes.find((x) => x.id === a.box); if (b) loot(u, b); }
    } else if (u.act && u.act.k === 'busca') { const b = S.boxes.find((x) => x.id === u.act.box); if (!b || dist(u, b) > 2.7 || (b.open && !b.items.length)) u.act = null; }
    const calm = S.now - u.fightAt > T.combat;
    u.vigor = Math.min(100, u.vigor + dt * (u.rest ? 9 : calm ? 5 : 3));
    if (u.rest) heal(u, st.maxHp * 0.035 * (AREAS[u.reg].sanctuary ? 1.7 : 1) * dt, false);
    const rg = (has(u, 'regen') ? 3.2 : 0) + st.regen * 1.2 + (calm ? 1.2 : 0);
    if (rg) heal(u, rg * dt, false);
    if (on(u, 'cura')) heal(u, u.fx.cura.v * dt, false);
  }
  function common(u) {
    const b = u.fx.bleed;
    if (b && b.until >= S.now && S.now >= b.next) { b.next += 1; hurt(u, b.d, U(b.by), { fixed: true, src: 'sangue' }); if (!u.alive) return; }
    if (u.kind === 'c' && S.now >= (u.mistTick || 0)) {
      u.mistTick = S.now + 0.5;
      if (mistAt(u.x, u.z) === 2) {
        const st = stats(u), d = Math.max(1, st.maxHp * (0.022 + S.toll * 0.002) * (1 - Math.min(0.8, st.mist)));
        u.hp -= d; u.rest = false; u.inMist = S.now; emit('mist', { u: u.id, d });
        if (u.hp <= 0) kill(u, S.now - u.fightAt < 6 ? U(u.lastBy) && U(u.lastBy).kind === 'c' && U(u.lastBy) : null, 'mist');
      }
    }
  }

  /* ---------- passo ---------- */
  function step(dt) {
    if (S.over) { S.now += dt; return; }
    S.now += dt;
    if (S.now >= S.tollAt) toll();
    if (S.ring) S.ring.r = Math.max(2.5, S.ring.r0 * (1 - (S.now - S.ring.t0) / T.ringTime));
    for (let i = S.respawns.length - 1; i >= 0; i--) { const r = S.respawns[i]; if (S.now >= r.at) { S.respawns.splice(i, 1); if (S.areas[r.reg] !== 2) addMon(r); } }
    for (const id of S.champs) {
      const u = U(id); if (!u.alive) continue;
      u.bush = -1; const bs = W.bushes; for (let i = 0; i < bs.length; i++) { const b = bs[i], dx = u.x - b.x, dz = u.z - b.z; if (dx * dx + dz * dz < b.r * b.r) { u.bush = i; break; } }
      champStep(u, dt); if (u.alive) { move(u, dt); common(u); }
      if (S.over) return;
    }
    for (const u of all()) {
      if (u.kind !== 'm') continue;
      if (!u.alive) { if (S.now - u.diedAt > 4) delete S.units[u.id]; continue; }
      if (!u.tgt && !u.back && !S.champs.some((id) => { const c = U(id); return c.alive && Math.abs(c.x - u.x) < 26 && Math.abs(c.z - u.z) < 26; })) continue; // longe de todos: dorme
      if (!on(u, 'stun')) monThink(u, dt); else u.in.mx = u.in.mz = 0;
      move(u, dt); common(u);
    }
    if (S.queue.length) { const due = S.queue.filter((e) => e.at <= S.now); if (due.length) { S.queue = S.queue.filter((e) => e.at > S.now); for (const e of due) e.bomb ? bomb(e) : runOp(e); } }
    projStep(dt); zoneStep(); trapStep();
  }
  function bomb(e) { const u = U(e.u), b = e.bomb; emit('boom', { x: b.x, z: b.z, r: b.r, fx: b.fx, u: u.id }); hitCone(u, b.x, b.z, 0, b.r, 7, 0, { each: (f) => hurt(f, b.dmg, u, { fixed: true, src: 'hab', stun: b.stun }) }); }
  function projStep(dt) {
    for (let i = S.proj.length - 1; i >= 0; i--) {
      const p = S.proj[i], by = U(p.by); let gone = !by;
      const n = Math.max(1, Math.ceil((p.sp * dt) / 0.4));
      for (let s = 0; s < n && !gone; s++) {
        const q = dt / n;
        if (p.homing) { const t = U(p.tgt); if (t && t.alive && !on(t, 'intocavel')) p.ang += clamp(angDiff(p.ang, Math.atan2(t.x - p.x, t.z - p.z)), -p.homing * q, p.homing * q); }
        p.x += Math.sin(p.ang) * p.sp * q; p.z += Math.cos(p.ang) * p.sp * q; p.left -= p.sp * q;
        if (p.left <= 0) gone = true;
        else if (!(p.w > 2) && W.shotBlocked(p.x, p.z)) { gone = true; emit('thud', { x: p.x, z: p.z, y: p.y, fx: p.fx }); }
        else for (const f of all()) {
          if (!f.alive || f.id === p.by || p.hits.includes(f.id) || (by.kind === 'm' && f.kind === 'm')) continue;
          if (Math.hypot(f.x - p.x, f.z - p.z) > p.w + f.r) continue;
          if (immune(f)) { p.hits.push(f.id); emit('miss', { u: f.id }); continue; }
          p.hits.push(f.id);
          if (p.boom) { gone = true; break; }
          let m = p.m; const o = { ...(p.e || { src: 'arma' }), fx: p.x - Math.sin(p.ang) * 3, fz: p.z - Math.cos(p.ang) * 3 };
          const k = by.kind === 'c' && stats(by).k;
          if (p.basic && k && k.opener && by.open !== f.id) { m *= k.opener; by.open = f.id; }
          rollHit(by, f, m, o); if (p.basic) mastery(by);
          if (!p.pierce) { gone = true; break; }
        }
      }
      if (gone) { S.proj.splice(i, 1); if (p.boom && by) { emit('boom', { x: p.x, z: p.z, r: p.boom, fx: p.fx, u: p.by }); hitCone(by, p.x, p.z, 0, p.boom, 7, p.m, p.e || {}); } else emit('pend', { p: p.id, x: p.x, z: p.z, y: p.y, fx: p.fx }); }
    }
  }
  function zoneStep() {
    for (let i = S.zones.length - 1; i >= 0; i--) {
      const z = S.zones[i], by = U(z.by);
      if (!by || S.now > z.until || (z.follow && !by.alive)) { S.zones.splice(i, 1); continue; }
      if (z.follow) { z.x = by.x; z.z = by.z; }
      if (S.now >= z.next) { z.next += z.tick; hitCone(by, z.x, z.z, 0, z.r, 7, z.m, z.e); }
    }
  }
  function trapStep() {
    for (let i = S.traps.length - 1; i >= 0; i--) {
      const t = S.traps[i]; if (S.now < t.at) continue;
      const u = all().find((x) => x.alive && x.id !== t.by && Math.hypot(x.x - t.x, x.z - t.z) < 0.9 + x.r * 0.5 && !immune(x));
      if (!u) continue;
      S.traps.splice(i, 1); const by = U(t.by);
      emit('snap', { x: t.x, z: t.z, u: u.id });
      if (by.human) log(by.id, `Sua armadilha prendeu ${u.name}.`, 'good'); if (u.human) log(u.id, `Você pisou numa armadilha ${HEROES[by.hero].de}!`, 'warn');
      hurt(u, t.dmg, by, { fixed: true, src: 'hab', stun: 1.1, bleed: t.bleed || 0 });
    }
  }

  /* ---------- comandos do jogador ---------- */
  function cmd(c, a = {}) {
    const u = U(S.me); if (!u || !u.alive || S.over) return false;
    switch (c) {
      case 'mover': u.in.mx = a.x; u.in.mz = a.z; u.manual = Math.hypot(a.x, a.z) > 0.12; return true;
      case 'atacar': u.in.atk = a.on; u.in.ang = a.ang ?? null; return true;
      case 'hab': return cast(u, a.slot, a.ang, a.px, a.pz);
      case 'esquivar': return dodge(u);
      case 'vasculhar': return search(u, a.box ? S.boxes.find((b) => b.id === a.box && dist(u, b) < 2.4) : nearBox(u));
      case 'forjar': return startCraft(u, a.ri);
      case 'usar': return useItem(u, a.i, a.ang, a.px, a.pz);
      case 'largar': { const s = u.inv[a.i]; if (s) { spill(u, Array(s.n).fill(s.id)); S.boxes[S.boxes.length - 1].open = true; u.inv.splice(a.i, 1); u.v++; } return true; }
      case 'fixar': u.pin = u.pin === a.id ? null : a.id; u.v++; return true;
      case 'descansar': if (S.now - u.fightAt < 2.5) { log(u.id, 'Não dá para descansar no meio da luta.', 'warn'); return false; } u.rest = !u.rest; u.act = null; u.go = null; return true;
      case 'ir': u.go = { x: a.x, z: a.z }; u.path = null; u.rest = false; u.act = null; return true;
      default: return false;
    }
  }

  const api = { S, W, R, rnd, pick, U, all, champs, stats, on, sees, foes, steer, go, cast, dodge, search, useItem, startCraft, mistAt, lead, lv, log, abilityOf, has };
  return { S, W, step, cmd, stats, on, sees, addChamp, log, nearBox, mistAt, speedOf, champs, U, has, abilityOf, drain: () => ev.splice(0), unit: U };
}
