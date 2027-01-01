# Caminho das pedras

Só o que vale para a versão em bonecos. O que era do estilo realista (pele, olho, fios, escultura em Blender) está no ramo `versao-realista`.

## Personagem ou criatura
1. Editar o bloco dele em `fontes3d/bonecos/quem.py` ou `feras.py`. Refazer: `cd fontes3d/bonecos && python3 quem.py <id>` (5 a 20 s).
2. Olhar em `tests/campeao.html?k=<id>&v=3C&q=media`: de frente, **de perfil** e no celular (`q=media`) antes de aprovar.
3. Movimento: `tests/poses.html?k=<id>&poses=olhaE,vence,lanca60:1.2&z=2` e `tests/juntas.html?k=<id>` (mede peça que descola).
4. Fechar: `node fontes3d/assar/assar.mjs icones,caras,vultos`, `node tests/maos.mjs`, `node tests/jogo.mjs`.

Regras que custaram erro:
- **Mão**: eixos D dedos, P palma, T polegar. Direita T = D x P, esquerda T = P x D. A mesma mão serve à primeira pessoa.
- **Peso de osso**: pano ou peça que cruza junta usa campo (`tronco`, `braco`, `pescoco()`), nunca um osso só. `une()` copia o peso da pele do próprio membro. Pescoço tem osso `nk`. Punho dobra até 54 graus e o resto do ângulo sai do cabo na palma.
- **Cabeça maior**: cresce a cabeça e encolhe a escala do boneco. As animações são giros, nada quebra.
- **Rosto** é gravado por fórmula em textura pequena. Triângulo virado volta a ter cor por vértice, senão vira estilhaço. De perfil: nariz e costura têm de nascer da face (`supf`).
- **Triângulos**: olho, listra e atadura não se simplificam (`fixo=2`). Borda arredondada em tira multiplica malha: usar `tfix=1`. Simplificar sempre copiando normal, cor e oclusão da malha fina.
- **Juba e cabelo**: telhas curtas. Mecha longa vira caracol e solta fio. Cabelo atrás de véu: crescer o véu na mesma altura.
- **Cor**: fria demais em todos apaga a identidade, cada um puxa para o seu tom. Brasa pede laranja escuro. Julgar com luz fria e depois com a tocha.
- Pontos brancos na tela: normal zero. Pontos pretos no contorno: relevo maior que a face.

## Gesto e animação (`js/render/gestos.js`, `anim.js`)
1. Escrever o lugar da palma em metros (pés, quadril, tronco ou cabeça) e para onde vai o cotovelo; a solução de dois ossos acha os ângulos.
2. Peso no pé: deslocar o corpo pelo pé de apoio. Atrasos: quadril 0, tronco 0,05, cabeça 0,07, braço 0,1, punho 0,16 s.
3. Ritmo por instantes desiguais; chave repetida é pausa. Trocar de campeão: `st.corta` no primeiro quadro.
4. Saia: limite de perna na tabela `SAIA`. Braço esticado até o chão não funciona.
Conferir: `tests/movimento.html?q=media&k=<id>&seq=passo|guarda|golpe|entra&n=9`.

## Superfície e cenário
- Item: conferir o metalness antes de mexer em textura; só aço, ferro e ferrugem são metal. Quem deixa de ser metal estoura perto da tocha: escurecer no `SRF`.
- Água com cinco luzes é o item visual mais caro (+4,6% no Pântano). Poça só fora do tapete e da escada (`molha`).
- Texturas e peças do cenário: `fontes3d/cenario/`. Estátua e crânio gigante foram gerados pelo código do ramo `versao-realista`.

## Vozes
Roteiro e gatilhos em `VOZES.md`. Ferramentas em `fontes3d/vozes/`:
1. `python corta.py gravacao.m4a` lista os trechos de fala. Conferir quais se juntaram e gravar os cortes em `cortes/<campeão>.json`.
2. `python lote.py <campeão> gravacao.m4a` corta e modula. Grito sobe o tom da voz e pede descida maior (`TETO`); sussurro pede drive leve.
3. Voz feminina: `python timbre.py <pasta> <amostra>` no PC do Felipe (`Documentos\BlenderMCP\vozes`, com `venv`). Não mexer no tom antes de entregar: embola as palavras. Limpar o eco da sala (`afftdn`), senão vira sílaba repetida. Fala sussurrada falha.
4. Transcrever tudo depois do efeito (`confere.py`, no PC). Atualizar a contagem em `VOZES` (`js/audio.js`).
Já reprovado pelo dono: voz toda sintética (robótica).

## Medir
- Custo do quadro: duas versões abertas juntas, blocos alternados (`scripts/par.mjs` da skill oficina-de-jogos). A mesma versão contra si varia até 2,4%.
- Esperar `window.prontos` e 25 quadros antes de medir. Referência: celular 19,5 MB no total, PC 50,7 MB.
- `${...}` dentro de aspas simples em sombreador não é trocado: tela preta sem erro de sintaxe. Olhar `pageerror`.

## Processo
- Um personagem por vez, no máximo duas rodadas de olhar, commit a cada um. Agentes em paralelo gastaram 460 mil tokens numa etapa só: evitar.
- Mudança pequena: testar só o que mudou.
- Publicar no artefato só os arquivos alterados, com `base_version` da versão viva.
