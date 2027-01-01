/* Dons: nos níveis 6 e 9 o campeão escolhe um de dois. 'ab' altera a habilidade q ou r; 'st' soma nos atributos
   (cd multiplica a recarga de todas as habilidades). u.dons guarda as escolhas, na ordem: [0 ou 1, 0 ou 1]. */
import { HEROES, WS } from './moves.js';
import { ITEMS } from './data.js';
export const DOM_NV = [6, 9];
const q = (n, d, ab) => ({ n, d, k: 'q', ab }), r = (n, d, ab) => ({ n, d, k: 'r', ab }), s = (n, d, st) => ({ n, d, st });
export const DONS = {
  criatura: [[q('Punho Sobrecarregado', 'Punho Galvânico causa 27% mais dano e recarrega 1 turno antes.', { m: 1.9, cd: 7 }), s('Costura Dupla', '+5 de defesa.', { def: 5 })],
    [r('Tempestade Longa', 'Tempestade Viva dura 8 turnos em vez de 5.', { aura: { r: 2, m: 0.58, dur: 8 } }), s('Coração Galvânico', '+40 de vida e devolve 12% do dano recebido de perto.', { hp: 20, thorns: 0.12 })]],
  mumia: [[q('Areias Fundas', 'Bênção das Areias cura 24% da vida em vez de 15%.', { heal: 0.24 }), s('Toque da Peste', 'Golpes com arma têm +25% de chance de fazer sangrar.', { sangra: 0.25 })],
    [r('Enxame Faminto', 'Praga dos Escaravelhos causa 40% mais dano.', { zone: { m: 0.67, dur: 5, slow: 1 } }), s('Pele de Resina', '+6 de defesa.', { def: 6 })]],
  dracula: [[s('Sede Antiga', 'Recupera 14% do dano que causa em vez de 8%.', { leech: 0.06 }), q('Presa Longa', 'Beijo Rubro alcança 3 casas e recarrega 1 turno antes.', { r: 3, cd: 6 })],
    [r('Bando Inquieto', 'Revoada recarrega em 16 turnos em vez de 24.', { cd: 16 }), s('Hora da Caça', '+12% de chance de crítico.', { crit: 0.12 })]],
  lobisomem: [[q('Salto Longo', 'Garras Dilacerantes alcança 4 casas e recarrega 1 turno antes.', { r: 4, cd: 5 }), s('Couro Grosso', '+5 de defesa.', { def: 5 })],
    [r('Lua Que Não Se Põe', 'Lua Cheia dura 11 turnos em vez de 7.', { buff: ['fera', 11] }), s('Garras Fundas', 'Golpes com arma têm +25% de chance de fazer sangrar.', { sangra: 0.25 })]],
  sereia: [[q('Nota Sustentada', 'Canto Dilacerante alcança 4 casas e atrasa por 2 turnos.', { r: 4, slow: 2 }), s('Escamas de Sal', 'Devolve 15% do dano recebido de perto.', { thorns: 0.15 })],
    [r('Maré Viva', 'Maré Cheia causa 27% mais dano.', { m: 3.3 }), s('Fôlego Sem Fim', 'Todas as habilidades recarregam 20% mais rápido.', { cd: 0.8 })]],
  helsing: [[q('Prata Dobrada', 'Virotes de Prata causa 25% mais dano.', { m: 2.19 }), s('Mira Fria', '+10% de chance de crítico.', { crit: 0.1 })],
    [r('Frasco Reserva', 'Sol Engarrafado recarrega em 16 turnos em vez de 24.', { cd: 16 }), s('Casaco Forrado', '+40 de vida e +3 de defesa.', { hp: 20, def: 3 })]],
  fantasma: [[q('Corda Comprida', 'Laço Traiçoeiro alcança 5 casas e recarrega 1 turno antes.', { r: 5, cd: 6 }), s('Passo de Bastidor', 'Recebe 9% menos dano sem precisar defender.', { block: 0.15 })],
    [r('Queda Dupla', 'Queda do Lustre também atordoa por 1 turno.', { stun: 1 }), s('Ato Final', '+12% de chance de crítico.', { crit: 0.12 })]],
  medusa: [[q('Olhar Fulminante', 'Olhar de Pedra causa 46% mais dano.', { m: 1.9 }), s('Veneno das Cobras', 'Golpes com arma têm +25% de chance de fazer sangrar.', { sangra: 0.25 })],
    [r('Jardim Faminto', 'Jardim de Estátuas recarrega em 19 turnos em vez de 28.', { cd: 19 }), s('Égide', '+6 de defesa.', { def: 6 })]],
  morgana: [[q('Brasa Alta', 'Fogo Feérico causa 25% mais dano.', { m: 1.88 }), s('Pacto de Sangue', 'Recupera 8% do dano que causa.', { leech: 0.08 })],
    [r('Eclipse Total', 'Eclipse dura 6 turnos em vez de 4.', { zone: { m: 0.85, dur: 6, slow: 1 } }), s('Mente Desperta', 'Todas as habilidades recarregam 15% mais rápido.', { cd: 0.85 })]],
  noiva: [[q('Véu Espesso', 'A proteção de Véu do Além dura 5 turnos em vez de 3.', { buff: ['escudo', 5, 0.5] }), s('Espinhos do Buquê', 'Devolve 15% do dano recebido de perto.', { thorns: 0.15 })],
    [r('Cortejo Numeroso', 'Cortejo Fúnebre causa 26% mais dano.', { m: 2.9 }), s('Voto Eterno', '+40 de vida, e recupera um pouco a cada turno.', { hp: 20, regen: 1 })]],
};
export const opcoes = (u) => DONS[HEROES[u.hero].key];
export const meus = (u) => (u.dons || []).map((c, i) => opcoes(u)[i][c]);
/* qual escolha está pendente (0 ou 1), ou -1 */
export const pendente = (u) => { const n = u.dons.length; return n < DOM_NV.length && u.level >= DOM_NV[n] ? n : -1; };
const pronto = new Map();
export function abilityOf(u, k) {
  if (k === 'w') { const w = ITEMS[u.equip.arma]; return w ? WS[w.wt] : null; }
  const h = HEROES[u.hero], a = k === 'q' ? h.tq : h.tr; if (!u.dons || !u.dons.length) return a;
  const id = u.hero + k + u.dons.join(''); let o = pronto.get(id); if (!o) { o = a; for (const x of meus(u)) if (x.k === k) o = { ...o, ...x.ab, d: `${o.d} ${x.n}: ${x.d}` }; pronto.set(id, o); } return o;
}
