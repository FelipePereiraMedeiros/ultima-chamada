/* Animação por código. Cada estado define ângulos-alvo; cada osso persegue o seu com uma mola própria,
   então braços passam do ponto e voltam, a capa atrasa e a cabeça assenta por último. Nenhum arquivo de animação. */
import { clamp, lerp, smooth, angDiff } from '../core/util.js';
import { presenca, pes, pousa, folego } from './gestos.js';
const S = Math.sin, C = Math.cos, ease = (t) => t * t * (3 - 2 * t), out = (t) => 1 - (1 - t) ** 3, hump = (t) => S(clamp(t, 0, 1) * Math.PI);
const POLE = { machado: 1, lanca: 1, cajado: 1 };

/* jeito de andar: passo, balanço vertical, gingado do quadril, inclinação do tronco, abertura dos braços, cabeça */
const G0 = { stride: 1, bob: 1, hip: 1, lean: 0, open: 0, head: 0, br: 1 };
const GAIT = {
  criatura: { stride: 0.86, bob: 1.5, hip: 1.5, lean: 0.1, open: 0.2, head: 0.1, br: 1.5 }, mumia: { stride: 0.72, bob: 0.6, hip: 0.6, lean: -0.02, open: 0.04, br: 0.4 }, dracula: { stride: 0.76, bob: 0.4, hip: 0.5, lean: -0.08, open: 0.05, head: -0.05, br: 0.8 },
  lobisomem: { stride: 1.2, bob: 1.5, hip: 1.2, lean: 0.3, open: 0.26, head: -0.24, br: 1.8 }, sereia: { stride: 0.5, bob: 0.5, hip: 2.4, lean: -0.03, open: 0.1, br: 1 }, helsing: { stride: 1.05, bob: 1, hip: 0.9, lean: 0.05, open: 0.08, head: 0.05, br: 1 },
  fantasma: { stride: 0.95, bob: 0.7, hip: 0.8, lean: -0.05, open: 0.02, head: -0.03, br: 0.9 }, medusa: { stride: 0.8, bob: 0.8, hip: 2, lean: -0.03, open: 0.08, br: 1 }, morgana: { stride: 0.8, bob: 0.45, hip: 1.3, lean: -0.02, open: 0.14, br: 1 }, noiva: { stride: 0.7, bob: 0.4, hip: 0.8, lean: 0.02, open: 0.05, head: 0.05, br: 0.7 },
  ogro: { stride: 0.85, bob: 1.6, hip: 1.6, lean: 0.12, open: 0.15, br: 1.6 }, troll: { stride: 0.75, bob: 1.8, hip: 2, lean: 0.1, open: 0.2, br: 1.8 }, golem: { stride: 0.7, bob: 1.2, hip: 1.2, br: 0.1 }, esqueleto: { stride: 1.05, bob: 1.3, hip: 1.4, lean: 0.12, open: 0.1, br: 0.3 }, goblin: { stride: 0.95, bob: 1.1, lean: 0.16, hip: 1, br: 1.2 },
};
/* saia: quanto a perna abre, de guarda e no golpe, sem furar o pano */
const SAIA = { medusa: 0.42, mumia: 0.6, morgana: 0.5, noiva: 0.4, dracula: 0.6 };
/* mola por osso: rapidez relativa e amortecimento (menor = passa mais do ponto) */
const SPR = { root: [1, 1], hips: [1, 0.85], chest: [1, 0.72], head: [0.8, 0.6], uaR: [1, 0.72], faR: [1.1, 0.66], haR: [1.15, 0.62], uaL: [0.9, 0.62], faL: [0.95, 0.58], haL: [1, 0.6], cA: [0.62, 0.42], cB: [0.5, 0.36], cC: [0.42, 0.32], xA: [0.6, 0.5], xB: [0.5, 0.42], xC: [0.42, 0.38], jaw: [1, 0.6], s1: [0.8, 0.7], s2: [0.75, 0.62], s3: [0.7, 0.56], t1: [0.5, 0.5], t2: [0.42, 0.45], t3: [0.36, 0.42] }, SD = [1, 0.85];

/* anatomia depois das molas: o giro da cabeça se divide com o pescoço, e o punho só dobra até onde um punho dobra;
   o que faltar para apontar a arma sai do cabo, que deita na palma, como se segura uma lança */
const PUNHO = 0.95, lim = (v, m) => clamp(v, -m, m);
function juntas(ch, pose) {
  const B = ch.bones, c = pose.head; if (B.nk && c) { const x = lim(c[0], 0.9), y = lim(c[1], 1.15), z = lim(c[2], 0.6); B.nk.rotation.set(x * 0.45, y * 0.45, z * 0.5); B.head.rotation.set(x * 0.55, y * 0.55, z * 0.5); }
  for (const n of ['haR', 'haL']) { const h = pose[n]; if (!B[n] || !h) continue; B[n].rotation.set(lim(h[0], PUNHO), lim(h[1], 0.5), lim(h[2], 0.6)); if (n === 'haR' && ch.pega) { const s = (h[0] - lim(h[0], PUNHO)) / 2; const u = ch.pega.userData; ch.pega.quaternion.copy(u.q).premultiply(u.r.set(S(s), 0, 0, C(s))); } }
  for (const n of ['faR', 'faL']) if (B[n] && ch.kind === 'human' && pose[n][0] > 0.04) B[n].rotation.x = 0.04; /* cotovelo não dobra para trás */
}

