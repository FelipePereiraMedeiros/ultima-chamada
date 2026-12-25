/* Combate: como cada arma ataca e o que cada campeão faz.
   As habilidades são dados. O simulador (sim.js) só conhece as operações genéricas listadas em `ops`:
     dash {d,t,m,w}        avança d em t segundos, ferindo quem estiver no caminho se houver m
     blink {d}             some e reaparece
     cone {r,arc,m}        leque à frente
     circ {at,r,m,delay}   círculo em si ('eu') ou no ponto mirado ('ponto')
     proj {n,spread,sp,range,m,w,gap,homing,pierce,boom}  projéteis
     zona {at,r,dur,tick,m,follow}  área que fere aos poucos
     cura {v}, buff {id,dur,...}
   Efeitos nos atingidos: stun (s), slow [fração, s], bleed (s), knock (m), pull, drain (fração do dano vira vida). */
import { HEROES } from './heroes.js';

/* Vida, cura e danos fixos dos dados originais são multiplicados por isto: o combate em tempo real pede lutas mais longas. */
export const HPX = 2.8;

/* mult mantém o dano por segundo parecido entre os tipos; a diferença está em alcance, área e efeito. */
export const ATK = {
  espada: { range: 2.8, arc: 2.0, iv: 0.72, wind: 0.14, mult: 0.92, d: 'Corte equilibrado. +6% de crítico.', crit: 0.06 },
  machado: { range: 3.1, arc: 2.9, iv: 0.95, wind: 0.26, mult: 1.2, d: 'Arco enorme: acerta todos ao redor da frente.' },
  martelo: { range: 2.7, arc: 1.4, iv: 1.0, wind: 0.3, mult: 1.27, d: 'Pesada: ignora 35% da defesa e o 3º golpe atordoa.', pierce: 0.35, stun3: 0.5 },
  adaga: { range: 2.3, arc: 1.4, iv: 0.5, wind: 0.08, mult: 0.69, d: 'Rápida: golpes pelas costas são críticos.', crit: 0.05, back: true },
  arco: { range: 11.5, iv: 0.95, wind: 0.16, mult: 0.92, sp: 26, d: 'De longe. O primeiro virote em cada alvo causa +50%.', opener: 1.5 },
  cajado: { range: 9.5, iv: 0.92, wind: 0.2, mult: 0.86, sp: 14, homing: 3.2, d: 'Orbes que perseguem. Habilidades: +15% de dano, −15% de recarga.', skillCd: 0.85, skillDmg: 1.15 },
  lanca: { range: 4.0, arc: 0.8, iv: 0.82, wind: 0.17, mult: 1.0, d: 'Longo alcance: na ponta, causa +20% e atrasa o alvo.', tip: 1.2 },
};

/* Habilidade de arma (tecla 2) */
export const WSKILL = {
  espada: { n: 'Estocada', d: 'Avança e atravessa quem estiver à frente.', cd: 9, aim: 'dir', range: 6, ops: [{ k: 'dash', d: 6, t: 0.2, m: 1.35, w: 1.3 }], fx: 'aco' },
  machado: { n: 'Ceifa Giratória', d: 'Gira a foice e corta tudo em volta.', cd: 10, aim: 'eu', range: 3.6, cast: 0.2, ops: [{ k: 'circ', at: 'eu', r: 3.8, m: 1.5 }], fx: 'aco' },
  martelo: { n: 'Abalo', d: 'Racha o chão à frente e atordoa por 0,9 s.', cd: 12, aim: 'dir', range: 4.5, cast: 0.35, ops: [{ k: 'circ', at: 'frente', d: 2.4, r: 2.9, m: 1.3, stun: 0.9 }], fx: 'pedra' },
  adaga: { n: 'Passo Sombrio', d: 'Reaparece à frente; o próximo golpe é crítico.', cd: 9, aim: 'dir', range: 6.5, ops: [{ k: 'blink', d: 6 }, { k: 'buff', id: 'certeiro', dur: 3 }], fx: 'sombra' },
  arco: { n: 'Salva', d: 'Cinco virotes em leque.', cd: 10, aim: 'dir', range: 9, cast: 0.18, ops: [{ k: 'proj', n: 5, spread: 0.62, sp: 24, range: 10, m: 0.6, w: 0.5 }], fx: 'aco' },
  cajado: { n: 'Orbe Rúnico', d: 'Um orbe que explode e deixa os atingidos lentos.', cd: 11, aim: 'dir', range: 11, cast: 0.25, ops: [{ k: 'proj', n: 1, sp: 13, range: 12, m: 1.4, w: 0.8, boom: 2.8, slow: [0.4, 1.6] }], fx: 'runa' },
  lanca: { n: 'Varredura', d: 'Empurra os inimigos e os deixa lentos.', cd: 10, aim: 'dir', range: 5, cast: 0.18, ops: [{ k: 'cone', r: 5, arc: 2.4, m: 1.15, knock: 3, slow: [0.35, 1.8] }], fx: 'aco' },
};

