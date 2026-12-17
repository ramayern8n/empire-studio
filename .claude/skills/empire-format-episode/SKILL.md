---
name: empire-format-episode
description: Formato Episódio longo horizontal (16:9, 5–11 min, ex.: PLAYER 2) da Empire Studios e como ele vira Historinhas e Shorts verticais. Use ao planejar, escrever, dividir em capítulos ou renderizar um episódio, ou ao reaproveitar um episódio em ~10 Shorts.
---

# Formato Episódio — um render, vários vídeos (criado em 2026-12-17)

Ideia: o episódio longo é escrito já em **células de ~1 min**, cada uma com gancho e cliffhanger próprios. Depois o mesmo roteiro, o mesmo cenário e a mesma animação são **regravados em 9:16** com outra câmera. Meta do dono: um episódio de ~11 min vira ~10 Shorts, com qualidade alta porque o trabalho pesado já foi feito.

## Estrutura
- **Episódio = 8 a 11 células** + abertura de 15–20 s. Cada célula: gancho (1ª frase), 1 evento visual forte, virada no último plano.
- A célula tem **seu próprio `script`, `words` e `shots`**: ela roda sozinha como Short e em sequência como episódio.
- Capítulos têm título curto e visual (vira título do Short).
- Fonte do enredo no PLAYER 2: `PLAYER-2-ROTEIRO-LEITURA.md` (Roteiro v4) e `ESTADO-ATUAL-PROJETOS.md`. Leia antes de mudar qualquer coisa.

## Fluxo
1. Roteiro do episódio dividido em células → ✋ aprovação.
2. Voz por célula (ElevenLabs, estimativa + "sim"; reaproveite faixas).
3. `shots.json` por célula com **duas câmeras**: `cam16x9` e `cam9x16` (mesma ação, enquadramento diferente; no vertical os rostos sobem e os fundos ficam mais fechados).
4. Render 16:9 do episódio → render 9:16 de cada célula pela mesma rota. Na rota Código isso é só renderizar a mesma cena com outra câmera (minutos). Em Blender seria caro; por isso a rota Código é a padrão aqui.
5. Pós: legenda, SFX, música em cena-chave. Episódio vai para `Videos longos`; cada célula para `Shorts` ou `Historinhas` (≥ 60 s).
6. Plano herói em Blender só se o dono pedir e a GPU estiver livre (corte híbrido a 30 fps).

## Regras
- Mesmo elenco, mesmos sets e mesma luz no 16:9 e no 9:16: o corte entre os dois não pode mudar a cara do mundo.
- Cada célula termina em cliffhanger de novela, nunca "no próximo Short".
- Escrita e ritmo: `empire-format-historinha`. Rota de render: `empire-video` (Código ou Blender). Gates e economia: `empire-video`.
