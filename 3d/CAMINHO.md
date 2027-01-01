# Caminho visual: beleza, gesto e matéria
Receitas testadas na Última Chama (three.js, realista, celular). Nomes de arquivo são desse projeto; os números servem de ponto de partida em outros.
Só o que é deste jogo e não está em `oficina-de-jogos/references/`. Código em 3d/.
"Foto" = a conferência mais barata de cada tema.

## Posturas e gestos (js/render/gestos.js, anim.js, menuFrame em view.js)
Receita:
1. Escrever o lugar da palma em metros por referencial (r pés, h quadril, p tronco, c cabeça) e para onde vai o cotovelo; a solução de dois ossos acha os ângulos. `cl` [0.7,-0.6,-0.5] = cotovelo solto; [1,0,-0.3] = mão na cintura.
2. Diferença de ângulos sempre por W3(d,0).
3. Haste: cabo(id,true), pega a 0,96 (lança, cajado) e 0,84 (machado); punho até 1,5 rad (1,25 no resto); mão a até 0,42 m do eixo e 0,3 à frente.
4. Peso no pé: deslocar o corpo pelo pé de apoio, peso exp(-altura/0,012); mexer só em `s`; joelho livre até 0,25.
5. Gesto: tangente monótona, arco na mão, atrasos quadril 0, tronco 0,05, cabeça 0,07, braço 0,1, punho 0,16; quadril toma 22 a 40% do giro do tronco, 0,07 s antes. Ritmo por instantes desiguais; chave repetida = pausa.
6. Vida: pousa() e folego() (34% puxa, 50% solta, 16% espera); mortos com ar de 0 a 0,004. Sacudida rápida: mola k=34 (15 amortece metade); giro de vampiro k=20.
7. Trocar de campeão: st.corta no primeiro quadro, sempre para quem estava escondido.
Não funciona: braço esticado até o chão (punho não vira 90°); cotovelo por atan2 sem normalizar; reduzir passo para salvar saia (pé escorrega). Saia: tabela SAIA em anim.js (0,42 a 0,6); corrida só se resolve com osso ou peso de pele no modelo.
Foto: tests/movimento.html?q=media&k=id,id&seq=postura&al=1 (guarda) · seq=parado&g=0..2&n=10 · seq=entra&n=12 · k=id&seq=golpe&n=6. `&mede` imprime a palma; `&sil=1` julga a silhueta.
Custo: 27 µs por personagem parado; escolha +1,6% (ruído).

## Pele (js/real/carne.js, campeoes.js PELE)
1. Difusa por canal max(0,(nl+w)/(1+w)^2), w = cor de espalhamento × 0,85 (tabela ESP). Vivo (0.62,0.19,0.10); amarelado (0.34,0.29,0.13); verde (0.27,0.34,0.07); afogada (0.23,0.20,0.30); sereia (0.09,0.40,0.33).
2. Sombra da tocha separada (gSo) no lights_fragment_begin, misturada com 1 em 55% de nl 0,12 a -0,2; penumbra mix(s,sqrt(s),cor).
3. Aspereza clamp(0.36+r*0.38+(0.62-poro)*0.22+mancha*0.22,0.3,0.95); F0 0.030*(0.35+0.95*poro). Isto sozinho tira o plástico.
4. Poro: camada 0 do det a 44/m, força 0,6 (26/m parece couro). De rosto inteiro só aparece a mancha (26 e 85/m, cor ±12%).
5. Orelha e nariz: finura() por vértice na carga (grade 1,8 cm, fatias de 8 ms); brilho finura*(k^3+0.05)*2.2. Também no laço das velas.
Não funciona: brilho +0,12 com tinta 0,55 (pálpebra neon).
Custo: finura 40 a 160 ms no PC, 4 a 20 ms no modelo do celular.

