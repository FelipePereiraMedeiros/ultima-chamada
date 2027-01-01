/* Combate por turnos: o que cada arma e cada campeão faz na grade. Nomes e efeitos visuais vêm de kits.js.
   Forma do golpe (at):
     alvo   um inimigo ao alcance r            linha  todos em linha reta até r casas
     leque  cone à frente, r casas             volta  todos a até r casas
     area   o alvo e quem estiver a 1 casa     eu     só quem usa
   dash leva até o alvo; solo: também vale sem alvo nenhum, só pelo efeito em quem usa.
   m multiplica o ataque; tempos em turnos; cd recarga; vg vigor. */
import { HEROES, WSKILL } from './kits.js';
export { HEROES };
export const HPX = 2;

export const TW = {
  espada: { rng: 1, m: 1, crit: 0.06, d: 'Corte equilibrado: +6% de crítico, e ao defender devolve o golpe com força.' },
  machado: { rng: 1, m: 1.24, sweep: 0.6, d: 'Acerta o alvo e fere também quem mais estiver encostado em você.' },
  martelo: { rng: 1, m: 1.08, pierce: 0.35, stun3: 1, d: 'Ignora 35% da defesa; o 3º golpe seguido atordoa por 1 turno.' },
  adaga: { rng: 1, m: 0.585, hits: 2, crit: 0.05, back: true, d: 'Dois golpes por turno. Pelas costas, sempre crítico.' },
  arco: { rng: 5, m: 0.74, near: 0.7, opener: 1.35, d: 'Alcança 5 casas, mas bate mais fraco. O primeiro virote em cada alvo causa +35%; colado, −30%.' },
  cajado: { rng: 4, m: 0.7, near: 0.8, skillDmg: 1.15, skillCd: 0.85, d: 'Alcança 4 casas, mas bate mais fraco; colado, −20%. Habilidades: +15% de dano e recarga menor.' },
  lanca: { rng: 2, line: true, m: 1.12, tip: 1.25, near: 0.92, d: 'Alcança 2 casas em linha reta: na ponta, +25%; colado, −8%.' },
  punho: { rng: 1, m: 0.5, d: 'Soco: fraco. Ache uma arma.' },
};
/* segundo tipo de arma de cada campeão */
export const SEGUNDA = { criatura: 'machado', mumia: 'martelo', dracula: 'cajado', lobisomem: 'machado', sereia: 'cajado', helsing: 'espada', fantasma: 'arco', medusa: 'arco', morgana: 'adaga', noiva: 'adaga' };
/* domínio da arma, de D a S: começa em B na arma do campeão, C na segunda e D nas outras, e sobe com abates feitos com ela na mão.
   SOBE: pontos para sair de D, C, B e A. Medido em 200 partidas: metade dos campeões junta até 5 pontos, os finalistas 16, o vencedor 23. */
export const RANK = ['D', 'C', 'B', 'A', 'S'], FORCA = [0.5, 0.75, 1, 1.12, 1.25], MIRA = [0, 0, 0, 0.04, 0.08], SOBE = [3, 5, 8, 12], RECARGA_S = 0.8;
export const rankIni = (hero, wt) => { const h = HEROES[hero]; return wt === 'punho' || wt === h.wt ? 2 : wt === SEGUNDA[h.key] ? 1 : 0; };
export const rankDe = (u, wt) => (wt === 'punho' ? 2 : Math.min(4, rankIni(u.hero, wt) + (u.mastery[wt] || 0)));
/* quanto vale um abate */
const GRANDES = new Set(['ogro', 'golem', 'troll']);
export const pontos = (v) => (v.kind === 'c' ? 3 : v.mon === 'wyrm' ? 4 : v.elite || GRANDES.has(v.mon) ? 2 : 1);

