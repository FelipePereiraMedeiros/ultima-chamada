# Última Chama — Ilha de Vharun

Masmorra em primeira pessoa com battle royale por turnos, em 3D, no navegador. Dez amaldiçoados, 16 regiões, cada uma um labirinto próprio.
Página estática, sem etapa de build: sirva a pasta por HTTP e abra `index.html`.
A versão anterior (tempo real, câmera de cima) está no histórico deste ramo, no commit `81ed78c`.

## Regras, e o que veio do Black Survival

- O mundo só avança quando o jogador age. Cada ação tem custo em turnos; todos pagam o mesmo.
- Vigor: vasculhar 3, mudar de região 5; sem vigor, a diferença sai da vida, em dobro.
- Vasculhar o chão passa por etapas: armadilha, alguém escondido, item, experiência. Recipientes têm item garantido.
- Posturas (atento, ofensivo, furtivo), ferimentos em quatro partes do corpo, maestria de arma.
- A cada sino, regiões condenadas somem na névoa e as próximas são anunciadas, até restar uma.
- Diferente do original: aqui se anda casa a casa dentro da região, com giros de 90°, e o alcance das armas conta em casas.

Os números ficam em `R_` (js/core/turn.js), `TW`, `W`, `H` e `TM` (js/core/moves.js).

## Estrutura

```
js/core/      regras, sem tela nem som (roda no Node)
  data.js       itens, receitas, regiões e criaturas (do protótipo)
  heroes.js     os dez amaldiçoados e seus desejos; kits.js, nomes e efeitos das habilidades
  moves.js      armas, habilidades e golpes por turno, descritos como dados
  maps.js       os 16 labirintos, passagem entre regiões, caminho e linha de visão
  turn.js       a partida: ações, combate, busca, forja, névoa; estado em JSON puro
  foes.js       adversários e criaturas; planner.js, o que falta para forjar cada peça
js/render/    desenho (three.js); só lê o estado
  hall.js       monta a região atual e só desenha o que se vê da casa; themes.js, paredes, chão e luz de cada uma
  view.js       câmera, mãos, personagens e a encenação dos turnos
  kit.js, props.js, materials.js, fx.js, items3d.js   modelagem, objetos, materiais comuns, efeitos e itens por código
  anim.js       animação de campeões e criaturas
js/real/      materiais, luz, modelos prontos e a ordem em que eles chegam
real3d/       modelos e imagens; m/ é o jogo de arquivos do celular
js/ui/ js/input.js js/audio.js js/main.js
```

O céu escurece com os sinos (`hall.night`), as regiões vizinhas e as criaturas são montadas nos momentos parados (`view.prepare`), e cada região tem som próprio (`AMB`, `ONE` e `FLOOR` em audio.js).

Até o primeiro sino, a Sentinela do Sarcófago e a Abominação do Lodo dormem (`SLEEP` e `nook` em turn.js): só acordam com um golpe e nunca ficam onde fechariam uma passagem. Tocar na cena não as acorda, só o botão.

Itens: `weapons3d.js` tem as 49 armas e `goods3d.js` os outros 65, uma função por item, montados com `itemkit.js`. Cada vértice guarda o tipo de superfície (metal, madeira, couro, vidro...) e `armaMat` (vivos.js) desenha o reflexo de cada uma. `loot3d.js` mostra no mundo o que já está à vista: baú aberto, saque, relíquia e as suas armadilhas.

## Estilo realista

- `assets.js` é o acervo: busca os pacotes de `real3d/` (base, opera) e as superfícies do mundo; `mat.js` é o material de todos: relevo, aspereza, velas e luz ambiente em nove cores; `luz.js` fotografa cada região ao entrar e tira dali reflexo e luz.
- `salao.js` monta a Ópera com peças modeladas; `mundo.js` veste as outras 15 regiões (doze superfícies em camadas, folhagem, céu, água).
- `bonecos.js`: os dez campeões e o material deles; `vivos.js`: material das armas; `maos.js`: as mãos do boneco escolhido, tocha e arma; `pos.js`: brilho, exposição e bordas.
- A sombra da tocha é refeita a cada 2 quadros em movimento e a cada 8 parado, só com as paredes próximas.