const K = [
  { key: 'criatura', passive: 'baluarte', pn: 'Carne Costurada', pd: 'Recebe 12% menos dano.',
    q: { n: 'Punho Galvânico', d: 'Investida com um soco carregado de relâmpago.', cd: 11, aim: 'dir', range: 5.5, ops: [{ k: 'dash', d: 3.4, t: 0.18 }, { k: 'cone', r: 3.4, arc: 2, m: 1.9, stun: 0.35 }], fx: 'raio' },
    r: { n: 'Tempestade Viva', d: 'Por 5 s, relâmpagos fulminam quem chegar perto.', cd: 55, aim: 'eu', range: 5, ops: [{ k: 'zona', at: 'eu', r: 4.8, dur: 5, tick: 0.5, m: 0.42, follow: true }], fx: 'raio' } },
  { key: 'mumia', passive: 'regen', pn: 'Sono Milenar', pd: 'Recupera vida o tempo todo.',
    q: { n: 'Bênção das Areias', d: 'Recupera 30% da vida e ergue areia que atrasa.', cd: 16, aim: 'eu', range: 4, cura: true, ops: [{ k: 'cura', v: 0.3 }, { k: 'circ', at: 'eu', r: 4, m: 0.7, slow: [0.45, 2] }], fx: 'areia' },
    r: { n: 'Praga dos Escaravelhos', d: 'Um enxame devora a área mirada por 5 s.', cd: 55, aim: 'ponto', range: 9, cast: 0.3, ops: [{ k: 'zona', at: 'ponto', r: 4.6, dur: 5, tick: 0.5, m: 0.42, slow: [0.35, 0.7] }], fx: 'areia' } },
  { key: 'dracula', passive: 'vampirismo', pn: 'Sede Imortal', pd: 'Recupera 8% do dano que causa.',
    q: { n: 'Beijo Rubro', d: 'Drena o alvo e cura metade do dano.', cd: 11, aim: 'dir', range: 5, cast: 0.15, ops: [{ k: 'cone', r: 5, arc: 1.5, m: 1.45, drain: 0.5 }], fx: 'sangue' },
    r: { n: 'Revoada', d: 'Desfaz-se em morcegos: intocável, atravessa e fere.', cd: 50, aim: 'dir', range: 11, ops: [{ k: 'buff', id: 'intocavel', dur: 0.8 }, { k: 'dash', d: 11, t: 0.75, m: 2.1, w: 2, drain: 0.4 }], fx: 'morcego' } },
  { key: 'lobisomem', passive: 'furia', pn: 'Fúria da Lua Cheia', pd: 'Com menos de metade da vida, +25% de dano.',
    q: { n: 'Garras Dilacerantes', d: 'Salta sobre o alvo e faz sangrar.', cd: 10, aim: 'dir', range: 6.5, ops: [{ k: 'dash', d: 4.6, t: 0.24 }, { k: 'cone', r: 3, arc: 2.2, m: 1.5, bleed: 4 }], fx: 'garra' },
    r: { n: 'Lua Cheia', d: 'Por 8 s: mais veloz, ataca 35% mais rápido e rouba vida.', cd: 55, aim: 'eu', range: 6, ops: [{ k: 'buff', id: 'fera', dur: 8 }, { k: 'circ', at: 'eu', r: 3.5, m: 0.8, slow: [0.4, 1.5] }], fx: 'garra' } },
  { key: 'sereia', passive: 'rastreador', pn: 'Ouvido das Marés', pd: 'Mostra no mapa os campeões das regiões vizinhas; +50% de experiência de criaturas.',
    q: { n: 'Canto Dilacerante', d: 'Uma nota que fere tudo à frente.', cd: 10, aim: 'dir', range: 7.5, cast: 0.25, ops: [{ k: 'cone', r: 7.5, arc: 0.95, m: 1.7, slow: [0.25, 1.2] }], fx: 'som' },
    r: { n: 'Maré Cheia', d: 'Uma onda larga arrasta todos no caminho.', cd: 50, aim: 'dir', range: 14, cast: 0.35, ops: [{ k: 'proj', n: 1, sp: 13, range: 15, m: 2.1, w: 3, pierce: true, knock: 5, slow: [0.4, 2] }], fx: 'mare' } },
  { key: 'helsing', passive: 'precisao', pn: 'Olho de Caçador', pd: 'Enxerga mais longe e tem +15% de crítico.',
    q: { n: 'Virotes de Prata', d: 'Dois disparos que atravessam os alvos.', cd: 10, aim: 'dir', range: 13, cast: 0.12, ops: [{ k: 'proj', n: 2, gap: 0.14, sp: 32, range: 14, m: 0.95, w: 0.5, pierce: true }], fx: 'prata' },
    r: { n: 'Sol Engarrafado', d: 'Estilhaça luz do dia: fere e atordoa por 1,2 s.', cd: 50, aim: 'ponto', range: 9, cast: 0.25, ops: [{ k: 'circ', at: 'ponto', r: 4.6, m: 2.1, delay: 0.55, stun: 1.2 }], fx: 'luz' } },
  { key: 'fantasma', passive: 'saqueador', pn: 'Senhor dos Alçapões', pd: 'Vasculha 40% mais rápido e às vezes acha um item extra.',
    q: { n: 'Laço Traiçoeiro', d: 'Laça o primeiro alvo, puxa para perto e faz sangrar.', cd: 11, aim: 'dir', range: 9, cast: 0.15, ops: [{ k: 'proj', n: 1, sp: 24, range: 9.5, m: 1.35, w: 0.7, pull: true, bleed: 3 }], fx: 'sombra' },
    r: { n: 'Queda do Lustre', d: 'O lustre despenca sobre a área mirada.', cd: 50, aim: 'ponto', range: 9, cast: 0.2, ops: [{ k: 'circ', at: 'ponto', r: 4, m: 2.8, delay: 0.95, stun: 0.6 }], fx: 'lustre' } },
  { key: 'medusa', passive: 'ferreiro', pn: 'Dádiva de Atena', pd: 'Forja na metade do tempo; armaduras protegem 25% mais.',
    q: { n: 'Olhar de Pedra', d: 'Petrifica quem estiver à frente por 1,1 s.', cd: 14, aim: 'dir', range: 6.5, cast: 0.3, ops: [{ k: 'cone', r: 6.5, arc: 0.9, m: 1.05, stun: 1.1 }], fx: 'pedra' },
    r: { n: 'Jardim de Estátuas', d: 'Todos ao redor viram pedra por 1,7 s.', cd: 60, aim: 'eu', range: 6, cast: 0.4, ops: [{ k: 'circ', at: 'eu', r: 6, m: 1.3, stun: 1.7 }], fx: 'pedra' } },
  { key: 'morgana', passive: 'arcano', pn: 'Mente Arcana', pd: 'Todas as habilidades recarregam 20% mais rápido.',
    q: { n: 'Fogo Feérico', d: 'Labaredas verdes brotam no ponto mirado.', cd: 11, aim: 'ponto', range: 9, cast: 0.2, ops: [{ k: 'circ', at: 'ponto', r: 2.9, m: 2.0, delay: 0.4 }], fx: 'fogo' },
    r: { n: 'Eclipse', d: 'O céu se fecha sobre a área e a consome por 4 s.', cd: 55, aim: 'ponto', range: 10, cast: 0.35, ops: [{ k: 'zona', at: 'ponto', r: 5.2, dur: 4, tick: 0.5, m: 0.55, slow: [0.25, 0.7] }], fx: 'eclipse' } },
  { key: 'noiva', passive: 'herbalista', pn: 'Buquê Eterno', pd: 'Comidas e poções restauram 40% a mais.',
    q: { n: 'Véu do Além', d: 'Fere ao redor e corta pela metade o dano recebido por 4 s.', cd: 13, aim: 'eu', range: 3.6, ops: [{ k: 'circ', at: 'eu', r: 3.8, m: 1.15 }, { k: 'buff', id: 'escudo', dur: 4, v: 0.5 }], fx: 'veu' },
    r: { n: 'Cortejo Fúnebre', d: 'Seis almas perseguem os inimigos próximos.', cd: 50, aim: 'dir', range: 12, cast: 0.3, ops: [{ k: 'proj', n: 6, spread: 2.2, gap: 0.06, sp: 10, range: 18, m: 0.55, w: 0.7, homing: 5, slow: [0.2, 1] }], fx: 'veu' } },
];
HEROES.forEach((h, i) => Object.assign(h, K[i]));
export { HEROES };

