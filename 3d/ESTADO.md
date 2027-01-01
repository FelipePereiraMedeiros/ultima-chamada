# Estado do projeto (31/12/2026)

Ler isto primeiro. Em seguida, só o arquivo da tarefa: `README.md` (estrutura e testes), `ESTILO.md` (visual dos personagens), `CAMINHO.md` (como fazer e o que já falhou), `VOZES.md` (falas).

## O que é
Última Chama, Ilha de Vharun: masmorra em primeira pessoa com battle royale por turnos, no navegador (celular e PC). 16 regiões, 10 campeões, 9 criaturas. Ramo de trabalho: `versao-boneco`. Jogo no artefato "Última Chama Bonecos" (`b90b6d9a-2f88-4e6c-b415-e0d538fe370f`). Roteiro de gravação: documento `f43bc114-711a-42da-9e74-5a203db2d4fa`.

## Pronto
- Regras, forja, domínio de arma de D a S (substituiu a aptidão 100/75/50), começo de mãos vazias, adversários, salvar e retomar.
- **Dons** (níveis 6 e 9): uma de duas melhorias por campeão, em `js/core/dons.js`; teste `node tests/dons.mjs 600`.
- **Equilíbrio (01/01/2027)**: 4 mil partidas entre bots, todos entre 8,4% (Van Helsing) e 12,8% (Criatura). O que decide é segurar o alvo, não o dano: o Fantasma perdeu o sangramento do laço e o atordoar do lustre (agora é do dom Queda Dupla); a Noiva ganhou o deslize de 3 casas no Véu do Além (`solo`: vale sem alvo); a Medusa petrifica a 3 casas e atrasa. Medir com `node tests/bal.mjs 2000`.
- **Mochila**: botão direito ou dedo parado larga, dois toques usam, o que caiu na casa aparece embaixo e volta com um toque; teste `node tests/mochila.mjs`.
- **Ópera** se monta, compila e fotografa a luz antes da chegada (`Salao.preparo`, `View.aprontaOpera`).
- **Labirintos sorteados por partida** (`js/core/maps.js`, semente em `S.mapa`): salas e marcos fixos; corredores e recipientes mudam. Nenhuma casa isolada, nenhuma saída fechada e sempre dois caminhos entre as saídas. Teste `node tests/mapas.mjs 1000`; ao mexer em `PLAN`, rodar de novo.
- **Materiais de lendária**: `certo` e `raro` em `MONS` (data.js), alfa soma `ALFA`; cerca de 0,7 arma ou peça lendária forjada por partida.
- Dez campeões e nove criaturas em boneco de stop-motion, com pescoço, punho e ombro presos ao esqueleto.
- Drácula: 24 falas com a voz do Felipe modulada. Gatilhos das 24 situações prontos para todos.

## Em andamento
1. **Vozes dos outros nove.** O Felipe grava, na ordem do roteiro.
   - Voz dele modulada: Van Helsing, Criatura, Lobisomem, Fantasma, Ankhotep.
   - Atuação dele com timbre feminino: Noiva (amostra aprovada, "Moça A"). Faltam amostras para Sereia, Medusa e Morgana.
2. **Cena final de cada campeão** em vídeo, feita no Blender (ler `fontes3d/cenas/LEIAME.md`). **Drácula pronto e no jogo** (`cenas/dracula.mp4`). Falas definidas pelo Felipe e fechadas: "Desperte, meu amor." em 2,6 s e "O castelo não está mais vazio." em 25,2 s, com a menina dançando. Sem outras falas. **Fantasma modelado e com provas aprovadas por mim, mas em espera a pedido do Felipe**: ele quer ver o do Drácula e definir as falas antes (`final_fantasma_em_espera.cmd` no PC). Depois, os outros oito no mesmo formato.
3. Drácula, opcional: regravar "Queriam um demônio? Ei-lo!", "Por ela!" e "Foi gente como você que a levou".

Depois do jogo pronto: VR no Meta Quest 3. Multiplayer: o estado já é JSON puro.

## Regras do dono
- Não mudar o cenário por enquanto. Não mexer no protótipo da raiz nem nos ramos `main`, `versao-3d`, `fable`, `versao-realista`.
- Anatomia das mãos correta, arma segura de verdade. Fantasma sempre de máscara. Ninguém parecido com ninguém.
- Mais de 30 quadros por segundo no celular. Nada de recurso sem uso.
- Nenhum serviço pago de voz. Amostra de voz só com licença livre ou de quem autorizou.
- Seguir ao próximo item sem pedir licença. Gastar só os tokens necessários.
- Antes de distribuir: trocar a amostra da Noiva ou pedir o aval da conta FunnyVoices no Freesound (som 546062, CC0).