## O que chega quando

Nada é baixado sem ser desenhado, e nenhum modelo provisório aparece.

- Antes do menu (`View.base`): mãos, superfícies, folhas de imagem e os campeões da frente da chama.
- Depois, um modelo por vez (`quer`, `anda`, `busca` em view.js): o campeão escolhido, os outros, as criaturas, a Ópera. Ao entrar numa região, quem vive nela e nas vizinhas passa na frente (`adianta`).
- Quem ainda não chegou é um vulto (`vulto.js`). Na passagem para uma região, a tela escura espera quem falta: a Ópera sempre, pessoas e bichos por até 12 s.
- No celular a Ópera tem arquivos próprios em `real3d/m`: `opera.bin` comprimido em gzip (aberto por `solta` em assets.js) e doze texturas em 512.
- Celular (qualidades média e baixa) usa `real3d/m/`: só os vértices da malha leve e texturas na metade do tamanho. `fontes3d/assar/pacotes.py origem destino` recorta os dois jogos de arquivos a partir dos modelos cheios que o Blender grava; os atuais estão no commit `f3c832a` (`git show f3c832a:3d/real3d/...`).
- Ícones, retratos e vultos são imagens prontas: `node fontes3d/assar/assar.mjs` as refaz. Rodar sempre que mudar um item ou personagem.

## Campeões

Neste ramo os dez campeões são bonecos de stop-motion: `fontes3d/bonecos/quem.py` (um bloco por personagem) e `oficina.py` (formas, pesos, mão). Refazer: `cd fontes3d/bonecos && python3 quem.py dracula`, depois `node fontes3d/assar/assar.mjs caras,vultos` e `node tests/maos.mjs`. O que segue descreve os campeões realistas do ramo `versao-realista` e as criaturas, que continuam como estavam.

Nove campeões vêm de `fontes3d/gente/` (Blender sem tela, corpo base MakeHuman CC0); o Fantasma tem gerador próprio, e o cabelo dele sai de `cabelo_fantasma.py`. Cada um é uma malha com um material: `real3d/c/<id>.bin` (malha cheia, leve e de sombra, com pesos), `<id>_c.webp` (cor) e `<id>_n.webp` (relevo, aspereza e metal). O relevo miúdo de lã, couro, escama e pena é comum a todos (`det.webp`).

- `gente.py`: corpo, rosto, tintas, pano simulado, fios, pesos dos ossos e gravação. `roupas.py` e `camadas.py`: peças e relevos.
- `faz.sh dracula` refaz um campeão; `fila.sh a b c` refaz vários em sequência (2 a 7 minutos cada, não rodar junto com o navegador).
- `pelos.py`: pelo, subpelo assado na textura, cabelo em mechas, sobrancelha e cílio fio a fio. `rostos.py`: ossos do rosto das quatro mulheres; `python3 rostos.py saida.png` mostra em barro, sem assar.
- `gente.py` grava em `SAIDA` (padrão `/home/claude/gente_saida`); depois `python3 fontes3d/assar/pacotes.py $SAIDA real3d noiva` recorta só quem mudou. `parte(..., leve=.72)` protege a peça na malha do celular.
- `est.py id` lista triângulos que o golpe estica; `tests/campeao.html?k=id&v=3cf&pose=anda` é a vitrine (`q=media` mostra a versão do celular).

## Criaturas realistas

As criaturas usam o mesmo formato e o mesmo material dos campeões (`FERAS` em `campeoes.js`).

- `fontes3d/gente/bicho.py`: corpo esculpido por campo de distância (uniões suaves), crânio humano, pelos, pesos pelos ossos de `rigs_.py`. O ladrão de túmulos e a gárgula partem do corpo MakeHuman, como os campeões.
- `cranio_parede.py` gera `js/render/cranio.js`, o crânio leve dos nichos e ossadas.
- `filab.sh` assa a fila escrita em `/tmp/filab` ("nome resolução" por linha), 1 a 3 minutos cada.
- `tests/campeao.html?k=lobo&v=3333&poses=anda,prepara,bate,cai` mostra as poses.
- As texturas só sobem à placa de vídeo quando a região da criatura está perto (`prepare` em view.js).