/* Criaturas: atributos em data.js; aqui, o corpo e o golpe. Todo golpe é anunciado no chão antes de cair (wind). */
export const MKIT = {
  lobo: { sp: 6.2, rad: 0.55, h: 1, atk: [{ k: 'cone', r: 2.4, arc: 1.5, wind: 0.45, cd: 1.5, m: 1, dash: 1.6 }] },
  goblin: { sp: 5.4, rad: 0.45, h: 1.5, atk: [{ k: 'cone', r: 2.3, arc: 1.4, wind: 0.4, cd: 1.3, m: 1 }] },
  aranha: { sp: 5.2, rad: 0.7, h: 0.9, atk: [{ k: 'cone', r: 2.4, arc: 1.4, wind: 0.45, cd: 1.6, m: 1 }, { k: 'proj', r: 8, sp: 12, wind: 0.5, cd: 5, m: 0.6, w: 0.7, slow: [0.5, 2] }] },
  esqueleto: { sp: 4.6, rad: 0.5, h: 1.9, atk: [{ k: 'cone', r: 2.8, arc: 1.7, wind: 0.55, cd: 1.7, m: 1 }] },
  ogro: { sp: 4.4, rad: 0.9, h: 2.4, atk: [{ k: 'cone', r: 3.4, arc: 1.8, wind: 0.6, cd: 2, m: 1 }, { k: 'circ', r: 3.6, wind: 0.95, cd: 7, m: 1.4, stun: 0.5 }] },
  espectro: { sp: 5, rad: 0.55, h: 2, atk: [{ k: 'proj', r: 8.5, sp: 9, wind: 0.5, cd: 2, m: 0.9, w: 0.7, homing: 1.6 }, { k: 'circ', r: 3, wind: 0.7, cd: 7, m: 1.2, slow: [0.4, 1.6] }] },
  troll: { sp: 4.2, rad: 1.1, h: 2.6, atk: [{ k: 'cone', r: 3.8, arc: 2, wind: 0.65, cd: 2, m: 1 }, { k: 'poca', r: 8, area: 2.4, wind: 0.8, cd: 7, m: 0.35, dur: 4 }] },
  golem: { sp: 3.9, rad: 1.1, h: 3, atk: [{ k: 'cone', r: 3.8, arc: 1.3, wind: 0.75, cd: 2.2, m: 1.1 }, { k: 'circ', r: 4.6, wind: 1.1, cd: 8, m: 1.5, stun: 0.8 }] },
  wyrm: { sp: 5, rad: 1.8, h: 3.4, atk: [{ k: 'cone', r: 5, arc: 1.2, wind: 0.65, cd: 2, m: 1 }, { k: 'circ', r: 5.6, wind: 1.05, cd: 8, m: 1.2, knock: 5 }, { k: 'sopro', r: 10, arc: 0.7, wind: 0.95, cd: 9, m: 1.3, bleed: 4 }] },
};