## Olho (carne.js, campeoes.js OLHO)
1. Centro e raio: esfera por mínimos quadrados, refeita só com a metade de trás; frente = vértices acima de 1,012 R.
2. Par certo: o simétrico com mais vértices e dir.z > 0,5; acima de 0,85 fixar (0,0.02,1).
3. Córnea: aspereza 0,13, F0 0,045. Íris = ângulo/0,42 rad, borda mix(1,0.16) entre 0,74 e 1,0, luz oposta +0,38. Paralaxe de 3,4 mm só no PC.
Não funciona: centro pela caixa (córnea inverte a direção sem avisar); "o par mais alto" (pega pérola e boca, mesma matéria 10); F0 0,10 (desbota íris vermelha); luz oposta 0,9 (farol).
Foto: movimento.html?k=id&seq=postura&perto=1.

## Cabelo e pelo no sombreador (campeoes.js FIO)
1. Dois lobos (1-dot(T,H)^2)^e: branco 0.060, e=90, desvio +0.10; cor do fio × 0.22, e=16, desvio -0.16. T = 2ª coluna de tf(vDet) + 0,5 × relevo lateral.
2. Raiz mix(0.34,1,smoothstep(0,0.45,v)); mecha 0.55+0.8*ruído(46,9,46).
3. Luz do ambiente do fio pela difusa × 0,35, sem a foto do lugar (mais barato e sem reflexo azul).
4. PC: alphaToCoverage (4 amostras), descarte abaixo de 0,25. Celular: corte seco, a borda se resolve na folha de fios (ver Escultura).
Não funciona: cor × 0,85 com e=9 (grisalho e lavado); descarte 0,02 (pontinhos).

## Reflexo, poça, água (mat.js `molha`, mundo.js, themes.js)
1. Piso: Fresnel no laço das velas 1+24*(1-lh)^5 só onde molha:1.
2. Poça: altura do chão + dois ruídos, limiar 0,46 a 0,51, aspereza 0,06, normal reta com ondinha. `molha` por região: Pântano 1, Recife 0,75, Cemitério 0,65, Avalon 0,6, secos 0.
3. O teto usa o mesmo material: manter step(1.0,vWp.y).
4. Água com as 5 luzes: pow(R·L,70). Melhor ganho visual e item mais caro (+4,6% no Pântano).
5. Pagar o custo: aspereza > 0,74 lê difusa(R)/π no lugar de textureCubeUV (devolve 1 a 6%).
Não tentado: reflexo por caixa (a foto é de um ponto, labirinto de 4 m).
Conferido: Pântano, Recife e Cemitério em q=media sem poça fora do chão. Tapete e escada ficam nas regiões com molha 0.

## Cristal e gema (gema() em carne.js, vivos.js ids 8 e 9)
Duas névoas e uma fratura no raio refratado, sem textura. Escala 2,6/m no cenário, 34 em gema de item, 16 em vidro. Não funciona: 5/m no cenário (chiado).

## Superfície de item e cabo (vivos.js: METAL, MADEIRA, RELEVO)
1. ANTES de mexer em textura, conferir o metalness: armaMat nasce com 1. Só aço, ferro e ferrugem ficam metal.
2. Quem deixa de ser metal passa a acender pela difusa e estoura a um palmo da tocha: couro (4), osso (6) e comida (10) × 0,3 no SRF. Ao trocar metalness, fotografar item voando ao lado da foto antiga.
3. Veio: n3 em (230,230,7) + (620,620,26)/m, nó por trecho de 29 cm, rachadura, lustro na pega. Relevo atenuado por clamp(n·v*1.7-0.35).
Não funciona: veio (95,95,4.5) (3 faixas no cabo); × 0,55 no osso (a diferença mal se vê, o mapeamento de tom achata o alto).
Foto: v.loot.show(id, ponto, {para:3}) para os três, em par com a versão anterior. Depurar qual id pinta o quê: totalEmissiveRadiance = vec3(0,0,id/12.).