## Golpes, projéteis e partículas

- `js/render/atlas.js` desenha a folha de figuras (gota, faísca, chama, lasca, pena, morcego, escaravelho, runa...); `fx.js` anima partículas, marcas no chão, raios, riscos e o clarão que ilumina a sala.
- `js/render/projeteis.js` guarda o que voa: flecha, virote de prata, orbe, alma, teia, laço, onda, frasco, talhos.
- `js/render/golpes.js` diz como cada arma, criatura e habilidade aparece, e o que espirra de quem apanha (`FEITO`). Golpe novo: uma entrada em `magia`, com a forma dizendo o que é e a cor só confirmando.
- `node tests/efeitos.mjs saida.jpg todos` fotografa os 56 ataques em quatro instantes.

## Testes

`tests/*.mjs` esperam `window.ok`, que só vem com a ilha inteira carregada (`window.aberto` marca o menu). `MAPA="maca,osso;*alvorada" node tests/mao.mjs m 390 844 media alvorada` fotografa armas na mão e itens no chão.

`node tests/resposta.mjs real` mede os controles com relógio falso: toques perdidos, passos a mais e demora entre o toque e a ação. Nenhum toque pode sumir, e um toque de até 260 ms vale um passo só.

`node tests/bal.mjs 300` mede vitórias e colocação por campeão. `node tests/perf.mjs media pasta1 pasta2` compara o custo do quadro entre versões.

`node tests/match.mjs 60` joga partidas inteiras sem tela: duração, vitórias por campeão, retomada idêntica.
`node tests/nivel.mjs 60` põe a inteligência dos adversários no lugar do jogador e mede vitórias por dificuldade.
`node tests/play.mjs 390 844 m media` joga no navegador e tira prints (Playwright); `CENAS=paineis,armas,auto,perf` escolhe o que rodar.
`node tests/edge.mjs` confere telas pequenas, salvar e retomar, morrer, assistir e vencer.

## Ritmo e forja (28/12)

- Regiões de 9 x 9 casas (`aperta` em maps.js converte as plantas desenhadas em 11 x 11).
- Passada larga (`larga` em turn.js): sem ninguém acordado à vista, duas casas valem um turno, para o jogador e para os adversários.
- O recipiente mais perto de cada campeão guarda o que falta para a primeira arma.
- Correr (`rumo` em ui.js, `G.corre` em main.js, tecla H): baú visto, depois canto não visto, depois região com o material que falta.
- Forja em bancada (`banca` em ui.js): toda receita é a soma de duas coisas; tocar ou arrastar. As receitas não mudaram.
- Medido em 60 partidas sem tela, antes e depois: primeira forja no turno 53 → 7; tempo de vida em vazios de mais de 8 turnos 58% → 33%; inimigo à vista 26% → 41%; partida mediana 328 → 243 turnos.

## Armas, aptidão e movimento (29/12)

- Ninguém começa armado: soco (`punho` em moves.js). O recipiente mais perto de cada campeão tem uma arma comum de tipo sorteado.
- Aptidão (`aptidao`, `SEGUNDA` em moves.js): 100% com o tipo do campeão, 75% com o segundo, 50% com os outros.
- Alcance: curto 1 casa, lança 2, cetro 4, besta 5; quem atira bate mais fraco e pior ainda colado.
- 97 receitas em vez de 107, sem componentes. Metal dá dano, osso faz sangrar, cristal e ectoplasma roubam vida (`TIPOS` e `FAMILIA` em data.js). Rara em uma junção, épica em duas.
- `node tests/armas.mjs 300` mede vitória por alcance, aptidão, forjas e peças vestidas.
- Movimento (anim.js e view.js): deslocamento com inércia, altura do quadril tirada da perna de apoio (`pisa`), olhar e ombros antes do corpo (`look`), postura de guarda (`alerta`). `tests/movimento.html?k=dracula&seq=passo|guarda|golpe|soco&n=9` mostra em quadros.

Receitas de arte, animação, material e medição, com o que não funciona: `CAMINHO.md`.
