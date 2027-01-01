# Cenas finais (o desejo realizado)

Filme de maquete em 4:3, 24 quadros por segundo, bonecos parados a cada dois quadros, renderizado no Blender 5.3 (Cycles, placa do PC do Felipe).

1. `python3 elenco.py <quem>`: refaz os bonecos do jogo em malha inteira, com rosto, pálpebra, olho, sobrancelha e mão trocáveis, e cria quem só existe nas cenas (esposa, menina, erik sem máscara, senhor). Sai `<quem>.npz`.
2. No PC, `Documents\BlenderMCP\cenas`: `palco.py` (materiais, esqueleto, câmera, fogo, velas, rosas), `castelo.py` (cenário), `cena_<campeão>.py`, `elenco\*.npz`. Prova: `blender -b --factory-startup -P cena_dracula.py -- <ato> "1,120,160" 50 32`. Final: `final_<campeão>.cmd` (retoma de onde parou).
3. `python3 trilha.py <campeão>`: trilha sintetizada, sem amostra de ninguém.
4. `monta.sh <campeão>`: junta quadros e trilha em `cenas/<campeão>.mp4`.
5. `js/cena.js`: acrescentar o campeão em `CENAS` com a lista de falas (segundo, gravação). A fala toca por cima, então gravação nova não pede vídeo novo.

Enquadrar para 4:3 com o assunto no meio: em pé o jogo corta para quadrado, deitado para 3:2.

O que já falhou: amostra adaptativa e malha acesa servindo de lâmpada deixam pintas (usar só luz de ponto); objeto com escala zero também; câmera dentro da parede dá preto; pose sem chave antes do corte escorrega durante o plano inteiro; sorriso pintado não lê, tem de puxar a malha (`sorri`).