## Estátua de coleção: o acabamento que vale para todos (30/12, fontes3d/gente/esculpe.py)
Referência: figura de vampiro do Tripo. O que faz ler como produto: massa sólida, plano com quina, dobra grande, três valores e um acento de cor. Esta seção substitui o cabelo em tiras.
Receita (`from esculpe import *` no lugar de roupas/pelos, e `luz(1.)`):
1. Cabelo, barba e pelo: `Massa()` + `talhado(M, função_antiga, ...)` troca cada tira por mecha com dorso arredondado e 4 a 7 sulcos. `M.fecha(nome, voxel)` devolve alto e casca única; `parte(alto,...,baixo=casca)`. Raio (.006,.013). fat 1.8 a 2.2, alt .42, voxel .0021 (barba) a .0046 (pelo do corpo), 5 a 9 mil triângulos.
2. Penteado próprio: `penteado` com campo por região; recua=.020 tapa a falha na linha da testa. Barba: `barba_talhada` + 13 mechas de queixo, senão abre um buraco em volta da boca.
3. Rosto: `espatula(c,r,.45)` logo depois de rosto(): afia a 13 mm e corta em planos, poupando pálpebra, boca e narina. Baixar `idade` pela metade, porque ela realça a ruga. Zera no pescoço, senão a emenda com o corpo serrilha.
4. Pano: `pano` já afia (.55). `afiar=0` na peça que tem outra por cima; afiar depois só a manga.
5. Luz pintada: atributo 'forma' (4 e 22 mm) clareia a quina e escurece o vão; mais luz do alto e pés mais escuros.
6. Preto continua preto: no jogo, o brilho de não metal cai com a cor (campeoes.js, specularColor). Pele 15% mais escura que a real, senão a tocha apaga a pintura.
7. Capa: forro a 10 mm, raio (.006,.0085). Menos que isso o forro vaza em riscos.
8. Tela de escolha: luz do retrato quase branca (VC 8,0 6,7 5,6), fogo só no fundo. Foi o que mais mudou a leitura por linha de código.
9. Criaturas: `esculpe.CORTE[0]=.6` afia e corta toda peça grande.
Não funciona: mecha estreita e alta (lombriga); mecha rasa sobreposta (vira tinta lisa); cor sorteada por mecha no pelo (escama de peixe: usar `cor=` por região); tufo no focinho; afiar e cortar malha pouco densa (capinha virou papel amassado).
Conferir em par com os outros: Drácula com forro vermelho ficou igual ao Fantasma; passou a cinza.
Tempo: 1 a 5 min por personagem, sem agentes. Foto: campeao.html?v=3bC&nua&q=alta&e=0.8.
Resultado: Lobisomem encostado -22,6% no tempo do quadro; celular 38,4 MB no total.

## Bonecos de stop-motion: os dez campeões (31/12, fontes3d/bonecos, js/real/bonecos.js)
Refazer: `cd fontes3d/bonecos && python3 quem.py [ids]` (5 s por boneco), depois `node fontes3d/assar/assar.mjs caras,vultos` e `node tests/maos.mjs`.
1. Esqueleto intocado, só a forma muda: gestos, golpes e entradas seguem valendo. Cabeça de .44 a .50 m sobre a junta antiga, mão de 1,2 a 1,6 vez, `escala` de .87 a .90 devolve a altura. Alvo de mão na cabeça se afasta 1,5 vez (gestos.js, `ch.boneco`).
2. MÃO: três eixos, D dedos, P palma, T polegar. Direita: T = D x P; esquerda: T = P x D. A mão é montada só por eles, então não existe mão trocada. O teste confere na malha já posada: lado do polegar, indicador vizinho dele, palma no peito com polegar em cima.
3. A mesma mão fechada do boneco serve à primeira pessoa (`maoR`, `maoL` no arquivo, com manga e adereço). Pega: dedos em arco de -30 a 157 graus em volta do cabo, polegar cruzando o indicador.
4. Uma matéria manda em cada um: criatura pano remendado, múmia gaze, Drácula veludo, lobo feltro, sereia cera e alga, Van Helsing couro, Fantasma porcelana, Medusa cobras de massa, Morgana galhada e penas, Noiva papel e véu.
5. Material sem textura: cor por vértice + número (0 a 14) + ruído. Download dos dez no celular: 9,5 MB, com as mãos.
6. Simplificar pela metade só funciona copiando normal, cor e oclusão da malha fina (vizinho mais próximo com normal parecida). Olho, listra e atadura não se simplificam (`fixo=2`).
Defeitos que voltam: pontos brancos na tela = normal zero em vértice sem face boa; pontos pretos no contorno = relevo maior que a face (limitar a 0,8 de `de`); emenda na frente do pescoço = fechar a casca em anel e subir até a cabeça; perna solta do tronco = `quadril()`; cabelo de trás furando o véu = encurtar ou afastar o véu.
Movimento quadro a quadro (12 poses por segundo): opção em Ajustes, desligada, porque o pedido anterior foi movimento fluido.

