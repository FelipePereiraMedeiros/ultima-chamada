/* Última Chama — dados do jogo.
   Os amaldiçoados são releituras de figuras clássicas do terror e do mito (domínio público e folclore);
   textos, itens, receitas e regiões foram escritos para este jogo. */

export const RARITY = ['Comum', 'Incomum', 'Raro', 'Épico', 'Lendário'];
export const WTYPES = {
  espada: 'Lâmina', machado: 'Foice', martelo: 'Maça', adaga: 'Punhal',
  arco: 'Besta', cajado: 'Cetro', lanca: 'Lança',
};
export const SLOTS = ['arma', 'cabeca', 'corpo', 'maos', 'pes', 'amuleto'];
export const SLOT_NAMES = {
  arma: 'Arma', cabeca: 'Cabeça', corpo: 'Corpo', maos: 'Mãos', pes: 'Pés', amuleto: 'Amuleto',
};
export const INV_CAP = 12;

export const ITEMS = {};
const mat = (id, n, r = 0) => { ITEMS[id] = { id, n, t: 'material', r }; };
const wep = (id, n, wt, atk, r, fx = {}) => { ITEMS[id] = { id, n, t: 'arma', wt, atk, r, ...fx }; };
const arm = (id, n, slot, r, bonus) => { ITEMS[id] = { id, n, t: 'armadura', slot, r, ...bonus }; };
const con = (id, n, r, hp, vigor) => { ITEMS[id] = { id, n, t: 'consumivel', r, hp, vigor }; };

/* Materiais */
mat('galho', 'Estaca de Freixo');
mat('pedra', 'Lasca de Lápide');
mat('ferro', 'Ferro Frio');
mat('couro', 'Couro Curtido');
mat('pano', 'Linho de Mortalha');
mat('corda', 'Corda de Forca');
mat('osso', 'Osso Antigo');
mat('carvao', 'Brasa de Fornalha');
mat('carne', 'Carne de Caça');
mat('agua', 'Água Benta');
mat('cogumelo', 'Cogumelo de Cripta');
mat('erva', 'Acônito');
mat('pena', 'Pena de Corvo', 1);
mat('prata', 'Prata Pura', 1);
mat('cristal', 'Cristal de Lua', 1);
mat('runa', 'Escaravelho de Ônix', 2);
mat('essencia', 'Ectoplasma', 2);
mat('escama', 'Escama da Serpe', 3);
mat('estelar', 'Centelha da Chama', 3);

/* Armas. Ninguém começa armado: as comuns e incomuns se acham pela ilha, as raras e épicas se forjam delas em uma e duas etapas.
   Duas rotas: metal bate mais forte; osso faz sangrar ou essência rouba vida (sangra: chance por golpe; leech: parte do dano). */
wep('espada_curta', 'Sabre Enferrujado', 'espada', 8, 0);
wep('espada_longa', 'Sabre de Cavalaria', 'espada', 16, 1);
wep('lamina_prata', 'Lâmina de Aço Frio', 'espada', 28, 2);
wep('lamina_runica', 'Lâmina Consagrada', 'espada', 44, 3);
wep('lamina_sangue', 'Lâmina Sangrenta', 'espada', 26, 2, { leech: 0.08 });
wep('lamina_voivoda', 'Lâmina do Voivoda', 'espada', 41, 3, { leech: 0.13 });
wep('alvorada', 'Aurora Rubra, a Lâmina do Juramento', 'espada', 64, 4);

wep('machadinha', 'Foice de Coveiro', 'machado', 9, 0);
wep('machado_guerra', 'Gadanha de Ferro', 'machado', 17, 1);
wep('machado_ossos', 'Gadanha Quebra-Ossos', 'machado', 29, 2);
wep('machado_runico', 'Gadanha do Carrasco', 'machado', 45, 3);
wep('foice_sombria', 'Foice Sombria', 'machado', 27, 2, { leech: 0.08 });
wep('gadanha_espectral', 'Gadanha Espectral', 'machado', 42, 3, { leech: 0.13 });
wep('ruina_wyrm', 'Ceifadora de Promessas', 'machado', 66, 4);

wep('martelo_ferreiro', 'Marreta de Pedreiro', 'martelo', 8, 0);
wep('malho_pedra', 'Malho de Lápide', 'martelo', 16, 1);
wep('martelo_guerra', 'Maça de Guerra', 'martelo', 28, 2);
wep('martelo_trovao', 'Maça Trovejante', 'martelo', 44, 3);
wep('maca_espinhos', 'Maça de Espinhos', 'martelo', 26, 2, { sangra: 0.35 });
wep('estrela_manha', 'Estrela da Manhã', 'martelo', 41, 3, { sangra: 0.55 });
wep('bigorna_ceu', 'Primeiro Relâmpago', 'martelo', 65, 4);

