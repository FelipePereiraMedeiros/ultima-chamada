# Guia de estilo dos personagens

Escultura digital em stop-motion artesanal, sombria e melancólica. Vale para campeões e criaturas; o cenário segue o seu próprio.
Onde mora cada regra: `fontes3d/bonecos/oficina.py` (forma e cor) e `js/real/bonecos.js` (material e luz de recorte).

| Regra do guia | Como está | Onde |
|---|---|---|
| Cabeça com 35 a 40% da altura | 30 a 33% do queixo ao topo do crânio, 32 a 35% com cabelo ou chapéu; Criatura 27% e Lobisomem 28 a 30%, para continuarem os grandes | `CABECA` |
| Pescoço fino e longo, ombro caído e para a frente | junta do ombro 3 cm abaixo e 2 cm à frente, cabeça 4,5 cm acima | `Boneco.__init__` |
| Membro de arame, junta marcada | raio x0,84 (Criatura, Lobisomem e Helsing perdem menos) | `FINO` |
| Mãos pequenas | exceção: seguem grandes, porque seguram a arma e aparecem em primeira pessoa | `mao` |
| Nada espelhado | campo suave de até 1 cm, um olho 9% maior que o outro | `torto`, `olhos` |
| Olho fundo, olheira, pálpebra pesada, pupila pequena | `cova`, `orb`, `abre`, `rp` | `cabeca`, `olhos` |
| Nariz fino e projetado | largura x0,8, avanço maior; larga no Ogro e na Abominação | `cabeca` |
| Cabelo em mechas com caracol | só em mecha comprida; curta embola | `mecha` |
| Gola alta, botão grande, listra torta, costura | `gola`, `bola`, material 15, `ponto` | `quem.py`, `feras.py` |
| Fosco, 0,75 a 0,90 | massa, feltro, gaze, pano, cabelo. Metal 0,46+, olho 0,24 e gema ficam com brilho | `COR` |
| Paleta fria e apagada | toda cor passa por `tom()` e escorre para o tom do personagem | `TINTA` |
| Um ponto quente só | âmbar ou laranja queimado, uma peça ou família de peças por personagem | `FOCO` |
| Luz lateral fria e recorte | retratos e vitrine; no jogo a tocha é do cenário, então só o recorte frio é do boneco | `uRec` |

Quatro crânios para quatro mulheres: Sereia de peixe (olhos afastados, boca larga para baixo), Medusa em cunha de víbora, Morgana em lâmina com queixo em lua, Noiva em lâmpada com olhos enormes.

## Malha (segunda passada)

- Todo pano tem as duas faces e borda em meia-cana de espessura irregular, mínimo de 8,5 mm (`folha`). Lâminas 30% mais grossas (`blade` em itemkit.js).
- Nenhum cilindro é perfeito: `tubo` recebe uma deformação lenta própria, e `torto` entorta o boneco inteiro.
- Cotovelo, pulso, joelho, panturrilha e tornozelo saem de `manga` e `perna`; nó dos dedos, de `mao`. Amplitude maior na pele que na roupa.
- Detalhe que muda a silhueta é peça: escama da cauda, faixa, costura, grampo, aro e voluta da máscara, barras do avental.
- Assimetria por personagem: `TORTO` (juntas) e `ass` em `gola`.