## Fantasma refeito no Blender (teste, 31/12, fontes3d/bonecos/blender)
`exporta.py jogo` separa as peças, `refino_personagem.py` refina (fusão por voxel, materiais, pano), `assa_jogo.py` reduz a malha, grava cor e relevo em textura e religa os ossos. Entra por Ajustes ou `?refino`.
1. O maior ganho é no celular: a máscara com relevo gravado não entorta, que era o defeito da malha simplificada. No corpo o ganho são ombro contínuo e dobras de pano.
2. Assar peça por peça. Distância de raio curta (1,2 mm e 3,5 mm) em pano fino e franzido; com a distância comum saem riscos escuros.
3. Capa sobre casaca: duas folhas abertas se prendem. Usar manequim fechado e invisível, que só a de fora enxerga.
4. Custo, com ele encostado no jogador, por software: 8 a 14% no tempo do quadro; 1,5 MB no celular contra 0,7 MB.
Decidir por um dos dois e apagar o outro.

## Escultura de rosto (fontes3d/gente/rostos.py)
1. Ver em barro antes de assar (1 min). Alvos do MakeHuman entre 0,2 e 0,5 em mandíbula, nariz e cabeça; só o olho aguenta mais (Sereia 2,1; Noiva 1,4). `chin-width`, `head-square` e `nose-depth` masculinizam: até 0,2. Assimetria `asym/*` 0,25 a 0,45.
2. Olho maior: `olhos(raio=)` (.0149 Sereia, .0142 Noiva, .0137 Medusa, .0136 Morgana), centro no lugar, senão o sombreador não acha o par.
3. Sobrancelha: sombra pintada + 120 a 150 fios de 0,7 a 1 mm por lado.
4. Boca por dentro: raio para a frente, se bate no próprio rosto pinta de escuro.
5. Fera que ameaça: boca fechada com canino, arcada 12 mm à frente do olho, pálpebra cobrindo um terço da íris, canto de fora 0,20 rad mais alto.
Não funciona: pesos 0,5 a 1,3 (caricatura); língua fora com olho redondo (cachorro simpático); pálpebra em tubo com branco do olho claro (desenho animado).
Foto: campeao.html?k=...&v=c&nua&q=media, com todos lado a lado. Julgar de frente e no celular.

## Pelo e cabelo na malha (pelos.py, camadas.py)
1. Refazer a FOLHA de fios primeiro: mechas que fecham em 5 a 6 pontas desiguais, raiz escalonada (0,10 cabelo; 0,34 pelo). Melhora todos sem refazer modelo.
2. Cartão usa um terço da folha, 4 a 11 mm de largura: leitura 3 vezes mais fina pelo mesmo custo.
3. Subpelo de 26 mil fios assado só na textura (raio 0,82 mm na cabeça, 1,4 mm no corpo).
4. Cabelo: 170 guias x 4 cartões de 16 mm, onda (.021,.21) com 14 trechos, colado ao corpo só acima dos olhos; couro pintado a 99% com 0,2 x a cor do fio.
5. Clarear a raiz: textura, oclusão e sombreador escurecem três vezes.
Cor de lobo: dorso (.030,.0275,.0265), flanco (.078,.067,.057), ventre (.225,.200,.168). Pardo vira hiena sob a tocha.
Não funciona: cola constante no corpo (quebra no pescoço); capa clara no couro (careca).