wep('faca', 'Estilete Enferrujado', 'adaga', 7, 0);
wep('adaga_afiada', 'Punhal Afiado', 'adaga', 15, 1);
wep('estilete_prata', 'Estilete de Aço Frio', 'adaga', 27, 2);
wep('punhal_sagrado', 'Punhal Sagrado', 'adaga', 43, 3);
wep('punhal_veneno', 'Punhal Sanguessuga', 'adaga', 25, 2, { leech: 0.08 });
wep('adaga_sombria', 'Punhal Profano', 'adaga', 40, 3, { leech: 0.13 });
wep('presa_noite', 'Presa da Meia-Noite', 'adaga', 63, 4);

wep('arco_curto', 'Besta de Mão', 'arco', 8, 0);
wep('arco_longo', 'Besta de Caça', 'arco', 16, 1);
wep('arco_composto', 'Besta de Repetição', 'arco', 28, 2);
wep('arco_arcano', 'Besta Abençoada', 'arco', 44, 3);
wep('besta_cacador', 'Besta do Caçador', 'arco', 26, 2, { sangra: 0.35 });
wep('besta_lunar', 'Besta de Mira Lunar', 'arco', 41, 3, { sangra: 0.55 });
wep('cantor_vento', 'Juízo de Prata', 'arco', 64, 4);

wep('cajado_aprendiz', 'Cetro Rachado', 'cajado', 8, 0);
wep('cajado_cristal', 'Cetro de Cristal', 'cajado', 16, 1);
wep('cajado_sabio', 'Cetro do Vidente', 'cajado', 28, 2);
wep('cajado_runico', 'Cetro dos Faraós', 'cajado', 44, 3);
wep('cetro_profano', 'Cetro Profano', 'cajado', 26, 2, { leech: 0.08 });
wep('cetro_almas', 'Cetro das Almas', 'cajado', 41, 3, { leech: 0.13 });
wep('cetro_eclipse', 'Cetro do Eclipse', 'cajado', 64, 4);

wep('lanca_caca', 'Arpão de Pescador', 'lanca', 8, 0);
wep('pique', 'Lança de Ferro Frio', 'lanca', 16, 1);
wep('alabarda', 'Alabarda', 'lanca', 28, 2);
wep('lanca_radiante', 'Tridente Lunar', 'lanca', 44, 3);
wep('lanca_ossea', 'Lança Farpada', 'lanca', 26, 2, { sangra: 0.35 });
wep('arpao_farpado', 'Arpão do Naufrágio', 'lanca', 41, 3, { sangra: 0.55 });
wep('ferrao_wyrm', 'Tridente do Abismo', 'lanca', 65, 4);

/* Proteções: cada parte do corpo dá uma coisa que se sente. Ferro e prata deixam mais pesada (defesa), pena e osso mais ágil.
     cabeça  vis: enxerga casas a mais       stun: atordoamento dura menos
     corpo   hp: vida                        mist: resiste à névoa
     mãos    crit: chance de crítico         block: Defender apara mais   haste: golpe extra
     pés     passo: passada larga mesmo com alguém à vista   stride: viajar não cansa
     amuleto um efeito único: vida, devolver dano (thorns) ou recuperar vida (regen) */
arm('capuz', 'Capuz de Mortalha', 'cabeca', 0, { def: 2 });
arm('elmo_ferro', 'Elmo de Ferro Frio', 'cabeca', 1, { def: 6 });
arm('elmo_runico', 'Máscara Selada', 'cabeca', 3, { def: 11, hp: 10, stun: 0.6 });
arm('chapeu_cacador', 'Chapéu do Caçador', 'cabeca', 2, { def: 4, vis: 1 });
arm('coroa_corvos', 'Coroa de Corvos', 'cabeca', 3, { def: 7, vis: 2, crit: 0.06 });

arm('gibao', 'Casaco de Viajante', 'corpo', 0, { def: 3, hp: 12 });
arm('cota_malha', 'Cota de Malha', 'corpo', 2, { def: 9, hp: 25 });
arm('couraca_escamas', 'Couraça de Escamas', 'corpo', 4, { def: 16, hp: 45, thorns: 0.15 });
arm('capa_crepusculo', 'Capa do Crepúsculo', 'corpo', 2, { def: 5, hp: 20, spd: 2 });
arm('manto_meia_noite', 'Manto da Meia-Noite', 'corpo', 3, { def: 8, hp: 32, spd: 3, mist: 0.6 });

