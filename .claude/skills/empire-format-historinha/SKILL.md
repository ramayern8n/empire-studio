---
name: empire-format-historinha
description: Formato Historinha (vertical, ~2–3 min) e Short original (≤ 60 s) da Empire Studios — COMO escrever e estruturar a história: gancho, ~400 palavras, plantas e recompensas, cliffhanger, shot list em dados e legenda palavra por palavra. Independe da rota de render. Use ao pedir título, roteiro, historinha, história narrada ou storyboard.
---

# Formato Historinha — como contar bem (criado em 2026-12-17)

Medido em um vídeo de referência de 2:28 (escola de magia): ~40–50 planos, corte a cada 2–4 s, narração contínua, legenda de uma palavra por vez, final "TO BE CONTINUED / PART 2: título". Isso casa com o que o estúdio já medeu nas 10 amostras: **370–435 palavras ≈ 2 min** a ~188 palavras/min (`empire-studios-story-video/references/title-script-style.md`, `script-rules.md`).

## Estágios (✋ = pare e espere o "sim")
| # | Estágio | Saída (arquivo) |
|---|---|---|
| 1 ✋ | 10 títulos com premissa de 1 linha | escolha do dono |
| 2 ✋ | Roteiro de ~400 palavras | `projects/<nome>/script.txt` |
| 3 ✋ | Voz (ElevenLabs Brian, estimativa antes) e alinhamento | `narration.wav`, `words.json` |
| 4 ✋ | Elenco e sets usados (reuso primeiro) | fichas, lista de sets |
| 5 ✋ | Shot list + look board (8–14 quadros) | `shots.json`, prancha |
| 6 | Render pela rota (ver `empire-video`) | tomadas MP4 |
| 7 | Pós: legenda, SFX, música em cena-chave | `final.mp4` |
| 8 ✋ | Revisão e `save_final.py` | Videos finais + Drive |

## Roteiro: a estrutura que segura (3 min = 4 blocos)
1. **Gancho (0–5 s):** a frase mais forte da história, sem apresentação. Ex.: "O mais fraco da escola acabou de derrotar o mais forte, e ninguém entendeu como."
2. **Regra do mundo + desejo (5–30 s):** quem é Brian (narrador, "eu"), o que ele quer, o que impede.
3. **Escalada em degraus (30 s–2 min):** 3 a 4 complicações, cada uma **maior e mais visual** que a anterior. Uma **planta** cedo (objeto, frase, regra) que paga no final.
4. **Virada + cliffhanger (últimos 20–30 s):** revele uma coisa e abra outra pergunta. **Regra do canal: final de novela, nunca "no próximo Short tem X"** (memória `studio-empire-shorts-cliffhanger`).

Regras de escrita: inglês simples e falado, frases curtas, uma ideia por frase, **uma ação visível por frase** (vira um plano). Brian é a voz do "eu". Proibido recriar personagens ou enredo de vídeos de terceiros: use só o **método**.

## Shot list em dados (`shots.json`) — é o que liga ao render
Um objeto por plano: `id`, `palavras` (índices em `words.json`), `set`, `elenco`, `enquadramento` (close / médio / aberto), `camera` (movimento + FOV + DOF), `expressao` (troca na palavra que motiva), `gesto`, `vfx`, `sfx`, `luz` (look). Regras:
- **Mudança constante:** algo muda na tela a cada 1–3 s (corte, empurrão de câmera, expressão, efeito). Ação legível acima de tudo.
- **Rostos vivos e movimento real:** boca acompanha a fala, piscar, olhar para as coisas; quem anda atravessa o chão e a câmera acompanha. Evite plano lateral com mesa entre os atores: use por-cima-do-ombro → close → dois-planos de frente.
- **Legenda:** uma palavra, branca com contorno, linha de base a ~71% da altura; rostos ficam nos 45% de cima.
- **Planos herói** (abertura, clímax, cliffhanger) recebem mais cuidado; o resto usa kits reaproveitados.

## Eficiência (o que mais economiza)
- **Mundo de série:** uma escola/vila fixa com 4–6 sets reaproveitados; cada história usa 2–3 e acrescenta 1.
- **Ficha de elenco fixa** por personagem e por série; Brian nunca muda (roxo + ES + boné para trás).
- **Roteiro e shot list primeiro, render depois.** Mudar uma frase custa tokens; mudar um plano renderizado custa horas.
- **Música só nas cenas de ação/terror, baixa, nunca o tempo todo** (memória `music-only-key-scenes`). Reuse faixas (cota ElevenLabs 30k/mês compartilhada).
- Verticais viram **Shorts** quando cortados em células de ≤ 60 s; planeje cada célula com seu próprio gancho.

## Áudio e entrega
Voz do Brian fixa em `data/voices.json`. Estimativa de créditos e "sim" antes de gerar. Final: `save_final.py` + `textos.json` em inglês (regras no `CLAUDE.md` do projeto). Pasta `Historinhas` (vertical 60–180 s) ou `Shorts`.