const A = (o) => ({ vg: 8, ...o });
const W = {
  espada: A({ d: 'Avança até 2 casas e atinge o alvo com força.', cd: 6, at: 'alvo', r: 3, m: 1.6, dash: true }),
  machado: A({ d: 'Gira a foice e corta todos em volta.', cd: 6, at: 'volta', r: 1, m: 1.5 }),
  martelo: A({ d: 'Racha o chão: fere à frente e atordoa por 1 turno.', cd: 7, at: 'leque', r: 2, m: 1.3, stun: 1 }),
  adaga: A({ d: 'Some e reaparece junto do alvo, com um golpe crítico.', cd: 6, at: 'alvo', r: 4, m: 1.1, dash: true, sure: true }),
  arco: A({ d: 'Vários virotes: fere todos à frente, até 4 casas.', cd: 6, at: 'leque', r: 4, m: 1.35 }),
  cajado: A({ d: 'Um orbe que explode em volta do alvo e atrasa.', cd: 6, at: 'area', r: 5, m: 1.4, slow: 2 }),
  lanca: A({ d: 'Fere à frente e empurra uma casa para trás.', cd: 6, at: 'leque', r: 2, m: 1.4, push: 1 }),
};
const H = {
  criatura: { q: A({ d: 'Avança com um soco carregado de relâmpago e atordoa por 1 turno.', cd: 8, vg: 10, at: 'alvo', r: 2, m: 1.5, dash: true, stun: 1 }), r: A({ d: 'Por 5 turnos, relâmpagos fulminam quem estiver a até 2 casas.', cd: 26, vg: 20, at: 'eu', aura: { r: 2, m: 0.58, dur: 5 } }) },
  mumia: { q: A({ d: 'Recupera 15% da vida e atrasa quem estiver encostado.', cd: 11, vg: 12, at: 'volta', r: 1, m: 0.7, slow: 2, heal: 0.15 }), r: A({ d: 'Um enxame cobre a área do alvo e a devora por 5 turnos.', cd: 26, vg: 20, at: 'area', r: 5, zone: { m: 0.48, dur: 5, slow: 1 } }) },
  dracula: { q: A({ d: 'Drena um alvo a até 2 casas e cura metade do dano.', cd: 7, vg: 10, at: 'alvo', r: 2, m: 1.55, drain: 0.5 }), r: A({ d: 'Vira morcegos: atravessa até 4 casas ferindo todos, intocável até o próximo turno.', cd: 24, vg: 20, at: 'linha', r: 4, m: 2.2, drain: 0.4, through: true, buff: ['intocavel', 1] }) },
  lobisomem: { q: A({ d: 'Salta até 3 casas sobre o alvo e faz sangrar por 4 turnos.', cd: 6, vg: 10, at: 'alvo', r: 3, m: 1.65, dash: true, bleed: 4 }), r: A({ d: 'Por 7 turnos: +25% de dano e parte dele vira vida. Atrasa quem está perto.', cd: 26, vg: 18, at: 'volta', r: 1, m: 0.8, slow: 2, buff: ['fera', 7] }) },
  sereia: { q: A({ d: 'Uma nota que fere tudo à frente, até 3 casas.', cd: 6, vg: 10, at: 'leque', r: 3, m: 1.8, slow: 1 }), r: A({ d: 'Uma onda corre até 6 casas, fere e empurra todos.', cd: 24, vg: 20, at: 'linha', r: 6, m: 2.6, push: 2, slow: 2 }) },
  helsing: { q: A({ d: 'Dois disparos que atravessam até 6 casas em linha.', cd: 6, vg: 10, at: 'linha', r: 6, m: 1.75 }), r: A({ d: 'Estilhaça luz do dia no alvo: fere em volta e atordoa por 1 turno.', cd: 24, vg: 20, at: 'area', r: 5, m: 2.1, stun: 1 }) },
  fantasma: { q: A({ d: 'Laça um alvo a até 4 casas e puxa para perto.', cd: 7, vg: 10, at: 'alvo', r: 4, m: 1.6, pull: true }), r: A({ d: 'O lustre despenca sobre o alvo e fere quem estiver em volta.', cd: 24, vg: 20, at: 'area', r: 5, m: 2.6 }) },
  medusa: { q: A({ d: 'Petrifica quem estiver à frente, até 3 casas, por 1 turno, e deixa lento por 3.', cd: 7, vg: 11, at: 'leque', r: 3, m: 1.3, stun: 1, slow: 3 }), r: A({ d: 'Todos a até 3 casas viram pedra por 2 turnos.', cd: 28, vg: 22, at: 'volta', r: 3, m: 1.85, stun: 2 }) },
  morgana: { q: A({ d: 'Labaredas brotam sob o alvo e ferem em volta.', cd: 6, vg: 10, at: 'area', r: 5, m: 1.5 }), r: A({ d: 'O céu se fecha sobre a área do alvo e a consome por 4 turnos.', cd: 26, vg: 20, at: 'area', r: 6, zone: { m: 0.85, dur: 4, slow: 1 } }) },
  noiva: { q: A({ d: 'Desliza até 3 casas, fere o alvo e quem estiver junto dele, e corta pela metade o dano recebido por 3 turnos. Sem alvo, só protege.', cd: 8, vg: 12, at: 'area', r: 3, m: 1.4, dash: true, solo: true, buff: ['escudo', 3, 0.5] }), r: A({ d: 'Almas perseguem todos os inimigos a até 4 casas.', cd: 24, vg: 20, at: 'volta', r: 4, m: 2.3, slow: 2 }) },
};
/* junta nome e efeito visual */
for (const k in W) Object.assign(W[k], { n: WSKILL[k].n, fx: WSKILL[k].fx });
HEROES.forEach((h) => { const o = H[h.key]; h.tq = { n: h.q.n, fx: h.q.fx, ...o.q }; h.tr = { n: h.r.n, fx: h.r.fx, ...o.r }; });
export const WS = W;
export const PASSIVE = { baluarte: 'Recebe 7% menos dano.', regen: 'Recupera um pouco de vida a cada turno.', vampirismo: 'Recupera 8% do dano que causa.', precisao: 'Enxerga uma casa mais longe, erra menos e tem +10% de crítico.', saqueador: 'Vasculha em 1 turno e às vezes acha um item extra.', ferreiro: 'Forja em 1 turno; armaduras protegem 25% mais.', arcano: 'Todas as habilidades recarregam 20% mais rápido.' };

/* Criaturas: heavy é o golpe anunciado (um turno de preparo, dá tempo de defender ou recuar) */
export const TM = {
  lobo: { h: 1, slow: 0 }, goblin: { h: 1.5, slow: 0 }, aranha: { h: 0.9, slow: 0, far: { r: 3, m: 0.6, slow: 2, fx: 'aranha' } }, esqueleto: { h: 1.9, slow: 0 },
  ogro: { h: 2.4, slow: 1, heavy: { m: 1.9, stun: 1 } }, espectro: { h: 2, slow: 0, far: { r: 3, m: 0.85, fx: 'espectro' } }, troll: { h: 2.6, slow: 1, heavy: { m: 1.8, bleed: 3 } },
  golem: { h: 3, slow: 1, heavy: { m: 2, stun: 1 } }, wyrm: { h: 3.4, slow: 0, heavy: { m: 1.7, bleed: 4, line: 3 } },
};