arm('luvas', 'Luvas de Coveiro', 'maos', 0, { def: 1, crit: 0.03 });
arm('manoplas', 'Manoplas de Ferro Frio', 'maos', 1, { def: 4, crit: 0.04 });
arm('manoplas_prata', 'Manoplas do Guardião', 'maos', 3, { def: 7, crit: 0.06, block: 0.2 });
arm('luvas_duelista', 'Luvas de Duelista', 'maos', 2, { def: 2, crit: 0.12, haste: 0.08 });

arm('botas', 'Botas de Couro', 'pes', 0, { def: 2, spd: 1 });
arm('botas_andarilho', 'Botas do Andarilho Noturno', 'pes', 2, { def: 3, spd: 2, passo: true });
arm('botas_leguas', 'Botas de Sete Léguas', 'pes', 3, { def: 5, spd: 4, passo: true, stride: true });
arm('grevas', 'Grevas de Ferro Frio', 'pes', 1, { def: 6 });
arm('grevas_runicas', 'Grevas do Sentinela', 'pes', 3, { def: 11, hp: 15, stun: 0.3 });

arm('amuleto_osso', 'Amuleto de Osso', 'amuleto', 0, { hp: 15 });
arm('colar_alho', 'Colar de Alho', 'amuleto', 1, { hp: 15, thorns: 0.1 });
arm('espelho_bronze', 'Espelho de Prata', 'amuleto', 3, { hp: 25, thorns: 0.24 });
arm('amuleto_lunar', 'Medalhão Lunar', 'amuleto', 2, { hp: 20, regen: 2.5 });
arm('amuleto_chama', 'Relicário da Brasa Eterna', 'amuleto', 4, { hp: 50, def: 3, regen: 4.5, mist: 0.5 });

/* Consumíveis */
con('pao', 'Pão de Centeio', 0, 20, 0);
con('maca', 'Maçã do Pomar Morto', 0, 12, 5);
con('cantil', 'Cantil de Água Benta', 0, 0, 20);
con('carne_assada', 'Carne Assada', 0, 45, 5);
con('ensopado', 'Ensopado do Coveiro', 1, 75, 25);
con('cha_lunar', 'Chá de Acônito', 1, 10, 45);
con('pocao_cura', 'Tônico Vital', 2, 110, 0);
con('elixir', 'Elixir da Meia-Noite', 3, 160, 60);

/* Arremessos (só em combate; ignoram defesa) e armadilhas (armadas na região; ferem o próximo que passar) */
const thr = (id, n, r, dmg, stun = 0) => { ITEMS[id] = { id, n, t: 'arremesso', r, dmg, stun }; };
const trap = (id, n, r, dmg, bleed = 0) => { ITEMS[id] = { id, n, t: 'armadilha', r, dmg, bleed }; };
thr('frasco_benta', 'Frasco de Água Benta', 1, 30);
thr('bomba_brasa', 'Bomba de Brasa', 2, 50, 1.5);
trap('armadilha_ferro', 'Armadilha de Ferro', 1, 30);
trap('armadilha_prata', 'Armadilha de Prata', 2, 50, 3);

/* Receitas: sempre a soma de duas coisas, e o material diz o que vai sair.
     arma + lasca de lápide        afia a arma comum
     arma + ferro, depois prata    rota do dano
     arma + osso, depois ônix      rota do sangramento (maça, besta, lança)
     arma + cristal, depois ectoplasma   rota que rouba vida (lâmina, foice, punhal, cetro)
     arma épica + centelha ou escama     lendária, pelas duas rotas */