## Malha do celular
O rosto entorta porque a simplificação cobra igual do olho e da saia. `parte(r,...,leve=.72)` no rosto, .7 a .8 no olho, .5 em enfeite; pano e costas pagam. Sem reassar: `compacta.mjs` separa o rosto por material e osso em 5 s. Peça de centenas de tubinhos não simplifica: cortar antes.
Conferir sempre em q=media ANTES de aprovar.

## Medição
- Quadro: duas páginas abertas juntas, blocos alternados (`scripts/par.mjs` da skill oficina-de-jogos). Três páginas estouram a memória; a mesma versão contra si dá até 2,4%.
- Antes de medir: esperar window.prontos, 25 quadros, trocar v.prepare por vazio. Tela de escolha: G.go('select').
- Canvas do jogo: document.getElementById('gl'). Pedir webgl2 a todo canvas da página quebra os ícones 2d.
- Troca de região: mudar u.reg, u.x, u.y e cronometrar 24 quadros; excesso = pior menos estável. Duas rodadas: entre elas o mesmo ponto varia 100 ms no desenho por programa.
- Resultado da rodada (q=media, contra aad7a3f): perto -5,0%, escolha -5,2%; primeira troca de região 1216→1319 e 1034→1217 ms (material novo compilando, a confirmar no aparelho), demais somadas +0 a +6%.
- Com a escultura: celular 38,1 MB no total e 13,2 MB até o menu (10,7 s no 4G simulado). Lobisomem encostado, em par: -9,5% contra aad7a3f.

## Processo e fotos que enganam
- `${...}` dentro de aspas simples num trecho de sombreador não é trocado: tela preta, e node --check não acusa. Olhar pageerror.
- Foto da escolha em 390x844 por page.screenshot mostra faixa preta que não existe: copiar o canvas com drawImage logo após advance().
- Item do chão para foto: v.loot.g.add(v.loot.pile(ids,x,z)); pile() sozinho não entra na cena. Fica a 2,6 m à frente para aparecer acima das mãos.
- Levar js/real de um ramo para a vitrine do outro exige levar js/render junto (gestos.js).
- Integração: `jogo` por avanço direto e c965d28 por cherry-pick entraram sem conflito (os donos por arquivo funcionaram).
- Limite de uso: só a última etapa da escultura gastou 460 mil tokens, e a rodada parou no limite semanal. Da próxima vez: um personagem por agente curto, com esta página no pedido, commit a cada personagem e no máximo 2 rodadas de olhar.
- Receita da rodada: folha de fotos antes, lista de defeitos numerada, dono por arquivo, teto medido, reprovação com causa e conserto. O rosto do Lobisomem voltou uma vez e saiu certo.

