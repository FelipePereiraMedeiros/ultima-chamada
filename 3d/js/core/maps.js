/* As 16 regiões da ilha. Cada uma é um labirinto de 9 x 9 casas. Salas e marcos são sempre os mesmos, para o lugar
   ser reconhecido; corredores e recipientes são sorteados a cada partida, pela semente dela.
   Direções: 0 norte (-z), 1 leste (+x), 2 sul (+z), 3 oeste (-x). */
import { rngOf, shuffled } from './util.js';

export const GS = 9, CELL = 4, MID = 4, DX = [0, 1, 0, -1], DY = [-1, 0, 1, 0];
export const at = (x, y) => y * GS + x, inside = (x, y) => x >= 0 && y >= 0 && x < GS && y < GS;
export const GATE = [[MID, 0], [GS - 1, MID], [MID, GS - 1], [0, MID]];
/* região vizinha pela direção, ou -1 no mar */
export const beside = (r, d) => { const c = r % 4, l = r >> 2, x = c + DX[d], y = l + DY[d]; return x < 0 || y < 0 || x > 3 || y > 3 ? -1 : y * 4 + x; };
export const neighbors = (r) => [0, 1, 2, 3].map((d) => beside(r, d)).filter((q) => q >= 0);

/* salas [x, y, largura, altura] e marcos sólidos [objeto, x, y, largura, altura, giro, escala] */
const PLAN = [
  { rooms: [[2, 2, 4, 5], [7, 7, 3, 2], [7, 1, 2, 3]], marks: [['navio', 3, 3, 2, 3, 0, 0.78], ['barco', 8, 8, 1, 1, 0.7, 0.9]] },
  { rooms: [[1, 1, 4, 4], [6, 6, 4, 4], [2, 7, 3, 2]], marks: [['casa', 2, 2, 2, 2, 0, 1], ['poco', 8, 8, 1, 1, 0, 0.9]] },
  { rooms: [[6, 1, 4, 4], [1, 6, 4, 4]], marks: [['moinho', 7, 2, 2, 2, 0, 1], ['menir', 2, 7, 1, 1, 0, 1], ['feno', 3, 8, 1, 1, 0, 0.9]] },
  { rooms: [[3, 1, 5, 4], [1, 7, 3, 3], [8, 7, 2, 3]], marks: [['mesa', 5, 2, 1, 2, 0, 0.95]] },
  { rooms: [[1, 1, 4, 4], [6, 6, 4, 4], [7, 1, 3, 2]], marks: [['tenda', 2, 2, 2, 2, 0, 0.78], ['jaula', 8, 7, 1, 1, 0.3, 0.95]] },
  { rooms: [[4, 2, 3, 3], [1, 7, 3, 3], [7, 7, 3, 2]], marks: [['carvalho', 5, 3, 1, 1, 0, 1.5], ['rocha', 2, 8, 1, 1, 0.4, 1.1]] },
  { rooms: [[3, 3, 5, 5], [1, 8, 2, 2]], marks: [['arco', 4, 4, 2, 2, 0, 1.0]] },
  { rooms: [[2, 1, 4, 3], [6, 6, 4, 3]], marks: [['vagoneta', 3, 2, 1, 1, 0, 1], ['veio', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[1, 1, 4, 4], [6, 5, 4, 4]], marks: [['palafita', 2, 2, 2, 2, 0, 1], ['mangue', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[3, 2, 5, 4], [1, 7, 3, 3], [7, 7, 3, 3]], marks: [['estatua', 5, 3, 1, 1, 0, 1.5], ['coluna', 2, 8, 1, 1, 0, 0.8], ['coluna', 8, 8, 1, 1, 0, 0.8]] },
  { rooms: [[2, 2, 4, 4], [6, 7, 4, 3]], marks: [['bobina', 3, 3, 1, 1, 0, 1], ['maca', 8, 8, 1, 1, 0, 1], ['caldeira', 5, 5, 1, 1, 0, 0.95]] },
  { rooms: [[3, 1, 5, 5], [1, 7, 3, 3]], marks: [['arcoflor', 5, 1, 1, 1, 0, 1]] },
  { rooms: [[1, 1, 4, 4], [6, 5, 4, 5]], marks: [['mausoleu', 2, 2, 2, 2, 0, 1], ['anjo', 8, 7, 1, 1, 0, 1]] },
  { rooms: [[3, 3, 5, 5], [1, 1, 2, 2], [8, 8, 2, 2]], marks: [['lustre', 5, 4, 1, 1, 0, 0.8]] },
  { rooms: [[3, 1, 5, 4], [1, 7, 3, 3], [7, 7, 3, 3]], marks: [['sarcofago', 5, 2, 1, 1, 0, 1.1], ['anubis', 2, 8, 1, 1, 0, 0.85], ['anubis', 8, 8, 1, 1, 0, 0.85]] },
  { rooms: [[1, 1, 5, 5], [6, 6, 4, 4]], marks: [['cranio', 2, 2, 2, 2, 0.6, 0.95], ['cristalroxo', 8, 8, 1, 1, 0, 1]] },
];

/* a planta foi desenhada em 11 x 11: as duas faixas do meio se fecham e tudo fica a poucos passos */
const aperta = (v) => (v > 5 ? v - 2 : v > 4 ? 4 : v);
for (const p of PLAN) { p.rooms = p.rooms.map(([x, y, w, h]) => [aperta(x), aperta(y), Math.min(w, GS - aperta(x)), Math.min(h, GS - aperta(y))]); p.marks = p.marks.map(([k, x, y, ...q]) => [k, aperta(x), aperta(y), ...q]); }

/* recipientes de cada região */
const CT = [['caixote','barril','bau'],['barril','caixote','bau'],['saco','caixote','bau'],['bau','caixote','barril'],['caixote','barril','bau'],['saco','toco','bau'],['saco','bau','urna'],['caixote','barril','bau'],['saco','toco','bau'],['urna','bau','urna'],['caixote','urna','bau'],['saco','urna','bau'],['urna','tumba','bau'],['bau','caixote','urna'],['urna','tumba','bau'],['toco','bau','urna']];
let semente = 0, cache = [];
/* troca os corredores da ilha inteira: uma semente por partida, guardada com ela */
export const usaMapas = (n) => { if (n !== semente) { semente = n; cache = []; } };
export const mapas = () => semente;
const GATES = new Set(GATE.map(([x, y]) => at(x, y)));
/* Um sorteio. O que ele garante por construção, sem depender de sorte:
     1. nenhuma casa isolada: a busca em profundidade (o "recursive backtracker") passa por todas as casas livres, e só por elas;
     2. nenhuma saída fechada: a parede de uma passagem nunca existe, e a casa dela está entre as que a busca visita;
     3. nenhum gargalo entre saídas: se uma casa só, ocupada, separasse duas passagens, abre-se outro caminho. */
function sorteia(r, sem) {
  const R = rngOf({ rs: sem | 0 }), n = GS * GS, E = new Uint8Array(n).fill(1), S = new Uint8Array(n).fill(1), solid = new Uint8Array(n), room = new Uint8Array(n), plan = PLAN[r], DIRS = [0, 1, 2, 3];
  const set = (x, y, d, v) => { if (d === 1) E[at(x, y)] = v; else if (d === 2) S[at(x, y)] = v; else if (d === 0 && y > 0) S[at(x, y - 1)] = v; else if (d === 3 && x > 0) E[at(x - 1, y)] = v; };
  const wall = (x, y, d) => { const nx = x + DX[d], ny = y + DY[d]; if (!inside(nx, ny)) return 1; return d === 1 ? E[at(x, y)] : d === 2 ? S[at(x, y)] : d === 0 ? S[at(x, y - 1)] : E[at(x - 1, y)]; };
  const livre = (x, y, d) => inside(x + DX[d], y + DY[d]) && !solid[at(x + DX[d], y + DY[d])];
  /* marcos primeiro: o labirinto nasce em volta deles */
  const marks = plan.marks.map(([k, x, y, w, h, rot, s]) => { const cs = []; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) cs.push(at(x + i, y + j)); cs.forEach((c) => (solid[c] = 1)); return { k, x: (x + (w - 1) / 2) * CELL, z: (y + (h - 1) / 2) * CELL, rot, s, cells: cs }; });
  const cells = []; for (let c = 0; c < n; c++) if (!solid[c]) cells.push(c);
  const ini = cells[Math.floor(R() * cells.length)], seen = new Uint8Array(n), st = [[ini % GS, (ini / GS) | 0]]; seen[ini] = 1;
  while (st.length) { const [x, y] = st[st.length - 1], q = shuffled(DIRS, R).find((d) => livre(x, y, d) && !seen[at(x + DX[d], y + DY[d])]); if (q == null) { st.pop(); continue; } set(x, y, q, 0); seen[at(x + DX[q], y + DY[q])] = 1; st.push([x + DX[q], y + DY[q]]); }
  for (const [x0, y0, w, h] of plan.rooms) for (let y = y0; y < y0 + h; y++) for (let x = x0; x < x0 + w; x++) { room[at(x, y)] = 1; if (x < x0 + w - 1) set(x, y, 1, 0); if (y < y0 + h - 1) set(x, y, 2, 0); }
  const deg = (x, y) => DIRS.filter((d) => !wall(x, y, d)).length, xy = (c) => [c % GS, (c / GS) | 0];
  /* becos: metade ganha uma segunda saída, para haver rotas de fuga */
  for (const c of cells) { const [x, y] = xy(c); if (deg(x, y) === 1 && R() < 0.55) { const d = shuffled(DIRS, R).find((q) => wall(x, y, q) && livre(x, y, q)); if (d != null) set(x, y, d, 0); } }
  for (const c of cells) if (R() < 0.07) { const [x, y] = xy(c), d = R() < 0.5 ? 1 : 2; if (livre(x, y, d)) set(x, y, d, 0); }
  const gates = DIRS.map((d) => beside(r, d)), portas = DIRS.filter((d) => gates[d] >= 0).map((d) => at(...GATE[d]));
  /* a que pedaço pertence cada casa, com a casa 'fora' ocupada */
  const pedacos = (fora) => { const P = new Int8Array(n).fill(-1); let k = 0; for (const c0 of cells) { if (P[c0] >= 0 || c0 === fora) continue; const q = [c0]; P[c0] = k; while (q.length) { const [x, y] = xy(q.pop()); for (const d of DIRS) { if (wall(x, y, d)) continue; const e = at(x + DX[d], y + DY[d]); if (e !== fora && !solid[e] && P[e] < 0) { P[e] = k; q.push(e); } } } k++; } return P; };
  const separa = (c) => { const P = pedacos(c), q = portas.filter((p) => p !== c).map((p) => P[p]); return q.some((v) => v !== q[0]) ? P : null; };
  for (const c of cells) for (let P; (P = separa(c)); ) { const abre = []; for (const a of cells) { const [x, y] = xy(a); for (const d of [1, 2]) if (a !== c && wall(x, y, d) && livre(x, y, d)) { const e = at(x + DX[d], y + DY[d]); if (e !== c && P[a] !== P[e]) abre.push([x, y, d]); } } if (!abre.length) break; set(...abre[Math.floor(R() * abre.length)], 0); }
  /* recipientes: becos primeiro, depois cantos e corredores, sempre de costas para uma parede e nunca numa passagem */
  const D = (c) => deg(...xy(c)), boxes = []; for (const c of [1, 2, 3].flatMap((k) => shuffled(cells.filter((q) => D(q) === k && !GATES.has(q)), R))) { if (boxes.length >= 9) break; const [x, y] = xy(c); if (boxes.some((b) => Math.abs((b.c % GS) - x) + Math.abs(((b.c / GS) | 0) - y) < 3)) continue; const ws = DIRS.filter((d) => wall(x, y, d)), back = ws.find((d) => !wall(x, y, (d + 2) % 4)) ?? ws[0]; boxes.push({ c, d: back, k: CT[r][boxes.length % 3] }); }
  return { r, E, S, solid, room, wall, gates, marks, boxes, cells, deg, separa, portas };
}
/* confere o que foi sorteado; devolve a lista de defeitos (vazia = serve) */
export function defeitos(m) {
  const q = [], D = m.portas.map((p) => flood(m, p % GS, (p / GS) | 0)); if (m.cells.some((c) => D[0][c] < 0)) q.push('casa isolada'); if (m.portas.some((p) => m.solid[p])) q.push('saída tapada'); if (m.cells.some((c) => m.separa(c))) q.push('gargalo entre saídas');
  if (m.boxes.length < 9) q.push('faltam recipientes'); if (D.some((d) => m.portas.some((p) => d[p] > 18))) q.push('saídas longe demais'); const b = m.cells.filter((c) => m.deg(c % GS, (c / GS) | 0) === 1).length; if (b > 7) q.push('becos demais'); return q;
}
export function regionMap(r) {
  if (cache[r]) return cache[r]; let m; for (let t = 0; t < 80; t++) { m = sorteia(r, 7001 + r * 97 + Math.imul(semente, 48271) + t * 1000003); m.tentativas = t + 1; if (!defeitos(m).length) break; } return (cache[r] = m);
}
/* pode ir da casa (x,y) na direção d? devolve casa, 'porta' ou null */
export const pass = (m, x, y, d) => { if (GATE[d][0] === x && GATE[d][1] === y && m.gates[d] >= 0) return 'porta'; if (m.wall(x, y, d)) return null; const nx = x + DX[d], ny = y + DY[d]; return m.solid[at(nx, ny)] ? null : [nx, ny]; };
/* distância em passos a partir de uma casa; block marca casas ocupadas */
export function flood(m, x, y, block = null) { const D = new Int16Array(GS * GS).fill(-1), q = [at(x, y)]; D[q[0]] = 0; for (let i = 0; i < q.length; i++) { const c = q[i], cx = c % GS, cy = (c / GS) | 0; for (let d = 0; d < 4; d++) { if (m.wall(cx, cy, d)) continue; const e = at(cx + DX[d], cy + DY[d]); if (D[e] < 0 && !m.solid[e] && !(block && block.has(e))) { D[e] = D[c] + 1; q.push(e); } } } return D; }
/* primeira direção de (x,y) até o alvo */
export function toward(m, x, y, tx, ty, block = null) { const b = block && new Set(block); if (b) { b.delete(at(x, y)); b.delete(at(tx, ty)); } const D = flood(m, tx, ty, b), here = D[at(x, y)]; if (here <= 0) return -1; for (let d = 0; d < 4; d++) { if (m.wall(x, y, d)) continue; const nx = x + DX[d], ny = y + DY[d]; if (D[at(nx, ny)] === here - 1) return d; } return -1; }
/* linha de visão entre centros de casas */
export function sight(m, x0, y0, x1, y1, range = 6) {
  const dx = x1 - x0, dy = y1 - y0; if (!dx && !dy) return true; if (Math.max(Math.abs(dx), Math.abs(dy)) > range) return false;
  const n = Math.max(Math.abs(dx), Math.abs(dy)) * 4; let px = x0, py = y0;
  for (let i = 1; i <= n; i++) { const x = Math.round(x0 + (dx * i) / n + 1e-6), y = Math.round(y0 + (dy * i) / n + 1e-6); if (x === px && y === py) continue; if (x !== px && y !== py) { const a = !m.wall(px, py, x > px ? 1 : 3) && !m.wall(x, py, y > py ? 2 : 0), b = !m.wall(px, py, y > py ? 2 : 0) && !m.wall(px, y, x > px ? 1 : 3); if (!a && !b) return false; } else if (m.wall(px, py, x > px ? 1 : x < px ? 3 : y > py ? 2 : 0)) return false; px = x; py = y; }
  return true;
}