export const TIPOS = { // comum, incomum, [dano: rara, épica], [efeito: rara, épica], lendária, o que ela pede, família do efeito
  espada: ['espada_curta', 'espada_longa', ['lamina_prata', 'lamina_runica'], ['lamina_sangue', 'lamina_voivoda'], 'alvorada', 'estelar', 'essencia'],
  machado: ['machadinha', 'machado_guerra', ['machado_ossos', 'machado_runico'], ['foice_sombria', 'gadanha_espectral'], 'ruina_wyrm', 'escama', 'essencia'],
  martelo: ['martelo_ferreiro', 'malho_pedra', ['martelo_guerra', 'martelo_trovao'], ['maca_espinhos', 'estrela_manha'], 'bigorna_ceu', 'estelar', 'osso'],
  adaga: ['faca', 'adaga_afiada', ['estilete_prata', 'punhal_sagrado'], ['punhal_veneno', 'adaga_sombria'], 'presa_noite', 'escama', 'essencia'],
  arco: ['arco_curto', 'arco_longo', ['arco_composto', 'arco_arcano'], ['besta_cacador', 'besta_lunar'], 'cantor_vento', 'estelar', 'osso'],
  cajado: ['cajado_aprendiz', 'cajado_cristal', ['cajado_sabio', 'cajado_runico'], ['cetro_profano', 'cetro_almas'], 'cetro_eclipse', 'estelar', 'essencia'],
  lanca: ['lanca_caca', 'pique', ['alabarda', 'lanca_radiante'], ['lanca_ossea', 'arpao_farpado'], 'ferrao_wyrm', 'escama', 'osso'],
};
const FAMILIA = { metal: ['ferro', 'prata'], osso: ['osso', 'runa'], essencia: ['cristal', 'essencia'] };
export const RECIPES = [
  ...Object.values(TIPOS).flatMap(([c, i, dano, efeito, lenda, extra, fam]) => [[i, c, 'pedra'], ...[[dano, 'metal'], [efeito, fam]].flatMap(([[rara, epica], f]) => [[rara, c, FAMILIA[f][0]], [rara, i, FAMILIA[f][0]], [epica, rara, FAMILIA[f][1]], [lenda, epica, extra]])]),
  // proteções
  ['capuz', 'pano', 'corda'],
  ['elmo_ferro', 'capuz', 'ferro'],
  ['elmo_runico', 'elmo_ferro', 'runa'],
  ['chapeu_cacador', 'capuz', 'pena'],
  ['coroa_corvos', 'chapeu_cacador', 'essencia'],
  ['gibao', 'couro', 'pano'],
  ['cota_malha', 'gibao', 'ferro'],
  ['couraca_escamas', 'cota_malha', 'escama'],
  ['capa_crepusculo', 'gibao', 'pena'],
  ['manto_meia_noite', 'capa_crepusculo', 'essencia'],
  ['luvas', 'couro', 'corda'],
  ['manoplas', 'luvas', 'ferro'],
  ['manoplas_prata', 'manoplas', 'prata'],
  ['luvas_duelista', 'luvas', 'osso'],
  ['botas', 'couro', 'galho'],
  ['botas_andarilho', 'botas', 'pena'],
  ['botas_leguas', 'botas_andarilho', 'cristal'],
  ['grevas', 'botas', 'ferro'],
  ['grevas_runicas', 'grevas', 'runa'],
  ['amuleto_osso', 'osso', 'corda'],
  ['colar_alho', 'amuleto_osso', 'erva'],
  ['espelho_bronze', 'colar_alho', 'prata'],
  ['amuleto_lunar', 'amuleto_osso', 'cristal'],
  ['amuleto_chama', 'amuleto_lunar', 'estelar'],
  // sustento e utilidades
  ['carne_assada', 'carne', 'carvao'],
  ['ensopado', 'carne_assada', 'cogumelo'],
  ['cantil', 'agua', 'couro'],
  ['cha_lunar', 'erva', 'agua'],
  ['pocao_cura', 'cha_lunar', 'cogumelo'],
  ['elixir', 'pocao_cura', 'essencia'],
  ['frasco_benta', 'agua', 'prata'],
  ['bomba_brasa', 'carvao', 'corda'],
  ['armadilha_ferro', 'ferro', 'corda'],
  ['armadilha_prata', 'armadilha_ferro', 'prata'],
].map(([out, ...ins]) => ({ out, ins }));

/* Criaturas da noite. As fortes deixam sempre um material de arma épica (certo) e, às vezes, o da lendária (raro, chance);
   alfa soma ALFA à chance, e o alfa das pequenas também pode deixar um dos dois. A Serpe deixa os dois, garantidos. */
