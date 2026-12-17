# Brian's Vet Escape: plano de produção (roteiro aprovado em 2026-12-17)

Estado: **props prontos em Sculta (CPU). Nada de Blender, nada de GPU até a GPU ficar livre e o dono liberar.**
Parte real: `ref_vet.webm` 0–2,9 s (87 frames @30). Parte Roblox: 12,7 s = 381 frames @30. Total ≈ 15,6 s.

## Props prontos (`empire-studio-blender/assets/props/sculta/`, todos com `.sculta` + `.glb` + `_preview.png`, geometria WT=ok / NM=0)
| Peça | Arquivo | Observações para a animação |
|---|---|---|
| Cachorro Buddy (Adopt Me fofo) | `pet_adoptme_cute_dog` | 31 partes separadas: `head, muzzle, nose, tongue, eye_l/r, spark_l/r, brow_l/r, ear_l/r, ear_in_l/r, leg_*, paw_*, tail, tail_tip, harness_*, tag`. Frente = -Y, ~0.55 m. Pivô do pescoço ≈ (0, -0.12, 0.34); orelhas pivotam em (±0.135, -0.18, 0.55) |
| Óculos do cachorro | `prop_dog_shades` | Mesma origem do cachorro: só colocar como filho da cabeça. Aparecem no plano 7 com "ding" |
| Carro vermelho | `prop_hatch_car_red` | ~4 m, frente -Y, Brian no banco ESQUERDO (x<0). Falta a porta traseira direita (abertura y 0,075..1,025). Placa "ADOPT" atrás, luminoso de táxi no teto. Versão boxy, refinar depois (cantos mais redondos, bolinhas nos bancos por textura) |
| Porta destacável | `prop_car_door_red` | Origem = base da dobradiça. Posição no carro: (0,82; 0,075; 0). Deitada no chão (plano 6–7) fica ~0,95 x 0,95 m, o cachorro fica em cima da pele vermelha |
| Poção de pet | `prop_pet_potion` | Cabe no bolso da porta (pocket em x -0,075, y 0,62, z 0,56 da porta). Cai quando a porta sai |
| Osso de pelúcia | `prop_plush_bone` | Banco de trás, plano 2 |
| Placa ADOPT ME PET SHOP | `prop_sign_adopt_shop` | 2,4 x 0,7 m, lê-se de -Y |
| Placa VET CLINIC | `prop_sign_vet_clinic` | 1,8 x 0,55 m, lê-se de -Y |
| Ovo no retrovisor | reuso `prop_steal_egg_tiny` ou `prop_frost_egg` | pendurar em (0, -0,80, 1,25) do carro |
| Plateia de pets | reuso `pet_adoptme_bunny`, `pet_adoptme_ginger_cat`, `pet_adoptme_unicorn` | blocky, ficam atrás (fundo), cachorro principal é o único fofo v2 |
| Brian | `cast/glb/brian.glb` | jaqueta roxa ES e boné, expressões abaixo |

Ainda falta (próximas rodadas): cenário da rua (`vet_street.blend`: Noodles, Pharmacy, Milk Tea, Phone Shop + as 2 placas), copo de milk tea do Brian (reuso `prop_foam_cup` pintado), faíscas (efeito no render).

## Timeline dos planos (frames @30 fps contando só a parte Roblox, começa em 0)
| # | Frames | Tempo no vídeo final | Câmera | Ação e rostos |
|---|---|---|---|---|
| 1 | 0–42 | 2,9–4,3 | Médio frontal por dentro do carro, DoF f/2.8 | Brian: `bigHappy` com a fala (talkA/E/O). Copo na mão. VET CLINIC atrás da janela |
| 2 | 42–78 | 4,3–5,5 | Banco de trás, câmera lateral | Buddy em pé: orelhas sobem, cabeça vira (0,5 s), osso de pelúcia no banco. Silêncio 0,25 s no fim |
| 3 | 78–111 | 5,5–6,6 | Close do cachorro | Olhos enormes, treme, gota de suor, olha pro puxador. Poção visível no bolso da porta |
| 4 | 111–171 | 6,6–8,6 | Aberto ao lado do carro andando | Porta abre (60°), Buddy chuta, porta solta e cai, poção rola, Buddy pula nela |
| 5 | 171–195 | 8,6–9,4 | Janela do motorista | Brian vira a cabeça, `hollowShock`, olhos arregalados |
| 6 | 195–237 | 9,4–10,8 | Aberto lateral, câmera acompanha | Buddy surfa na porta com faíscas. Passa na frente da ADOPT ME PET SHOP (ao lado da VET CLINIC), bunny + gato ginger + unicórnio viram a cabeça (`amazed` não existe neles: só giro de cabeça) |
| 7 | 237–291 | 10,8–12,6 | Close frontal do cachorro | Óculos caem no rosto (ding), rabo balançando, orelhas ao vento |
| 8 | 291–303 | 12,6–13,0 | Faíscas cobrem a tela | Transição whoosh |
| 9 | 303–381 | 13,0–15,6 | Close do Brian, segurado 2,6 s | `deadpanFlat` -> `smugTongue` aos 1,2 s |

