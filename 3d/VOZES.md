# Falas dos campeões

Gravações em `voz/<campeão>_<fala>.mp3`; a segunda e a terceira versão levam número (`_golpe2`, `_golpe3`). Quantas existem: `VOZES` em `js/audio.js`. Disparo: `fala()` em `js/main.js`. Tratamento: `fontes3d/vozes/modula.py`, tom B = `-4.5 .88 .7 .12 .14`, tom C = `-6.5 .84 1.1 .28 .18`.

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
| vitoria | vence | Desperte, meu amor. O castelo não está mais vazio. | B |

## Os outros nove

Roteiro completo, para gravar: documento "Última Chama: roteiro de falas" (claude.ai/artifact/XADpYqjCqr4cw2ifxRSYHw). As 24 falas seguem a mesma ordem em todos: escolha, inicio, golpe 1 a 3, magia 1 e 2, dano 1 a 3, fraco, esquiva, encontro, encontro com dois rivais, abate 1 e 2, monstro, lendario, nevoa, final, vitoria, supremo, morte. Voz de mulher a partir de gravação de homem: `moca.py` (mantém a entonação, perde clareza em fala sussurrada).