## Guia de estilo e criaturas em boneco (31/12)
O que o guia pede e onde fica: ESTILO.md. Aprendido no caminho:
- Cabeça maior sem mudar a altura: cresce a cabeça e encolhe a escala do boneco inteiro. As animações são giros de junta, então nada quebra; só a etiqueta de altura no jogo precisou de valor fixo.
- Rosto gravado sem Blender: a própria fórmula da forma dá cor, vão e normal de cada ponto da textura. Custa 10 a 30 kB por rosto no celular. Projeção em volta do crânio dobra no nariz: triângulo virado ou escondido sai da textura e volta a cor por vértice, senão vira estilhaço claro.
- Mais triângulo no rosto rouba do cabelo: a conta de simplificação tem de descontar a malha fina do rosto.
- Queixo comprido e arredondado lê mal; `gume` afina a mandíbula até a ponta e dá o triângulo.
- Paleta fria aplicada igual em todos apaga a identidade (quatro ficaram no mesmo cinza). Cada um escorre para o seu tom.
- Julgar cor com lâmpada quente engana: vitrine com luz fria lateral e depois conferir no corredor com tocha.
- Cor emissiva clara estoura em branco; brasa pede laranja escuro no gerador.
- Criatura nova: esqueleto antigo + `elo()` (peso ao longo de uma corrente) para rabo, pescoço, pata e asa.
- Contas: arquivos do celular 22,7 para 18,1 MB, do computador 56,0 para 45,4 MB. Quadro por programa, um inimigo encostado: criaturas 3 a 13% mais rápidas, campeão igual.

## Refinamento de malha (31/12, noite)
- Borda arredondada multiplica triângulo de tira: faixa `fixo=2` nunca simplifica, e a Múmia foi a 65 mil no celular. Meia-cana de 3 linhas, menos trechos e `tfix=1` trouxeram para 35 mil.
- Escama real em malha: serra na altura (cada fileira cobre a de baixo), 17 x 21 escamas, grade 68 x 170. Mais fina que isso some na simplificação.
- Jarrete em Z sem osso novo: o caminho da canela dobra para trás e volta, com peso todo na canela.
- Juba: telhas curtas em cinco fileiras. Mecha longa demais vira caracol e solta fio no ar.
- Cabelo atrás de véu: o véu cresce na mesma altura em que o cabelo abre.
- Contas: celular 18,1 para 19,5 MB; computador 45,4 para 50,7 MB; quadro 0 a 4% mais lento.

## Juntas que descolavam (31/12)

- **Sintoma**: ao olhar para o lado ou levar golpe, a base do pescoço da Criatura varria o peito; na lança, o punho direito abria uns 12 cm.
- **Causa**: o pescoço estava 100% preso à cabeça e girava pelo queixo; o punho recebia 130 graus de dobra; anéis e punhos de roupa ficavam presos a um osso só, em cima de pele que dobra.
- **O que ficou**: osso `nk` (pescoço) que leva quase metade do giro; `pescoco()` passa peito, pescoço e cabeça e solta o ombro; `une()` faz a peça rígida copiar o peso da pele do próprio membro (nunca de outro: a saia do Goblin grudou na mão); punho até 54 graus, e o resto do ângulo sai do cabo na palma; ombro de bola, que gira inteiro.
- **Como medir**: `tests/juntas.html` compara, em 22 animações, pontos de peças diferentes que se tocam em repouso. Braço que se afasta das costelas também aparece ali: é esperado. `tests/poses.html` mostra as poses extremas.
- **De perfil** apareceu o que de frente não se vê: narizes de Drácula, Morgana e Goblin soltos do rosto e a costura da Noiva flutuando. Conferir modelo sempre também de lado.

## Vozes (31/12)

- Feitas no PC do Felipe com Chatterbox em português (`BlenderMCP/vozes`), voz sintética, sem gravação de ninguém. Fala em `voz/<campeão>_<fala>.mp3`, lista em `VOZES` de `js/audio.js`.
- Deformar a voz de referência com vocoder de fase faz o modelo engolir palavras; o "Change gender" do Praat preserva.
- Emoção: intensidade entre 0,8 e 1,4, 16 tomadas por fala, transcritor descarta as erradas e fica a de maior variação de tom.
- **Virada**: o Felipe achou a voz sintética robótica. A do Drácula passou a ser a dele, gravada e modulada (`lote.py` corta a gravação corrida, `modula.py` baixa tom e formante, soma drive e sala). Grito sobe o tom da voz: baixar mais nesses, senão parece outro homem. Sussurro pede drive leve. Conferir cada fala com transcritor depois do efeito.
