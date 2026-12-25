/* Animação por código: cada estado define ângulos-alvo para os ossos e a pose corre atrás deles.
   As transições saem de graça e nada precisa de arquivo de animação. */
import { clamp, lerp, smooth, angDiff } from '../core/util.js';
const S = Math.sin, C = Math.cos, ease = (t) => t * t * (3 - 2 * t), out = (t) => 1 - (1 - t) ** 3;
const POLE = { machado: 1, lanca: 1, cajado: 1 };

/* st: { v, rel, wt, swing:{p,hit,combo}, cast:{p,aim}, act, stun, rest, dodge, dead, wind:{p,i}, time } */
export function animate(ch, dt, st) {
  const P = {}, set = (b, x = 0, y = 0, z = 0) => (P[b] = [x, y, z]);
  ch.phase = (ch.phase || Math.random() * 6) + st.v * dt * (ch.kind === 'human' ? 1.75 / ch.scale : 2.2 / ch.scale);
  const f = ch.phase, t = st.time + ch.g.id * 1.7, mv = clamp(st.v / 5, 0, 1.2);
  let rootY = 0, tilt = 0, roll = 0, k = 14, spin = 0;
  if (ch.kind === 'human') {
    const back = C(st.rel || 0), side = S(st.rel || 0), sw = S(f), cw = C(f), wt = st.wt, ghost = ch.id === 'espectro';
    const br = S(t * 1.7) * 0.025;
    set('hips', 0, sw * 0.1 * mv, 0); set('chest', 0.05 + 0.13 * mv * back + br, -sw * 0.2 * mv, -side * 0.08 * mv); set('head', -0.05 - 0.08 * mv, sw * 0.08 * mv, 0);
    set('ulR', -sw * 0.78 * mv * back, 0, sw * 0.4 * side * mv); set('ulL', sw * 0.78 * mv * back, 0, -sw * 0.4 * side * mv);
    set('llR', Math.max(0, cw) * 1.15 * mv + 0.05); set('llL', Math.max(0, -cw) * 1.15 * mv + 0.05);
    set('uaL', sw * -0.6 * mv + br, 0, 0.12); set('faL', -0.25 - 0.5 * mv); set('haL', 0, 0, 0);
    if (POLE[wt]) { set('uaR', -0.3 + sw * 0.18 * mv, 0, -0.22); set('faR', -1.0); set('haR', -0.3); }
    else if (wt === 'arco') { set('uaR', -0.55 + sw * 0.1 * mv, 0, 0.22); set('faR', -1.05); set('haR', 1.35); set('uaL', -0.75, 0, -0.25); set('faL', -0.95); }
    else { set('uaR', sw * 0.5 * mv, 0, -0.16); set('faR', -0.45 - 0.35 * mv); set('haR', 0.15); }
    set('cA', 0.08 + mv * 0.42 + S(t * 2.1) * 0.03, side * 0.1); set('cB', 0.05 + mv * 0.24 + S(t * 2.6 + 1) * (0.04 + mv * 0.09)); set('cC', mv * 0.16 + S(t * 3.1 + 2) * (0.05 + mv * 0.13));
    set('xA', -0.1 + S(t * 2) * 0.06, S(t * 1.6) * 0.18 + sw * 0.2 * mv); set('xB', mv * 0.25, S(t * 1.6 + 0.8) * 0.2); set('xC', 0, S(t * 1.6 + 1.6) * 0.22);
    rootY = Math.abs(cw) * 0.06 * mv - 0.02 * mv;
    if (ghost) { rootY = 0.18 + S(t * 1.8) * 0.08; set('ulR'); set('ulL'); set('uaR', -0.5 + S(t * 1.4) * 0.15, 0, -0.35); set('uaL', -0.5 + S(t * 1.4 + 1) * 0.15, 0, 0.35); set('faR', -0.7); set('faL', -0.7); set('xA', 0.15 + mv * 0.5); set('chest', 0.1 + mv * 0.25); }
    if (st.low) { set('chest', 0.35, 0, S(t * 1.5) * 0.04); set('head', 0.1); }
    if (st.rest) { rootY = -0.42; set('ulR', -1.75, 0, -0.2); set('llR', 1.9); set('ulL', -0.35, 0, 0.1); set('llL', 1.75); set('chest', 0.2 + S(t * 1.3) * 0.03); set('head', 0.15); set('uaR', -0.7, 0, 0); set('faR', -0.9); set('haR', POLE[wt] ? 0.1 : 0.9); set('uaL', -0.4, 0, 0.1); set('faL', -1); }
    if (st.act === 'busca') { rootY = -0.36; k = 11; set('ulR', -1.6, 0, -0.1); set('llR', 1.8); set('ulL', -0.3); set('llL', 1.7); set('chest', 0.62); set('head', 0.05, S(t * 5) * 0.12); const q = S(t * 11) * 0.35; set('uaR', -1.1 + q, 0, 0.1); set('faR', -0.6); set('haR', 0.8); set('uaL', -1.1 - q, 0, -0.1); set('faL', -0.6); }
    if (st.act === 'forja') { const q = (t * 2.4) % 1, h = q < 0.65 ? ease(q / 0.65) : 1 - out((q - 0.65) / 0.35); k = 22; rootY = -0.08; set('chest', 0.42 - h * 0.25, -0.15); set('head', 0.2); set('uaR', -0.6 - h * 1.7, 0, 0.05); set('faR', -0.55 - h * 0.7); set('haR', 0.5); set('uaL', -0.85, 0, -0.15); set('faL', -0.7); set('ulR', -0.35); set('llR', 0.55); set('ulL', 0.15); set('llL', 0.35); }
    if (st.swing) {
      const { p, hit, combo } = st.swing, w = p < hit ? ease(p / hit) : 1, h = p < hit ? 0 : out(clamp((p - hit) / 0.2, 0, 1)), r = p > hit + 0.32 ? ease(clamp((p - hit - 0.32) / (0.68 - hit), 0, 1)) : 0, L = (a, b, c) => lerp(lerp(a, b, h), c, r) * w;
      k = 40; const dirc = combo === 1 ? -1 : 1;
      if (wt === 'lanca') { set('chest', L(0.05, 0.3, 0.1), L(-0.75, 0.45, 0)); set('uaR', L(-0.7, -1.5, -0.4), 0, L(-0.5, 0.1, -0.2)); set('faR', L(-1.7, -0.05, -0.9)); set('haR', L(2.3, 1.5, 0)); set('uaL', L(-1.3, -0.4, 0), 0, L(-0.3, 0.3, 0.1)); set('faL', -0.4); }
      else if (wt === 'martelo' || (wt === 'espada' && combo === 2)) { set('chest', L(-0.3, 0.6, 0.1), L(-0.3, 0.2, 0)); set('uaR', L(-2.95, -0.75, -0.2), 0, L(-0.1, 0.15, -0.1)); set('faR', L(-1.0, -0.1, -0.5)); set('haR', L(-0.2, 1.15, 0.2)); set('uaL', L(-2.6, -0.7, 0), 0, L(-0.2, -0.2, 0.1)); set('faL', L(-0.9, -0.3, -0.3)); }
      else if (wt === 'arco') { set('uaR', L(-1.45, -1.35, -0.6), 0, 0.3); set('faR', L(-0.3, -0.75, -1.0)); set('haR', L(1.7, 1.75, 1.35)); set('uaL', L(-1.45, -1.4, -0.7), 0, -0.35); set('faL', L(-0.35, -0.7, -0.9)); set('chest', L(0.1, -0.12, 0.05), 0.0); set('head', 0.05); }
      else if (wt === 'cajado') { set('chest', L(-0.22, 0.32, 0.05), L(-0.4, 0.35, 0)); set('uaR', L(-2.3, -1.45, -0.3), 0, L(-0.35, 0.15, -0.2)); set('faR', L(-0.9, -0.1, -1.0)); set('haR', L(0.3, 0.5, -0.3)); set('uaL', L(-0.9, -1.3, 0), 0, L(0.4, 0.1, 0.1)); }
      else if (wt === 'adaga') { const s = dirc; set('chest', 0.25, L(-0.55 * s, 0.7 * s, 0)); set('uaR', L(-1.1, -1.5, -0.2), 0, L(-1.1 * s, 0.75 * s, -0.1)); set('faR', L(-1.4, -0.2, -0.6)); set('haR', L(0.6, 1.3, 0.2)); set('uaL', -0.7, 0, 0.2); set('faL', -1.3); }
      else { const big = wt === 'machado' ? 1.25 : 1; set('chest', 0.18, L(-0.75 * dirc, 0.85 * dirc, 0) * big); set('hips', 0, L(-0.2 * dirc, 0.25 * dirc, 0)); set('uaR', L(-1.35, -1.45, -0.2), 0, L(-1.35 * dirc - (dirc < 0 ? 0.25 : 0), 0.95 * dirc, -0.15) * (big > 1 ? 0.9 : 1)); set('faR', L(-0.75, -0.12, -0.5)); set('haR', L(0.8, 1.35, 0.2)); set('uaL', wt === 'machado' ? L(-1.2, -1.1, 0) : 0.2, 0, wt === 'machado' ? -0.2 : 0.45); set('faL', -0.6); }
      if (mv < 0.3) { set('ulR', 0.3); set('ulL', -0.45); set('llL', 0.5); set('llR', 0.2); rootY = -0.06; }
    }
    if (st.cast) {
      const p = st.cast.p, h = out(clamp((p - 0.55) / 0.45, 0, 1)); k = 30;
      if (st.cast.aim === 'eu') { set('chest', lerp(0.3, -0.25, h)); set('head', -0.3 * h); set('uaR', lerp(-0.4, -1.9, h), 0, lerp(0.4, -0.9, h)); set('uaL', lerp(-0.4, -1.9, h), 0, lerp(-0.4, 0.9, h)); set('faR', -0.4); set('faL', -0.4); }
      else { set('chest', lerp(-0.15, 0.35, h), lerp(0.5, -0.25, h)); set('uaL', lerp(-2.3, -1.5, h), 0, lerp(0.4, 0, h)); set('faL', lerp(-1.2, 0, h)); set('uaR', lerp(-0.5, 0.3, h), 0, -0.3); }
    }
    if (st.leap) { k = 26; set('chest', 0.65); set('uaR', -1.5, 0, -0.3); set('uaL', -1.5, 0, 0.3); set('ulR', 0.7); set('ulL', -0.8); set('llL', 1.1); rootY = 0.18; }
    if (st.wind) { const p = ease(clamp(st.wind.p, 0, 1)); k = 20; if (st.wind.k === 'circ') { set('uaR', -2.9 * p, 0, -0.2); set('uaL', -2.9 * p, 0, 0.2); set('chest', -0.35 * p); rootY = 0.05 * p; } else if (st.wind.k === 'proj' || st.wind.k === 'poca') { set('uaR', -1.9 * p, 0, -0.6 * p); set('uaL', -1.9 * p, 0, 0.6 * p); set('chest', -0.3 * p); } else { set('uaR', -2.2 * p, 0, -0.9 * p); set('chest', -0.1, -0.7 * p); set('faR', -0.9); } }
    else if (st.hitp) { const h = st.hitp; k = 45; if (st.hitk === 'circ') { set('uaR', -0.7); set('uaL', -0.7); set('chest', 0.75); rootY = -0.12; } else if (st.hitk === 'proj' || st.hitk === 'poca') { set('uaR', -1.4); set('uaL', -1.4); set('chest', 0.35); } else { set('uaR', -1.2, 0, 0.9); set('chest', 0.35, 0.8); set('faR', -0.1); } }
    if (st.stun) { k = 10; set('chest', 0.3 + S(t * 4) * 0.06, 0, C(t * 4) * 0.08); set('head', 0.4, S(t * 4) * 0.3, 0); set('uaR', 0.1, 0, -0.1); set('uaL', 0.1, 0, 0.1); set('faR', -0.1); set('faL', -0.1); }
    if (st.dodge != null) { spin = ease(clamp(st.dodge, 0, 1)) * 6.283; k = 35; set('chest', 0.9); set('head', 0.5); set('ulR', -1.9); set('ulL', -1.9); set('llR', 2.0); set('llL', 2.0); set('uaR', -0.9); set('uaL', -0.9); set('faR', -1.4); set('faL', -1.4); rootY = -0.1 + S(clamp(st.dodge, 0, 1) * 3.14) * 0.25; }
    if (st.dead != null) { const p = out(clamp(st.dead / 0.55, 0, 1)); tilt = -1.5 * p; rootY = -0.62 * p + S(p * 3.14) * 0.15; k = 12; set('uaR', -0.4, 0, -1.2); set('uaL', -0.3, 0, 1.1); set('head', -0.3, 0.4); set('ulR', -0.3); set('llR', 0.6); set('ulL', 0.1); }
  } else if (ch.kind === 'beast') {
    const a = S(f), b = S(f + 3.14 * 0.85), g = mv;
    set('hips', S(f * 1) * 0.12 * g); set('chest', S(f + 1) * -0.14 * g + S(t * 2) * 0.02); set('head', 0.1 - 0.15 * g + S(t * 2.2) * 0.04, S(t * 0.9) * 0.2 * (1 - g)); set('jaw', 0.12 + S(t * 3) * 0.05);
    set('fR', a * 0.85 * g); set('fL', S(f + 0.5) * 0.85 * g); set('bR', b * 0.85 * g); set('bL', S(f + 3.1) * 0.85 * g); set('fR2', Math.max(0, C(f)) * -0.8 * g * -1); set('fL2', Math.max(0, C(f + 0.5)) * 0.8 * g); set('bR2', Math.max(0, C(f + 2.7)) * 0.7 * g); set('bL2', Math.max(0, C(f + 3.1)) * 0.7 * g);
    set('xA', 0.2, S(t * 5) * 0.25); set('xB', 0.1, S(t * 5 + 1) * 0.3); rootY = Math.abs(S(f)) * 0.08 * g;
    if (st.wind) { const p = st.wind.p; k = 16; rootY = -0.12 * p; set('hips', -0.18 * p); set('chest', 0.2 * p); set('head', -0.35 * p); set('jaw', 0.55 * p); } else if (st.hitp) { k = 45; set('hips', -0.3); set('fR', -1.2); set('fL', -1.2); set('jaw', 0.05); rootY = 0.16; }
    if (st.stun) set('head', 0.5, S(t * 5) * 0.3); if (st.dead != null) { roll = 1.5 * out(clamp(st.dead / 0.4, 0, 1)); rootY = -0.1; }
  } else if (ch.kind === 'spider') {
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const n = (s < 0 ? 'R' : 'L') + i, q = S(f * 1.3 + i * 1.57 + (s > 0 ? 3.14 : 0)); set('l' + n, 0, q * 0.35 * mv, s * Math.max(0, C(f * 1.3 + i * 1.57 + (s > 0 ? 3.14 : 0))) * 0.35 * mv); set('m' + n, 0, 0, S(t * 2 + i) * 0.04); }
    set('chest', S(t * 1.6) * 0.05); rootY = S(t * 1.6) * 0.03; if (st.wind) { const p = st.wind.p; for (const n of ['R0', 'L0']) set('l' + n, -0.9 * p); set('hips', -0.25 * p); rootY = 0.08 * p; k = 18; } else if (st.hitp) { k = 45; set('hips', 0.25); for (const n of ['R0', 'L0']) set('l' + n, 0.5); }
    if (st.dead != null) { const p = clamp(st.dead / 0.5, 0, 1); roll = 3.14 * ease(p); rootY = 0.9 * p; for (let i = 0; i < 4; i++) for (const s of ['R', 'L']) set('m' + s + i, 0, 0, s === 'R' ? -1.2 : 1.2); }
  } else {
    set('hips', 0, S(t * 0.8) * 0.06); set('s1', S(t * 0.9) * 0.05, S(t * 0.8 + 0.6) * 0.1); set('s2', S(t * 0.9 + 0.7) * 0.06, S(t * 0.8 + 1.2) * 0.12); set('s3', S(t * 0.9 + 1.4) * 0.07, S(t * 0.8 + 1.8) * 0.12); set('head', S(t * 0.9 + 2) * 0.06, S(t * 0.8 + 2.2) * 0.14); set('jaw', 0.12 + S(t * 1.8) * 0.06);
    const fl = S(t * (mv > 0.1 ? 6 : 1.6)); set('wR', 0, 0, -0.15 + fl * 0.25); set('wL', 0, 0, 0.15 - fl * 0.25); set('wR2', 0, 0.1, fl * 0.2); set('wL2', 0, -0.1, -fl * 0.2); for (let i = 1; i < 4; i++) set('t' + i, 0, S(t * 1.3 - i * 0.8) * 0.25);
    rootY = Math.abs(S(f)) * 0.08 * mv;
    if (st.wind) { const p = ease(clamp(st.wind.p, 0, 1)); k = 10; if (st.wind.k === 'circ') { set('wR', 0, 0, -0.9 * p); set('wL', 0, 0, 0.9 * p); set('s1', -0.35 * p); set('hips', -0.2 * p); rootY = 0.35 * p; } else { set('s1', -0.3 * p); set('s2', -0.4 * p); set('s3', -0.15 * p); set('head', 0.5 * p); set('jaw', 0.75 * p); } }
    else if (st.hitp) { k = 26; if (st.hitk === 'circ') { set('wR', 0, 0, 0.6); set('wL', 0, 0, -0.6); set('t1', 0, 1.4); set('t2', 0, 0.8); } else { set('s1', 0.45); set('s2', 0.6); set('s3', 0.35); set('head', st.hitk === 'sopro' ? -0.4 : -0.7); set('jaw', st.hitk === 'sopro' ? 0.9 : 0.1); } }
    if (st.dead != null) { k = 3; set('s1', 0.8); set('s2', 0.9); set('s3', 0.6); set('head', 0.3); set('wR', 0, 0, 0.8); set('wL', 0, 0, -0.8); }
  }
  const a = 1 - Math.exp(-k * dt), pose = ch.pose;
  for (const n in ch.bones) { const b = ch.bones[n], T = P[n] || [0, 0, 0], c = pose[n] || (pose[n] = [0, 0, 0]); for (let i = 0; i < 3; i++) c[i] += (T[i] - c[i]) * a; b.rotation.set(c[0], c[1], c[2]); }
  ch.rootY = lerp(ch.rootY || 0, rootY, a); ch.tilt = lerp(ch.tilt || 0, tilt, a); ch.roll = lerp(ch.roll || 0, roll, a);
  const I = ch.inner; I.rotation.set(ch.tilt + spin, 0, ch.roll); I.position.y = ch.rootY * ch.scale;
  if (spin) { const h = 0.75 * ch.scale; I.position.y += h * (1 - C(spin)); I.position.z = -S(spin) * h; } else I.position.z = 0;
}
