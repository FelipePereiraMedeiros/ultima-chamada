# Falas dos campeões

Gravações em `voz/<campeão>_<fala>.mp3`; a segunda e a terceira versão levam número (`_golpe2`, `_golpe3`). Quantas existem: `VOZES` em `js/audio.js`. Disparo: `fala()` em `js/main.js`. Ferramentas: `fontes3d/vozes/` (ver `CAMINHO.md`).

## Drácula (voz do Felipe, modulada)

Conde. Os aldeões descobriram o que ele era, chamaram-no de demônio e mataram a esposa. Quer a Última Chama para trazê-la de volta. Educado, cansado, amoroso com ela e ferino com o resto; fúria só no supremo.

| Arquivo | Quando | Fala | Tom |
|---|---|---|---|
| escolha | selecionado | Boa noite. A mesa está posta... para dois. | B |
| inicio | começa a partida | Esperei séculos por você, meu amor. Espero só mais esta noite. | B |
| golpe | ataca, 1 em 5 | Por ela! | B |
| golpe2 | | Abra caminho! | B |
| golpe3 | | Ajoelhe-se! | B |
| magia | Beijo Rubro e habilidade de arma | O sangue me obedece. | B |
| magia2 | | A sua vida... pela dela. | B |
| supremo | Revoada | Queriam um demônio? Ei-lo! | C |
| dano | é ferido, 1 em 5 | Já me feriram pior. | B |
| dano2 | | As tochas doeram mais. | B |
| dano3 | | Que insolência! | B |
| fraco | abaixo de 30% da vida | Ainda não... Ela me espera. | B |
| esquiva | o golpe do inimigo erra, 3 em 10 | Você feriu a névoa. | B |
| encontro | primeira vez que vê um rival | Mais um com uma tocha na mão. | B |
| encontro_helsing | vê Van Helsing | Caçador... Foi gente como você que a levou. | B |
| encontro_noiva | vê a Noiva | Elara... Também lhe roubaram o amor. | B |
| abate | mata um campeão | Durma. Eu invejo você. | B |
| abate2 | | Perdoe-me. Ela vem primeiro. | B |
| monstro | mata o primeiro monstro grande (ogro, golem, troll, wyrm) | E o monstro... era eu? | B |
| lendario | forja item lendário | Digno da noite em que ela voltar. | B |
| nevoa | a região dele vai fechar | Esta névoa... não é minha. | B |
| final | restam dois | Só você... entre mim e ela. | B |
| morte | morre | Perdoe-me, meu amor... A mesa fica posta. | C |
| desperte | cena final, 2,6 s | Desperte, meu amor. | B |
| castelo | cena final, 25,2 s, a menina dança | O castelo não está mais vazio. | B |

As duas últimas são uma gravação só (`vitoria` em `cortes/dracula.json`), partida em 2,0 s. Campeão ainda sem cena usa a fala `vitoria` inteira.

## Os outros nove

Roteiro para gravar: documento "Última Chama: roteiro de falas" (`f43bc114-711a-42da-9e74-5a203db2d4fa`). Mesma ordem em todos: escolha, inicio, golpe, golpe2, golpe3, magia, magia2, dano, dano2, dano3, fraco, esquiva, encontro, encontro_X, encontro_Y, abate, abate2, monstro, lendario, nevoa, final, vitoria, supremo, morte.

| Campeão (chave) | Encontros X e Y | Voz |
|---|---|---|
| helsing | dracula, lobisomem | Felipe, quase sem efeito |
| criatura | fantasma, noiva | Felipe, muito grave e lenta |
| lobisomem | helsing, dracula | Felipe, ofegante, com rosnado |
| fantasma | sereia, medusa | Felipe, limpa, eco de teatro |
| mumia (Ankhotep) | dracula, helsing | Felipe, seca, menos drive que o Drácula |
| sereia | fantasma, noiva | falta amostra: jovem, doce, com ar |
| medusa | fantasma, morgana | falta amostra: grave e firme |
| morgana | mumia, medusa | falta amostra: afiada, debochada |
| noiva | dracula, fantasma | amostra `amostras/noiva.wav` no PC, atuação do Felipe |
