# Última Chama 3D — Ilha de Vharun

Reconstrução em 3D do protótipo `ultima-chamada`: sobrevivência com exploração e forja, em tempo real, contra nove adversários.
Página estática, sem etapa de build: sirva a pasta por HTTP e abra `index.html`.

## Estrutura

```
js/core/      regras, sem tela nem som (roda no Node)
  data.js       itens, receitas, regiões e criaturas (do protótipo)
  heroes.js     os dez amaldiçoados e seus desejos
  kits.js       armas, habilidades e golpes das criaturas, descritos como dados
  world.js      relevo, objetos, colisão, estradas, recipientes e matos
  nav.js        busca de caminho (A*)
  planner.js    o que falta para forjar cada peça
  sim.js        partida: combate, névoa, saque, forja; estado em JSON puro
  bots.js       adversários, com as mesmas regras do jogador
js/render/    desenho (three.js); só lê o estado
  kit.js        oficina de modelagem por código
  chars.js      junta esqueleto, malha e material; guarda uma malha por nível de detalhe (LOD)
  heroes3d.js   os dez campeões; monsters.js, as nove criaturas; rigs.js, esqueletos e pesos
  sculpt.js     escultura: rosto, tronco, mãos, pregas, capas, mechas (densidade por setDetail)
  anim.js       animação por código
  items3d.js    armas e itens; também geram os ícones
  texgen.js     texturas pintadas na placa de vídeo ao abrir (chão, madeira, pedra, casca, folhas)
  cover.js      grama, flores e miudezas que acompanham a câmera, com custo fixo
  props.js      construções e objetos; scene.js monta a ilha
  fx.js         efeitos; view.js liga simulação, câmera e tela
js/ui/ js/input.js js/audio.js js/main.js
```

## Testes

`node tests/world.mjs` confere se todo ponto da ilha é alcançável.
`node tests/match.mjs 60` joga partidas completas sem tela e mostra duração, vitórias por campeão e se salvar e retomar dá o mesmo resultado.
`node tests/play.mjs 390 844 m media` percorre o jogo no navegador e tira prints (precisa do Playwright).
`node tests/perf.mjs media` compara o custo do quadro entre versões; `tests/prof.mjs` separa por camada.