/* cobras da Medusa: cada uma no seu ritmo, a ponta atrás e mais larga que a raiz; o giro da cabeça as deixa para trás e o golpe as atira para a frente */
function cobras(ch, st, h) {
  const B = ch.bones, hv = ch.vel.head || [0, 0, 0], morta = st.dead != null, c = ch.cob || (ch.cob = { t: ch.g.id * 1.7, x: 0, y: 0, vx: 0, vy: 0, b: [] }), sw = st.swing ? S(Math.PI * clamp(st.swing.p, 0, 1)) : 0;
  if (!c.b.length) for (let i = 0; B[`v${i}a`]; i++) c.b.push([B[`v${i}a`], B[`v${i}b`], 1.05 + ((i * 0.37) % 1) * 0.95, i * 2.4]);
  c.t += h * (morta ? 0.35 : 1 + sw * 1.1 + Math.min(0.6, Math.abs(ch.turn) * 0.12));
  if (st.corta) c.x = c.y = c.vx = c.vy = 0; else { const ax = clamp(-hv[0] * 0.05 + sw * 0.16, -0.24, 0.24), ay = clamp(-(ch.turn + hv[1]) * 0.05, -0.24, 0.24); c.vx += ((ax - c.x) * 70 - c.vx * 8) * h; c.vy += ((ay - c.y) * 70 - c.vy * 8) * h; c.x += c.vx * h; c.y += c.vy * h; }
  const g = morta ? 0.5 : 1;
  for (const [a, b, w, f] of c.b) { const t = c.t * w + f; a.rotation.set(S(t) * 0.1 * g + c.x * 0.4, S(t * 0.7 + f) * 0.08 * g + c.y * 0.4, C(t * 0.83) * 0.1 * g); b.rotation.set((S(t - 1.1) * 0.27 + S(t * 2.3) * 0.07) * g + c.x, S(t * 0.7 + f - 1) * 0.2 * g + c.y, (C(t * 0.83 - 1.1) * 0.27 + S(t * 1.9 + f) * 0.06) * g); }
}

/* empurrão: ang é a direção do golpe no mundo, f a força (0 a 1) */
export function kick(ch, ang, f) { const r = ang - ch.g.rotation.y, z = C(r) * f, x = S(r) * f, V = ch.vel || (ch.vel = {}), add = (b, a, k, w) => { const v = V[b] || (V[b] = [0, 0, 0]); v[0] += a; v[1] += k; v[2] += w; }; add('chest', z * 9, x * 5, -x * 7); add('head', z * 14, x * 6, -x * 9); add('hips', -z * 3, 0, -x * 2); add('uaL', -z * 5, 0, 5 * f); add('uaR', -z * 3, 0, -3 * f); ch.push = [(ch.push?.[0] || 0) + x * 0.22, (ch.push?.[1] || 0) + z * 0.22]; }