export const ALFA = 0.35;
export const MONS = {
  lobo: { n: 'Mastim Infernal', hp: 40, atk: 12, def: 1, spd: 6, xp: 22, drops: [['carne', 3], ['couro', 3]] },
  goblin: { n: 'Ladrão de Túmulos', hp: 36, atk: 11, def: 2, spd: 7, xp: 22, drops: [['pano', 3], ['corda', 3], ['faca', 1], ['pao', 2], ['luvas', 1], ['botas', 1]] },
  aranha: { n: 'Aranha de Cripta', hp: 46, atk: 13, def: 2, spd: 6, xp: 26, drops: [['corda', 4], ['cogumelo', 2], ['essencia', 1]] },
  esqueleto: { n: 'Esqueleto Inquieto', hp: 62, atk: 17, def: 5, spd: 4, xp: 42, drops: [['osso', 5], ['ferro', 2], ['espada_curta', 1], ['elmo_ferro', 1]] },
  ogro: { n: 'Gárgula de Pedra', hp: 115, atk: 23, def: 5, spd: 2, xp: 65, drops: [['carne', 3], ['couro', 3], ['pedra', 2], ['prata', 1]], certo: 'prata', raro: ['estelar', 0.15] },
  espectro: { n: 'Alma Penada', hp: 72, atk: 21, def: 3, spd: 7, xp: 62, drops: [['essencia', 4], ['pano', 2], ['cristal', 2]] },
  troll: { n: 'Abominação do Lodo', hp: 165, atk: 29, def: 8, spd: 3, xp: 105, drops: [['couro', 2], ['osso', 2], ['essencia', 3], ['runa', 1]], certo: 'essencia', raro: ['escama', 0.4] },
  golem: { n: 'Sentinela do Sarcófago', hp: 185, atk: 31, def: 14, spd: 2, xp: 125, drops: [['runa', 5], ['ferro', 3], ['cristal', 2]], certo: 'runa', raro: ['estelar', 0.4] },
  wyrm: { n: 'Serpe do Abismo', hp: 420, atk: 52, def: 16, spd: 5, xp: 300, drops: [['escama', 6], ['estelar', 2]] },
};

/* O campo de batalha: grade 4x4, vizinhas na horizontal e na vertical.
   `loot` é o estoque de cada item numa partida — quantidades reais, que não se repõem (cerca de 240 no mapa todo,
   para dez campeões). Regras da distribuição:
     - cada material existe em duas ou mais regiões, afastadas entre si;
     - cada tipo de arma comum aparece em duas ou mais regiões; a incomum, em uma ou duas;
     - os dois materiais de uma mesma rota ficam em regiões diferentes.
   Cada amaldiçoado reconhece na ilha um pedaço do lugar onde sua história deu errado. */