## Áudio (ordem: biblioteca `sfx/`, depois grátis CC0, depois ElevenLabs)
Já existe em `empire-studio/sfx/`: `door_creak` (porta abrindo), `meme_metal_pipe` (clang da porta caindo), `whoosh_*` (transições), `meme_tire_screech`, `dog_bark`, `gen_shock_sting` (plano 5), `meme_wow` / `crowd_cheer` (plateia de pets), `pop_*`.
**Baixado hoje (CC0, grátis, sem crédito):** `vet_car_engine_idle` (planos 1–3) e `vet_street_traffic` (ambiente de rua), créditos em `sfx/credits.json`. Eu não consigo ouvir: você precisa ouvir no primeiro mix.
**Não achei em CC0:** raspão de metal com faíscas (loop), rasgo da porta, ding do óculos, gemido do cachorro. Provisório com a biblioteca: `meme_metal_pipe` no lugar do rasgo, `pop_soft` + `bell_pop` no lugar do ding, `door_creak` esticado como raspão.
**ElevenLabs: GERADO em 2026-12-17 (30 créditos no total, ver `empire-studio/sfx/usage.md`). Texto antigo da lista abaixo: **ElevenLabs (só com seu sim, preço exato com `estimate_only` na hora, `generations_count: 1`):**
1. Fala do Brian, plano 1, voz fixa `brian` de `data/voices.json`: "Buddy, today is vet day!" (PT: "Amigão, hoje é dia de veterinário!").
2. Gemido/choramingo curto de cachorro (plano 3).
3. Raspão de metal em asfalto (loop 2 s) e rasgo de porta (1 s), se o provisório não ficar bom.
4. Ding de óculos (0,5 s).
Estimativa de ordem de grandeza: 4 itens bem curtos, cerca de 100 a 200 créditos no total, bem dentro do teto de 500 por vídeo; o número exato eu confirmo no `estimate_only` antes de gastar.

## Próximos passos (quando a GPU estiver livre e você liberar o Blender)
1. Montar `vet_street.blend` (rua + 2 placas) e escrever/rodar `animate_vet_escape.py` em `--mode board` (12–14 quadros, 540x960).
2. Revisar o board numa prancha única, corrigir enquadramento, render 1080x1920, montar com `remix_assemble.sh`.
Passagem ao Blender: ganho = só o Blender consegue rodar o rig do Brian canônico, o cenário PBR e o Cycles; alternativa sem Blender = continuar refinando props em Sculta (cachorro, carro mais redondo) e SFX. Aguardo seu ok para a etapa Blender.

## Áudio gerado em 2026-12-17 (30 créditos, 1 geração de cada)
Arquivos em `empire-studio/sfx/`: `voz/brian_vet_day.wav` (2,48 s, fala real 2,15 s), `gen_vet_dog_whimper`, `gen_vet_door_rip`, `gen_vet_scrape_loop`, `gen_vet_sparkle_ding`, mais `vet_car_engine_idle` e `vet_street_traffic` (CC0).
Atenção na mixagem: whimper e ding saíram baixos (picos -24 e -25 dB), subir +14/+15 dB. A fala dura 2,15 s e o plano 1 só tem 1,4 s: a fala começa ~0,1 s e a palavra "vet" tem que cair no corte para o plano 2 (reação do cachorro), então a fala passa uns 0,7 s por cima do plano 2. Ajusto de ouvido no primeiro mix. Não consigo ouvir: você precisa ouvir.