/* st: { v, rel, wt, swing:{p,hit,combo}, cast:{p,aim}, act, stun, rest, dodge, dead, wind:{p,i}, win, time } */
export function animate(ch, dt, st) {
  const P = {}, set = (b, x = 0, y = 0, z = 0) => (P[b] = [x, y, z]), ry = ch.g.rotation.y, sdt = Math.max(dt, 1e-4);
  const gt = GAIT[ch.id] || G0, gk = (n) => gt[n] ?? G0[n];
  /* giro e arranque alimentam a inclinação do corpo e o atraso dos panos */
  const turn = clamp(angDiff(ch.lastRy ?? ry, ry) / sdt, -9, 9), acc = clamp((st.v - (ch.lastV ?? st.v)) / sdt, -30, 30); ch.lastRy = ry; ch.lastV = st.v; const sm = 1 - Math.exp(-dt * 9); ch.turn = lerp(ch.turn || 0, turn, sm); ch.acc = lerp(ch.acc || 0, acc, sm);
  const shuffle = st.v < 0.4 && Math.abs(ch.turn) > 1.6 ? 1.6 : 0, spd = Math.max(st.v, shuffle);
  /* correndo, a passada alonga em vez de só acelerar */
  const f0 = ch.phase ?? Math.random() * 6; ch.phase = f0 + (spd < 4 ? spd : 4 + (spd - 4) * 0.55) * dt * (ch.kind === 'human' ? 1.75 / (ch.scale * lerp(1, gk('stride'), 0.6)) : 2.2 / ch.scale);
  const f = ch.phase, t = st.time + ch.g.id * 1.7, mv = clamp(spd / 5, 0, 1.2); ch.step = Math.floor(f / Math.PI) !== Math.floor(f0 / Math.PI) && mv > 0.3 ? (Math.floor(f / Math.PI) & 1 ? 1 : -1) : 0;
  let pisa = null, rootY = 0, gz = null, wi = 0, tilt = 0, roll = 0, k = 14, spin = 0, lunge = 0;
  if (ch.kind === 'human') {
    const back = C(st.rel || 0), side = S(st.rel || 0), sw = S(f), cw = C(f), wt = st.wt, ghost = ch.id === 'espectro', idle = 1 - smooth(0.05, 0.35, mv), hs = gk('hip'), br = S(t * 1.7) * 0.03 * gk('br'), ws = (S(t * 0.55) * 0.65 + S(t * 0.91 + 1.3) * 0.35) * idle, sd = gk('stride'), bank = clamp(ch.turn * mv * 0.028, -0.2, 0.2), push = clamp(ch.acc * 0.012, -0.22, 0.22);
    const leg = (s, c) => [(-s * 0.74 - 0.1) * mv * back * sd, (0.07 + mv * (1.36 * (0.5 + 0.5 * C(Math.atan2(s, c) + 0.3)) ** 2.4 + 0.16 * (0.5 - 0.5 * c) ** 2) * lerp(1, sd, 0.5))];
    const [hR, kR] = leg(sw, cw), [hL, kL] = leg(-sw, -cw);
    set('hips', 0.02 * mv, sw * 0.13 * mv, (cw * 0.055 * mv + ws * 0.045) * hs - bank * 0.5); set('chest', 0.04 + gk('lean') + (0.15 * mv + push) * back + br, -sw * 0.24 * mv, -side * 0.1 * mv - cw * 0.05 * mv * hs - ws * 0.05 * hs - bank); set('head', gk('head') - 0.05 - 0.1 * mv - push * 0.5 - br * 0.6, sw * 0.1 * mv + S(t * 0.43) * 0.13 * idle + clamp(ch.turn * 0.05, -0.35, 0.35), cw * 0.03 * mv + bank * 0.6);
    set('ulR', hR - 0.03 * idle + ws * 0.04, 0, sw * 0.42 * side * mv - 0.03 - ws * 0.05); set('ulL', hL - 0.03 * idle - ws * 0.04, 0, -sw * 0.42 * side * mv + 0.03 - ws * 0.05);
    set('llR', kR + Math.max(0, ws) * 0.12); set('llL', kL + Math.max(0, -ws) * 0.12);
    const op = gk('open'); set('uaL', sw * -0.72 * mv * back + br, 0, 0.12 + op + 0.05 * mv); set('faL', -0.28 - 0.5 * mv - (0.5 + 0.5 * S(f - 0.55)) * 0.45 * mv + ws * 0.05); set('haL', -0.12 + S(f - 0.9) * 0.18 * mv + ws * 0.1, 0, 0.05);
    if (POLE[wt]) { set('uaR', -0.3 + sw * 0.2 * mv + br, 0, -0.22 - op * 0.5); set('faR', -1.0 + br); set('haR', -0.3); }
    else if (wt === 'arco') { set('uaR', -0.55 + sw * 0.1 * mv, 0, 0.22); set('faR', -1.05 + br); set('haR', 1.35); set('uaL', -0.75, 0, -0.25); set('faL', -0.95 + br); }
    else { set('uaR', sw * 0.6 * mv * back + br, 0, -0.16 - op); set('faR', -0.42 - 0.34 * mv - (0.5 - 0.5 * S(f - 0.55)) * 0.3 * mv - ws * 0.05); set('haR', 0.15); }
    set('cA', 0.08 + mv * 0.4 + push * 0.7 + S(t * 2.1) * 0.03, side * 0.1 - ch.turn * 0.035, ch.turn * 0.02); set('cB', 0.05 + mv * 0.18 + push * 0.6 + S(t * 2.6 + 1 + f) * (0.03 + mv * 0.09), -ch.turn * 0.03); set('cC', mv * 0.08 + push * 0.6 + S(t * 3.1 + 2 + f) * (0.04 + mv * 0.14), -ch.turn * 0.03);
    set('xA', -0.1 + S(t * 2) * 0.06 - mv * 0.2, S(t * 1.6) * 0.18 + sw * 0.25 * mv - ch.turn * 0.05); set('xB', mv * 0.25, S(t * 1.6 + 0.8) * 0.22 - ch.turn * 0.05); set('xC', 0, S(t * 1.6 + 1.6) * 0.26 - ch.turn * 0.05);
    /* o quadril desce e sobe conforme a perna que está apoiada: ver "pisa" adiante. Aqui só o impulso de quem corre */
    pisa = C(2 * f + 0.5) * 0.018 * mv * gk('bob') + 0.03 * smooth(0.7, 1.2, mv);
    /* de olho em alguém: joelhos soltos, um pé à frente, arma pronta */
    ch.al = lerp(ch.al || 0, st.alerta && !st.rest && !st.act ? 1 : 0, 1 - Math.exp(-dt * 5)); const al = ch.al * idle;
    if (al > 0.02 && ch.id !== 'sereia') {
      const m = (n, x, y = 0, z = 0) => { const q = P[n]; P[n] = [lerp(q[0], x, al), lerp(q[1], y, al), lerp(q[2], z, al)]; }, b = S(t * 3.1) * 0.035, g = S(t * 1.3 + 0.7) * 0.05, j = SAIA[ch.id] ? SAIA[ch.id] * 0.7 : clamp(sd, 0.4, 1) * 0.85; m('hips', 0.04, 0.22 + g, ws * 0.05); m('chest', 0.14 + gk('lean') + b * 0.7, -0.2 - g, -g * 0.6); m('ulR', (0.3 + b) * j, 0, -0.07); m('llR', (0.42 - b) * j); m('ulL', (-0.46 + b) * j, 0, 0.07); m('llL', (0.52 - b * 1.5) * j);
      if (wt === 'punho') { m('uaR', -0.85 + b, 0, 0.22); m('faR', -2.0 - b); m('haR', 0); m('uaL', -1.1 - b, 0, -0.18); m('faL', -1.75 + b); } else if (POLE[wt]) { m('uaR', -0.7 + b, 0, -0.2); m('faR', -1.25 - b); m('haR', -0.1); m('uaL', -0.8 - b, 0, -0.1); m('faL', -1.1 + b); } else if (wt !== 'arco') { m('uaR', -0.7 + b, 0, -0.26); m('faR', -1.15 - b); m('haR', 0.5 + b); m('uaL', -0.45 - b, 0, 0.32); m('faL', -1.0 + b); }
    }
    if (ch.id === 'sereia') { const w = S(f * 0.9); set('hips', 0, w * 0.2 * mv + S(t * 1.1) * 0.05, C(f * 0.9) * 0.1 * mv + S(t * 0.9) * 0.05); set('ulR', S(t * 1.3) * 0.05 + w * 0.12 * mv); set('ulL', S(t * 1.3) * 0.05 + w * 0.12 * mv); pisa = null; rootY = 0.03 + S(t * 1.5) * 0.02; }
    if (ch.id === 'fantasma' && !wt?.match?.(/arco|punho/) && mv < 0.5) { set('uaL', 0.55, 0, 0.12); set('faL', -1.3, 0, -0.5); } if (ch.id === 'mumia' && mv > 0.15) { set('uaL', -1.05 * Math.min(1, mv * 1.6) + sw * 0.1, 0, 0.02); set('faL', -0.25); }
    /* parado, cada um é cada um: postura, gestos e chegada vêm de gestos.js. De guarda, o tronco ainda guarda um terço do jeito próprio */
    const solto = !st.swing && !st.cast && !st.act && !st.rest && !st.stun && st.dead == null && st.dodge == null && !st.leap && !st.wind && !st.hitp && !st.win;
    if (solto && !ghost && (idle > 0.01 || st.entra)) {
      gz = presenca(ch, dt, st, idle > 0.9 && al < 0.1 && !st.low, t); if (gz) {
        wi = idle * (1 - al); const wt_ = Math.max(idle * (1 - al * 0.65), gz.sup), wb = Math.max(wi, gz.sup); for (const n in gz.P) { const T = gz.P[n], w = n === 'chest' || n === 'head' ? wt_ : n === 'hips' ? Math.max(idle * (1 - al * 0.65), gz.sup * 0.8) : n[0] === 'u' && n[1] === 'l' || n[0] === 'l' ? (ch.id === 'sereia' ? wb : wi) : wb, q = P[n] || [0, 0, 0]; P[n] = [lerp(q[0], T[0], w), lerp(q[1], T[1], w), lerp(q[2], T[2], w)]; }
        rootY += gz.y * wb; k = gz.k || 15; }
    }
    if (ghost) { pisa = null; rootY = 0.18 + S(t * 1.8) * 0.08; set('ulR'); set('ulL'); set('uaR', -0.5 + S(t * 1.4) * 0.15, 0, -0.35); set('uaL', -0.5 + S(t * 1.4 + 1) * 0.15, 0, 0.35); set('faR', -0.7); set('faL', -0.7); set('xA', 0.15 + mv * 0.5); set('chest', 0.1 + mv * 0.25); }
    if (st.low) { set('chest', 0.35, 0, S(t * 1.5) * 0.04); set('head', 0.1); }
    if (st.rest) { pisa = null; rootY = -0.42; set('ulR', -1.75, 0, -0.2); set('llR', 1.9); set('ulL', -0.35, 0, 0.1); set('llL', 1.75); set('chest', 0.2 + S(t * 1.3) * 0.03); set('head', 0.15); set('uaR', -0.7, 0, 0); set('faR', -0.9); set('haR', POLE[wt] ? 0.1 : 0.9); set('uaL', -0.4, 0, 0.1); set('faL', -1); if (st.nap) { const z = S(t * 0.9) * 0.05; set('chest', 0.42 + z); set('head', 0.55 + z * 0.6); set('uaR', -0.45, 0, -0.1); set('uaL', -0.45, 0, 0.1); set('faR', -0.35); set('faL', -0.35); } }
    if (st.act === 'busca') { pisa = null; rootY = -0.36; k = 11; set('ulR', -1.6, 0, -0.1); set('llR', 1.8); set('ulL', -0.3); set('llL', 1.7); set('chest', 0.62); set('head', 0.05, S(t * 5) * 0.12); const q = S(t * 11) * 0.35; set('uaR', -1.1 + q, 0, 0.1); set('faR', -0.6); set('haR', 0.8); set('uaL', -1.1 - q, 0, -0.1); set('faL', -0.6); }
    if (st.act === 'forja') { const q = (t * 2.4) % 1, h = q < 0.65 ? ease(q / 0.65) : 1 - out((q - 0.65) / 0.35); k = 22; set('chest', 0.42 - h * 0.25, -0.15); set('head', 0.2); set('uaR', -0.6 - h * 1.7, 0, 0.05); set('faR', -0.55 - h * 0.7); set('haR', 0.5); set('uaL', -0.85, 0, -0.15); set('faL', -0.7); set('ulR', -0.35); set('llR', 0.55); set('ulL', 0.15); set('llL', 0.35); }
    if (st.swing) {
      const { p, hit, combo } = st.swing, w = p < hit ? ease(p / hit) : 1, h = p < hit ? 0 : out(clamp((p - hit) / 0.2, 0, 1)), r = p > hit + 0.32 ? ease(clamp((p - hit - 0.32) / (0.68 - hit), 0, 1)) : 0, L = (a, b, c) => lerp(lerp(a, b, h), c, r) * w;
      k = 36; const dirc = combo === 1 ? -1 : 1;
      if (wt === 'punho') { const d = combo % 2 === 0, A_ = d ? 'R' : 'L', B_ = d ? 'L' : 'R', q = d ? 1 : -1; set('chest', L(0.02, 0.28, 0.1), L(-0.6, 0.75, 0) * q); set('ua' + A_, L(-0.25, -1.52, -0.8), 0, L(-0.45, 0.12, 0.1) * q); set('fa' + A_, L(-2.15, -0.06, -1.8)); set('ha' + A_, 0); set('ua' + B_, -0.9, 0, 0.2 * -q); set('fa' + B_, -2.0); }
      else if (wt === 'lanca') { set('chest', L(0.05, 0.3, 0.1), L(-0.75, 0.45, 0)); set('uaR', L(0.3, -1.5, -0.4), 0, L(-0.35, 0.1, -0.2)); set('faR', L(-1.6, -0.12, -0.9)); set('haR', L(1.3, 1.5, 0)); set('uaL', L(-1.3, -0.4, 0), 0, L(-0.3, 0.3, 0.1)); set('faL', -0.4); }
      else if (wt === 'martelo' || (wt === 'espada' && combo === 2)) { set('chest', L(-0.3, 0.6, 0.1), L(-0.3, 0.2, 0)); set('uaR', L(-2.95, -0.75, -0.2), 0, L(-0.1, 0.15, -0.1)); set('faR', L(-1.0, -0.1, -0.5)); set('haR', L(-0.2, 1.15, 0.2)); set('uaL', L(-2.6, -0.7, 0), 0, L(-0.2, -0.2, 0.1)); set('faL', L(-0.9, -0.3, -0.3)); }
      else if (wt === 'arco') { set('uaR', L(-1.45, -1.35, -0.6), 0, 0.3); set('faR', L(-0.3, -0.75, -1.0)); set('haR', L(1.7, 1.75, 1.35)); set('uaL', L(-1.45, -1.4, -0.7), 0, -0.35); set('faL', L(-0.35, -0.7, -0.9)); set('chest', L(0.1, -0.12, 0.05), 0.0); set('head', 0.05); }
      else if (wt === 'cajado') { set('chest', L(-0.22, 0.32, 0.05), L(-0.4, 0.35, 0)); set('uaR', L(-2.3, -1.45, -0.3), 0, L(-0.35, 0.15, -0.2)); set('faR', L(-0.9, -0.1, -1.0)); set('haR', L(0.3, 0.5, -0.3)); set('uaL', L(-0.9, -1.3, 0), 0, L(0.4, 0.1, 0.1)); }
      else if (wt === 'adaga') { const s = dirc; set('chest', 0.25, L(-0.55 * s, 0.7 * s, 0)); set('uaR', L(-1.1, -1.5, -0.2), 0, L(-1.1 * s, 0.75 * s, -0.1)); set('faR', L(-1.4, -0.2, -0.6)); set('haR', L(0.6, 1.3, 0.2)); set('uaL', -0.7, 0, 0.2); set('faL', -1.3); }
      else { const big = wt === 'machado' ? 1.25 : 1; set('chest', 0.18, L(-0.75 * dirc, 0.85 * dirc, 0) * big); set('hips', 0, L(-0.2 * dirc, 0.25 * dirc, 0)); set('uaR', L(-1.35, -1.45, -0.2), 0, L(-1.35 * dirc - (dirc < 0 ? 0.25 : 0), 0.95 * dirc, -0.15) * (big > 1 ? 0.9 : 1)); set('faR', L(-0.75, -0.12, -0.5)); set('haR', L(0.8, 1.35, 0.2)); set('uaL', wt === 'machado' ? L(-1.2, -1.1, 0) : 0.2, 0, wt === 'machado' ? -0.2 : 0.45); set('faL', -0.6); }
      const far = wt === 'lanca' ? 0.5 : wt === 'arco' ? -0.14 : wt === 'cajado' ? 0.12 : 0.3; lunge = (h * (1 - r) - 0.25 * w * (1 - h)) * far; if (!P.hips || wt !== 'machado') P.hips = [0.04 * h, (P.chest?.[1] || 0) * 0.4, 0];
      if (mv < 0.3) { const j = SAIA[ch.id] ? SAIA[ch.id] * 0.65 : 1; set('ulR', (0.3 + h * 0.25) * j); set('ulL', (-0.35 - h * 0.35) * j); set('llL', (0.4 + h * 0.3) * j); set('llR', 0.2 * j); } set('head', -(P.chest?.[0] || 0) * 0.6, -(P.chest?.[1] || 0) * 0.65); set('cA', 0.1 + h * 0.4, -(P.chest?.[1] || 0) * 0.5); set('cB', 0.1 + h * 0.35);
    }
    if (st.win) { const q = (t * 0.55) % 1, h = hump(Math.min(1, q * 2.4)); k = 16; set('uaR', -2.85, 0, -0.25 + S(t * 3) * 0.08); set('faR', -0.15); set('haR', 1.2); set('uaL', -0.5 - h * 1.6, 0, 0.5); set('faL', -1.5); set('chest', -0.22 - h * 0.08); set('head', -0.3); set('ulR', 0.1 - h * 0.5); set('llR', h * 0.9); set('ulL', -0.1 - h * 0.3); set('llL', h * 0.8); pisa = null; rootY = h * 0.3; }
    if (st.cast) {
      const p = st.cast.p, h = out(clamp((p - 0.55) / 0.45, 0, 1)); k = 30;
      if (st.cast.aim === 'eu') { set('chest', lerp(0.3, -0.25, h)); set('head', -0.3 * h); set('uaR', lerp(-0.4, -1.9, h), 0, lerp(0.4, -0.9, h)); set('uaL', lerp(-0.4, -1.9, h), 0, lerp(-0.4, 0.9, h)); set('faR', -0.4); set('faL', -0.4); }
      else { set('chest', lerp(-0.15, 0.35, h), lerp(0.5, -0.25, h)); set('uaL', lerp(-2.3, -1.5, h), 0, lerp(0.4, 0, h)); set('faL', lerp(-1.2, 0, h)); set('uaR', lerp(-0.5, 0.3, h), 0, -0.3); }
    }
    if (st.leap) { k = 26; set('chest', 0.65); set('uaR', -1.5, 0, -0.3); set('uaL', -1.5, 0, 0.3); set('ulR', 0.7); set('ulL', -0.8); set('llL', 1.1); pisa = null; rootY = 0.18; }
    if (st.wind) { const p = ease(clamp(st.wind.p, 0, 1)); k = 20; if (st.wind.k === 'circ') { set('uaR', -2.9 * p, 0, -0.2); set('uaL', -2.9 * p, 0, 0.2); set('chest', -0.35 * p); rootY = 0.05 * p; } else if (st.wind.k === 'proj' || st.wind.k === 'poca') { set('uaR', -1.9 * p, 0, -0.6 * p); set('uaL', -1.9 * p, 0, 0.6 * p); set('chest', -0.3 * p); } else { set('uaR', -2.2 * p, 0, -0.9 * p); set('chest', -0.1, -0.7 * p); set('faR', -0.9); } }
    else if (st.hitp) { k = 45; if (st.hitk === 'circ') { set('uaR', -0.7); set('uaL', -0.7); set('chest', 0.75); rootY = -0.12; } else if (st.hitk === 'proj' || st.hitk === 'poca') { set('uaR', -1.4); set('uaL', -1.4); set('chest', 0.35); } else { set('uaR', -1.2, 0, 0.9); set('chest', 0.35, 0.8); set('faR', -0.1); } }
    if (st.stun) { k = 10; set('chest', 0.3 + S(t * 4) * 0.06, 0, C(t * 4) * 0.08); set('head', 0.4, S(t * 4) * 0.3, 0); set('uaR', 0.1, 0, -0.1); set('uaL', 0.1, 0, 0.1); set('faR', -0.1); set('faL', -0.1); }
    if (st.dodge != null) { pisa = null; spin = ease(clamp(st.dodge, 0, 1)) * 6.283; k = 35; set('chest', 0.9); set('head', 0.5); set('ulR', -1.9); set('ulL', -1.9); set('llR', 2.0); set('llL', 2.0); set('uaR', -0.9); set('uaL', -0.9); set('faR', -1.4); set('faL', -1.4); rootY = -0.12 + hump(st.dodge) * 0.28; }
    if (st.dead != null) { // três quedas: de costas, de joelhos e de bruços, girando de lado
      const d = st.dead, n = (ch.fall ??= Math.floor(Math.random() * 3)); k = 13; pisa = null; for (const c of ['cA', 'cB', 'cC']) set(c, 0.05);
      if (n === 0) { const p = clamp(d / 0.5, 0, 1) ** 1.7, b = hump(clamp((d - 0.5) / 0.28, 0, 1)) * 0.12; tilt = -1.52 * p + b; rootY = 0.17 * p + b * 0.4; lunge = -0.35 * p; set('uaR', -0.5 - 1.2 * (1 - p), 0, -1.25); set('uaL', -0.3 - 1.4 * (1 - p), 0, 1.15); set('faR', -0.4); set('faL', -0.6); set('head', -0.25 * p + 0.5 * (1 - p), 0.5 * p); set('chest', -0.15); set('ulR', -0.35 * p); set('llR', 0.75); set('ulL', 0.05); set('llL', 0.15); }
      else if (n === 1) { const a = ease(clamp(d / 0.35, 0, 1)), p = clamp((d - 0.5) / 0.45, 0, 1) ** 1.8, b = hump(clamp((d - 0.95) / 0.22, 0, 1)) * 0.08; tilt = 1.5 * p - b; rootY = lerp(-0.42 * a, 0.2, p) + b * 0.3; set('ulR', -0.15 * a * (1 - p)); set('ulL', 0.1 * a); set('llR', 1.75 * a * (1 - p) + 0.2 * p); set('llL', 1.65 * a * (1 - p)); set('chest', 0.45 * a * (1 - p)); set('head', 0.55 * a * (1 - p) - 0.1 * p, 0.9 * p); set('uaR', 0.1 - 2.3 * p, 0, -0.35); set('uaL', 0.1 - 0.4 * p, 0, 0.7); set('faR', -0.7); set('faL', -0.9 * p); }
      else { const p = clamp(d / 0.6, 0, 1) ** 1.5, b = hump(clamp((d - 0.6) / 0.25, 0, 1)) * 0.1; roll = 1.5 * p - b; tilt = -0.25 * hump(p); rootY = 0.24 * p + b * 0.4; set('chest', 0.35, 0.5 * p); set('head', 0.3, 0, 0.3 * p); set('uaL', -1.0, 0, 0.35); set('uaR', -0.9, 0, 0.1); set('faR', -0.9); set('faL', -0.5); set('ulR', -0.7 * p); set('llR', 1.1 * p); set('ulL', -0.25 * p); set('llL', 0.6 * p); }
    }
  } else if (ch.kind === 'beast') {
    const a = S(f), b = S(f + 3.14 * 0.85), g = mv;
    set('hips', S(f) * 0.2 * g, -ch.turn * 0.04, S(t * 0.8) * 0.02 * (1 - g)); set('chest', S(f + 1) * -0.22 * g + S(t * 2) * 0.025, ch.turn * 0.04); const ar = folego(t / 1.3), fa = smooth(0.35, 0.7, pousa(t / 2.7, 3.3, 0.2)) * (1 - g), fu = fa * Math.max(0, S(t * 19)) * 0.09; /* fareja: focinho baixo, puxadas curtas; depois ergue e escuta */
    P.chest[0] += (ar * 0.05 - 0.02) * (1 - g); set('head', 0.1 - 0.15 * g + fa * 0.42 - fu + pousa(t / 3.1, 6.1, 0.15) * 0.1 * (1 - g), pousa(t / 1.9, 1.1, 0.16) * 0.42 * (1 - g), pousa(t / 2.3, 5.2, 0.12) * 0.14 * (1 - g)); set('jaw', 0.08 + (1 - ar) * 0.1 * (1 - fa) + g * 0.06);
    set('fR', a * 0.85 * g); set('fL', S(f + 0.5) * 0.85 * g); set('bR', b * 0.85 * g); set('bL', S(f + 3.1) * 0.85 * g); set('fR2', Math.max(0, C(f)) * -0.8 * g * -1); set('fL2', Math.max(0, C(f + 0.5)) * 0.8 * g); set('bR2', Math.max(0, C(f + 2.7)) * 0.7 * g); set('bL2', Math.max(0, C(f + 3.1)) * 0.7 * g);
    set('xA', 0.2, S(t * 5) * 0.25); set('xB', 0.1, S(t * 5 + 1) * 0.3); rootY = Math.max(0, S(f + 0.6)) * 0.2 * g;
    if (st.wind) { const p = st.wind.p; k = 16; rootY = -0.12 * p; set('hips', -0.18 * p); set('chest', 0.2 * p); set('head', -0.35 * p); set('jaw', 0.55 * p); } else if (st.hitp) { k = 45; set('hips', -0.3); set('fR', -1.2); set('fL', -1.2); set('jaw', 0.05); rootY = 0.16; }
    if (st.stun) set('head', 0.5, S(t * 5) * 0.3); if (st.dead != null) { roll = 1.5 * out(clamp(st.dead / 0.4, 0, 1)); rootY = -0.1; }
  } else if (ch.kind === 'spider') {
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const n = (s < 0 ? 'R' : 'L') + i, q = S(f * 1.3 + i * 1.57 + (s > 0 ? 3.14 : 0)), tk = Math.max(0, pousa(t / (1.1 + i * 0.23), i * 2.1 + s, 0.1) - 0.5) * (1 - Math.min(1, mv * 4)); set('l' + n, 0, q * 0.35 * mv + tk * 0.3, s * (Math.max(0, C(f * 1.3 + i * 1.57 + (s > 0 ? 3.14 : 0))) * 0.35 * mv + tk * 0.45)); set('m' + n, 0, 0, S(t * 2 + i) * 0.04); }
    set('chest', S(t * 1.6) * 0.05); rootY = S(t * 1.6) * 0.03; if (st.wind) { const p = st.wind.p; for (const n of ['R0', 'L0']) set('l' + n, -0.9 * p); set('hips', -0.25 * p); rootY = 0.08 * p; k = 18; } else if (st.hitp) { k = 45; set('hips', 0.25); for (const n of ['R0', 'L0']) set('l' + n, 0.5); }
    if (st.dead != null) { const p = clamp(st.dead / 0.5, 0, 1); roll = 3.14 * ease(p); rootY = 0.9 * p; for (let i = 0; i < 4; i++) for (const s of ['R', 'L']) set('m' + s + i, 0, 0, s === 'R' ? -1.2 : 1.2); }
  } else {
    set('hips', 0, S(t * 0.8) * 0.06); set('s1', S(t * 0.9) * 0.05, S(t * 0.8 + 0.6) * 0.1); set('s2', S(t * 0.9 + 0.7) * 0.06, S(t * 0.8 + 1.2) * 0.12); set('s3', S(t * 0.9 + 1.4) * 0.07, S(t * 0.8 + 1.8) * 0.12); set('head', S(t * 0.9 + 2) * 0.04 + pousa(t / 3.3, 2.2, 0.25) * 0.12, pousa(t / 2.6, 8.4, 0.3) * 0.34, pousa(t / 4.1, 3.7, 0.3) * 0.12); set('jaw', 0.08 + (1 - folego(t / 3.2)) * 0.13);
    const fl = S(t * (mv > 0.1 ? 6 : 1.6)); set('wR', 0, 0, -0.15 + fl * 0.25); set('wL', 0, 0, 0.15 - fl * 0.25); set('wR2', 0, 0.1, fl * 0.2); set('wL2', 0, -0.1, -fl * 0.2); for (let i = 1; i < 4; i++) set('t' + i, 0, S(t * 1.3 - i * 0.8) * 0.25);
    rootY = Math.abs(S(f)) * 0.08 * mv;
    if (st.wind) { const p = ease(clamp(st.wind.p, 0, 1)); k = 10; if (st.wind.k === 'circ') { set('wR', 0, 0, -0.9 * p); set('wL', 0, 0, 0.9 * p); set('s1', -0.35 * p); set('hips', -0.2 * p); rootY = 0.35 * p; } else { set('s1', -0.3 * p); set('s2', -0.4 * p); set('s3', -0.15 * p); set('head', 0.5 * p); set('jaw', 0.75 * p); } }
    else if (st.hitp) { k = 26; if (st.hitk === 'circ') { set('wR', 0, 0, 0.6); set('wL', 0, 0, -0.6); set('t1', 0, 1.4); set('t2', 0, 0.8); } else { set('s1', 0.45); set('s2', 0.6); set('s3', 0.35); set('head', st.hitk === 'sopro' ? -0.4 : -0.7); set('jaw', st.hitk === 'sopro' ? 0.9 : 0.1); } }
    if (st.dead != null) { k = 3; set('s1', 0.8); set('s2', 0.9); set('s3', 0.6); set('head', 0.3); set('wR', 0, 0, 0.8); set('wL', 0, 0, -0.8); }
  }
  /* cabeça e ombros seguem quem importa antes de o corpo virar */
  const olha = st.dead == null && !st.nap && !st.stun && st.act !== 'busca' ? clamp(st.look || 0, -1.25, 1.25) : 0; ch.olha = lerp(ch.olha || 0, olha, 1 - Math.exp(-dt * 6)); if (P.head) P.head[1] += ch.olha * 0.62; if (P.chest && ch.kind === 'human' && !st.swing) P.chest[1] += ch.olha * 0.22;
  /* a pressa entra e sai aos poucos, para um gesto se derramar no outro */
  k = ch.k = st.dead != null || !ch.k ? k : lerp(ch.k, k, 1 - Math.exp(-dt * (k > ch.k ? 26 : 7)));
  /* molas integradas de forma implícita: estáveis mesmo com quadro lento */
  if (st.corta) { const V = ch.vel || (ch.vel = {}); for (const n in ch.bones) { const T = P[n] || [0, 0, 0]; ch.pose[n] = [T[0], T[1], T[2]]; V[n] = [0, 0, 0]; } ch.k = k; ch.rootY = ch.yv = 0; }
  const pose = ch.pose, vel = ch.vel || (ch.vel = {}), h = Math.min(dt, 0.05), a = 1 - Math.exp(-k * dt);
  for (const n in ch.bones) { const b = ch.bones[n], T = P[n], [q, z] = SPR[n] || SD, w = k * q * 1.25, c = pose[n] || (pose[n] = [0, 0, 0]), v = vel[n] || (vel[n] = [0, 0, 0]), den = 1 / (1 + 2 * z * w * h + w * w * h * h); for (let i = 0; i < 3; i++) { v[i] = (v[i] + w * w * h * ((T ? T[i] : 0) - c[i])) * den; c[i] += v[i] * h; } b.rotation.set(c[0], c[1], c[2]); }
  juntas(ch, pose); if (ch.bones.v0a) cobras(ch, st, h);
  /* pé no chão: a altura do quadril sai do ângulo real das duas pernas; a mais esticada é a que apoia.
     Parado, o corpo também desliza sobre os pés: quando o quadril vai para o lado, os pés ficam onde estavam */
  let ox = 0, oz = 0; const an = st.dead == null ? (ch.anc = lerp(ch.anc || 0, gz && pisa != null ? wi : 0, 1 - Math.exp(-dt * 12))) : 0;
  if (pisa != null && ch.bones.llR) {
    const gy = gz ? rootY : 0, l1 = ch.l1 ??= Math.max(0.2, ch.bones.llR.position.length()), l2 = l1 * 0.97, al = (n) => { const h = pose['ul' + n]?.[0] || 0, j = pose['ll' + n]?.[0] || 0; return l1 * C(h) + l2 * C(h + j); }; rootY = Math.max(al('R'), al('L')) - l1 - l2;
    if (an > 0.01) { const z = ch.pe0 ??= pes({ bones: ch.bones, l1, pose: {} }, []), p = pes(ch, ch.pe1 ||= []), a = p[1] - z[1], b = p[4] - z[4], m = Math.min(a, b), wa = Math.exp((m - a) / 0.012), wb = Math.exp((m - b) / 0.012), s = wa + wb; rootY = lerp(rootY, -m, an); ox = -(((p[0] - z[0]) * wa + (p[3] - z[3]) * wb) / s) * an; oz = -(((p[2] - z[2]) * wa + (p[5] - z[5]) * wb) / s) * an; }
    rootY += pisa + gy;
  }
  if (gz) { gz.s[0] = ox; gz.s[1] = oz; } if (st.corta) ch.rootY = rootY;
  const yv = ch.yv || 0, wy = pisa != null ? 34 : Math.max(18, k * 1.2), dy = 1 / (1 + 1.5 * wy * h + wy * wy * h * h); ch.yv = (yv + wy * wy * h * (rootY - (ch.rootY || 0))) * dy; ch.rootY = (ch.rootY || 0) + ch.yv * h;
  const af = st.dead != null ? 1 - Math.exp(-40 * dt) : a; ch.tilt = lerp(ch.tilt || 0, tilt, af); ch.roll = lerp(ch.roll || 0, roll, af); ch.lunge = lerp(ch.lunge || 0, lunge, 1 - Math.exp(-dt * 26)); const pu = ch.push || (ch.push = [0, 0]), pd = Math.exp(-dt * 10); pu[0] *= pd; pu[1] *= pd;
  const I = ch.inner; I.rotation.set(ch.tilt + spin, 0, ch.roll); I.position.set(pu[0] + ox * I.scale.x, ch.rootY * ch.scale, ch.lunge + pu[1] + oz * I.scale.x);
  if (spin) { const r = 0.75 * ch.scale; I.position.y += r * (1 - C(spin)); I.position.z -= S(spin) * r; }
}
