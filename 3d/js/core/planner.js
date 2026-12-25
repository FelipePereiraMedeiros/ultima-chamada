/* Planejador de forja: o que falta para uma peça, que passo já dá para fazer e o que perseguir em seguida.
   Usado tanto pelos adversários quanto pelo painel de objetivo do jogador. */
import { ITEMS, RECIPES, SLOTS } from './data.js';

const isSwap = (r) => { const a = ITEMS[r.out], b = ITEMS[r.ins[0]]; return a.t === 'arma' && b.t === 'arma' && a.r === b.r; };
RECIPES.forEach((r, i) => { r.i = i; r.swap = isSwap(r); });
export const BY_OUT = {};
RECIPES.forEach((r) => { if (!r.swap) (BY_OUT[r.out] = BY_OUT[r.out] || []).push(r); });
export const slotOf = (it) => (it.t === 'arma' ? 'arma' : it.t === 'armadura' ? it.slot : null);

export function owned(u) {
  const c = {};
  for (const s of u.inv) c[s.id] = (c[s.id] || 0) + s.n;
  for (const s of SLOTS) if (u.equip[s]) c[u.equip[s]] = (c[u.equip[s]] || 0) + 1;
  return c;
}
export function canCraft(own, rec) {
  const [a, b] = rec.ins;
  return a === b ? own[a] > 1 : own[a] > 0 && own[b] > 0;
}

/* Resolve a árvore de uma peça a partir do que se tem. Devolve materiais que faltam e o primeiro passo possível. */
export function solve(own0, id) {
  const walk = (want, own, depth) => {
    if (own[want] > 0) { own[want]--; return { raws: [], step: null }; }
    const recs = BY_OUT[want];
    if (!recs || depth > 6) return { raws: [want], step: null };
    let best = null;
    for (const r of recs) {
      const o = { ...own }, ready = canCraft(o, r);
      let raws = [], step = null;
      for (const k of r.ins) { const t = walk(k, o, depth + 1); raws = raws.concat(t.raws); if (step == null) step = t.step; }
      if (ready) step = r.i;
      if (!best || raws.length < best.raws.length) best = { raws, step, o };
    }
    Object.assign(own, best.o);
    return best;
  };
  const own = { ...own0 };
  own[id] = 0; // o alvo em si não conta como já feito
  const t = walk(id, own, 0);
  return { out: id, raws: t.raws, step: t.step };
}

const cache = new WeakMap();
/* Objetivos do momento: arma (com rota alternativa) e proteção */
export function goals(u) {
  const c = cache.get(u);
  if (c && c.v === u.v && c.pin === u.pin) return c;
  const own = owned(u), res = { v: u.v, pin: u.pin, weapon: null, alt: null, armor: null, pinned: null };
  if (u.pin && !own[u.pin]) res.pinned = solve(own, u.pin);
  const cur = ITEMS[u.equip.arma];
  if (cur) {
    const outs = [...new Set(RECIPES.filter((r) => r.ins[0] === cur.id && ITEMS[r.out].t === 'arma' && ITEMS[r.out].r > cur.r).map((r) => r.out))];
    const opts = outs.map((o) => solve(own, o)).sort((a, b) => a.raws.length - b.raws.length);
    res.weapon = opts[0] || null; res.alt = opts[1] || null;
  }
  const left = { ...own };
  if (res.weapon) for (const r of BY_OUT[res.weapon.out]) for (const k of r.ins) if (ITEMS[k].mid && left[k]) left[k]--;
  let bs = 1e9;
  for (const id in BY_OUT) {
    const it = ITEMS[id];
    if (it.t !== 'armadura' || own[id]) continue;
    const eq = u.equip[it.slot] && ITEMS[u.equip[it.slot]];
    if (eq && it.r <= eq.r) continue;
    const s = solve(left, id), sc = s.raws.length * 10 + (eq ? 6 : 0) - it.r;
    if (sc < bs) { bs = sc; res.armor = s; }
  }
  res.list = [res.pinned, res.weapon, res.armor].filter(Boolean);
  res.want = [...new Set(res.list.flatMap((g) => g.raws).concat(res.alt && !res.pinned ? res.alt.raws : []))];
  cache.set(u, res);
  return res;
}
/* Receitas possíveis agora */
export const craftable = (u) => { const own = owned(u); return RECIPES.filter((r) => canCraft(own, r)); };
