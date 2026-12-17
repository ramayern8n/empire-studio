# Teste Funny Remix (`teste-neon`): análise do clipe do burro no celeiro

Arquivo: `eUdUA0R4MbHsyt5fS3U_oQ.mp4` · 576×1024 (vertical 9:16), 4,67 s, tomada contínua sem cortes.
Folha de contato a 4 fps: `projects/teste-neon/contact_sheet_4fps.png` (19 quadros, 0,25 s cada).
Texto fixo no clipe real: *"My son was excited to meet the donkey until the donkey was excited to meet him"* + coração rosa borrado no canto superior direito.

## Transparência sobre vídeo e áudio
- **Vídeo:** analisei diretamente os quadros do `.mp4` (5 quadros-chave + a folha de contato de 19 quadros a 4 fps).
- **Áudio:** não ouvi reprodução de áudio como ouvido humano; li a representação visual de som/legendas gerada pelo leitor de mídia (`read_file` no `.mp4` e no `clip_audio.wav` extraído) junto com a tabela de níveis RMS do `remix_analyze.py`.

## Premissa (1 frase)
Um menino corre empolgado para conhecer um burro na baia de um celeiro, mas o burro bota a cabeça para fora e solta um zurro tão alto e animado na cara dele que o menino dá meia-volta e foge correndo pelo corredor.
A piada se entende em ~1,5 s (criança apontando feliz → burro zurrando gigante → criança fugindo).

## Tabela de momentos (tempo no original)
| t (s) | O que acontece | Câmera | Movimento (0-100) | Som (leitura visual + RMS) |
|---|---|---|---|---|
| 0,0–1,0 | Menino loiro de camiseta bege e bermuda escura ao lado de um carrinho de mão preto, olha e aponta empolgado com o dedo indicador para a baia à direita | Média-próxima, mão acompanhando | 15,8–23,4 | Voz infantil/adulto: *"see the donkey"* (-26 a -18,9 dB) |
| 1,0–1,5 | Menino corre animado até a cerca de madeira à direita; um burro cinza estica a cabeça e o pescoço por cima das tábuas da baia bem em cima dele | Abre/recua mostrando o corredor do celeiro (luzinhas vermelhas/brancas nas vigas, saída com sol e mãe + crianças ao fundo) | 22,8 | Início do zurro sobe para -17,9 dB |
| 1,5–2,0 | **Pico da piada:** burro abre a boca enorme e solta um zurro altíssimo (`OOOOOH / AAAAAH`) bem na cara do menino; menino trava por uma fração de segundo e gira 180° | Estável no corredor | 6,7–9,3 | **Pico de volume do clipe: -17,6 dB** (1,50 s), zurro forte e prolongado |
| 2,0–3,5 | Menino dispara correndo de costas para a câmera pelo meio do corredor de braços abertos em direção à mãe na saída ensolarada; burro segue de boca aberta zurrando | Fixa no corredor | 8,0–11,4 | Zurro continua forte e vai caindo (-24,9 a -29,6 dB) |
| 3,5–4,67 | Menino chega lá no fundo perto da mãe/família; burro recolhe um pouco a cabeça na baia | Fixa | 7,2–9,9 | Risada (*"ha ha ha"*) caindo de -28,1 para -38,8 dB |

## O que o motor já tem e o que precisamos checar/adicionar (via `registry.ts search`)
- **Já existe no registro:** `set:barn`, `effect:donkey`, `character:brian`, `character:nana`, `effect:soundRings`, `effect:shockRing`, `effect:windGust`, `effect:woodChips`, `effect:splinters`, `effect:puffs`; expressões `bigHappy`, `amazed`, `terror`, `fright`, `hollowShock`, `surprised`, `wink`; clipes `pointUp`, `walk`, `runLeaning`, `startle`, `scared`, `armsWide`, `fallSit`, `lookCam`; sons em `sfx/` (`gen_giant_inhale`, `whoosh_air`, `whoosh_short`, `riser_burst`, `rockslide`, `explosion`, `door_creak`, `pop_b`, `pop_soft`, `gen_sushi_munch`, `gen_shock_sting`, `gen_child_giggle`, `sfx/voz/brian_mmm-aaah-hot.wav`) + o zurro real do próprio clipe (`clip_audio.wav`).
- **A checar/criar (após aprovação, sem mexer nos outros projetos e com backup antes de qualquer edição em `src/`):**
  - Checar visual de `set:barn` e `effect:donkey` (e melhorar/estender via folha de revisão se precisarem de mais detalhe, expressão ou boca/orelhas animadas).
  - Prop de mão: **cenoura** (`carrot`, presa na mão do Brian via `handOf`) para dar foco visual claro à interação.
  - Quebra das tábuas da baia / tombamento do carrinho de mão + monte de feno onde Brian escorrega no fundo.