export const AREAS = [
  { n: 'Recife da Sereia', d: 'Navios partidos contra a rocha onde alguém cantava. O cordame ainda balança sem vento.',
    danger: 0.15, mons: ['goblin'], loot: [['corda', 4], ['agua', 3], ['erva', 2], ['osso', 3], ['lanca_caca', 3], ['pique', 1], ['cantil', 2], ['botas', 2], ['luvas', 1]] },
  { n: 'Vila dos Archotes', d: 'Os aldeões saíram com tochas atrás de um monstro e nunca voltaram para trancar as portas.',
    danger: 0.15, mons: ['goblin', 'lobo'], loot: [['pano', 5], ['carvao', 3], ['pao', 3], ['ferro', 3], ['machadinha', 3], ['faca', 2], ['adaga_afiada', 1], ['capuz', 2], ['gibao', 1]] },
  { n: 'Charneca do Uivo', d: 'Capim alto e névoa baixa. Quem atravessa à noite jura ouvir alguém pedindo perdão.',
    danger: 0.15, mons: ['lobo'], loot: [['couro', 5], ['carne', 3], ['osso', 3], ['pao', 2], ['maca', 2], ['arco_curto', 3], ['machado_guerra', 1], ['botas', 2], ['capuz', 1]] },
  { n: 'Castelo do Conde', d: 'Salões gelados, um único lugar posto à mesa e corvos em cada ameia.',
    danger: 0.3, mons: ['ogro', 'lobo'], loot: [['pedra', 4], ['pena', 4], ['prata', 3], ['espada_curta', 3], ['espada_longa', 1], ['cantil', 2], ['gibao', 2], ['amuleto_osso', 1]] },
  { n: 'Feira dos Horrores', d: 'Tendas rasgadas e jaulas abertas. O cartaz ainda anuncia "os monstros mais terríveis do mundo".',
    danger: 0.2, mons: ['goblin', 'esqueleto'], loot: [['couro', 4], ['prata', 3], ['pao', 2], ['maca', 2], ['espada_curta', 2], ['faca', 2], ['arco_longo', 1], ['luvas', 2], ['gibao', 2]] },
  { n: 'Bosque da Lua Cheia', d: 'Troncos marcados por garras, da altura de um homem. A lua aqui nunca míngua.',
    danger: 0.25, mons: ['lobo', 'aranha'], loot: [['galho', 4], ['cogumelo', 3], ['pena', 4], ['osso', 2], ['carne', 3], ['maca', 2], ['arco_curto', 3], ['lanca_caca', 2], ['botas', 1]] },
  { n: 'Lago de Avalon', d: 'Águas imóveis onde uma feiticeira aprendeu tudo — menos a se contentar.',
    danger: 0.2, mons: ['aranha', 'espectro'], loot: [['cristal', 5], ['agua', 3], ['prata', 3], ['erva', 2], ['cajado_aprendiz', 3], ['cajado_cristal', 1], ['capuz', 2]] },
  { n: 'Pedreira dos Condenados', d: 'Correntes presas à rocha e ferramentas largadas no meio do golpe.',
    danger: 0.3, mons: ['goblin', 'esqueleto', 'golem'], loot: [['ferro', 9], ['pedra', 3], ['corda', 2], ['martelo_ferreiro', 3], ['malho_pedra', 1], ['pao', 1], ['luvas', 2], ['gibao', 1]] },
  { n: 'Pântano das Almas', d: 'Luzes pálidas dançam sobre o lodo. São bonitas até a gente entender o que são.',
    danger: 0.35, mons: ['aranha', 'troll'], loot: [['essencia', 5], ['cogumelo', 3], ['osso', 3], ['pena', 3], ['lanca_caca', 2], ['cajado_aprendiz', 2], ['pique', 1], ['botas', 1]] },
  { n: 'Templo de Atena', d: 'Colunas partidas e um jardim de estátuas com expressão de espanto.',
    danger: 0.3, mons: ['esqueleto', 'espectro', 'golem'], loot: [['runa', 5], ['cristal', 4], ['pedra', 2], ['lanca_caca', 2], ['espada_curta', 2], ['amuleto_osso', 3], ['cantil', 1]] },
  { n: 'Laboratório do Criador', d: 'Bobinas, fornalhas e uma mesa com correias. Aqui se forja mais rápido — tudo já foi feito às pressas.',
    danger: 0.25, mons: ['esqueleto', 'ogro'], forge: true, loot: [['carvao', 4], ['ferro', 6], ['couro', 3], ['cantil', 2], ['martelo_ferreiro', 3], ['malho_pedra', 1], ['luvas', 2]] },
  { n: 'Capela do Altar Vazio', d: 'Flores secas, bancos enfeitados e ninguém à espera. Descansar aqui restaura mais.',
    danger: 0.1, mons: ['lobo'], sanctuary: true, loot: [['cristal', 4], ['galho', 3], ['agua', 3], ['pano', 3], ['erva', 2], ['maca', 2], ['machadinha', 2], ['cajado_aprendiz', 2], ['amuleto_osso', 2]] },
  { n: 'Cemitério da Vigília', d: 'Lápides tortas, covas abertas por dentro. Os mortos daqui dormem mal.',
    danger: 0.35, mons: ['esqueleto', 'espectro'], loot: [['osso', 6], ['pedra', 3], ['runa', 2], ['machadinha', 3], ['machado_guerra', 1], ['amuleto_osso', 1], ['elmo_ferro', 1], ['capuz', 1]] },
  { n: 'Ópera Assombrada', d: 'O lustre caído no meio da plateia, cortinas em farrapos e um órgão que toca sozinho.',
    danger: 0.3, mons: ['espectro', 'golem'], loot: [['essencia', 4], ['pano', 4], ['carvao', 2], ['faca', 3], ['adaga_afiada', 1], ['espada_curta', 1], ['capuz', 2], ['gibao', 1]] },
  { n: 'Tumba do Faraó', d: 'Corredores de areia e ouro, armas de um exército enterrado junto com o rei.',
    danger: 0.3, mons: ['esqueleto', 'ogro', 'troll'], loot: [['ferro', 6], ['runa', 4], ['corda', 2], ['cajado_aprendiz', 1], ['cajado_cristal', 1], ['martelo_ferreiro', 2], ['amuleto_osso', 1], ['grevas', 1]] },
  { n: 'Abismo da Serpe', d: 'Ossos calcinados cobrem o chão. A Serpe que mora aqui é única — e guarda os materiais das armas lendárias.',
    danger: 0.45, mons: ['troll', 'wyrm'], loot: [['osso', 3], ['essencia', 2], ['runa', 2], ['carne', 3], ['cogumelo', 2]] },
];

