# Proposta: Brian's Ice Cream Fix (gancho do sorvete do amigo)

Referência: `ref_icecream.webm` (19,6 s, 1080x1920). Parte real 0–5,0 s; parte Roblox 5,0–19,6 s (14,6 s).

## Análise do vídeo de referência
**Parte real (0–5 s):** cara de camiseta branca segura 2 casquinhas, "uma pra você", deixa uma cair na calçada, olha pro chão, agacha, junta o sorvete sujo de terra e termina estendendo a mão cheia de terra/serragem. Pico de áudio logo no começo (fala) e corte no gesto da mão.

**Parte Roblox (5–19,6 s), ritmo medido:**
| Tempo no vídeo | O que acontece |
|---|---|
| 5,0–6,0 | Médio frontal, oferece 2 casquinhas (réplica fiel do gancho) |
| 6,0–7,0 | Casquinha cai (plano baixo), splash |
| 7,0–8,5 | Detalhe do sorvete espalhado no chão + o pé dele |
| 9,0–10,2 | Close: olhos arregalados -> cara de paisagem -> sorriso safado (silêncio de 0,25 s em 9,75) |
| 10,5–12 | Agacha (plano aberto de lado) |
| 11,7–13,2 | Detalhe: a mão amassa o sorvete com serragem e gravetos na casquinha |
| 13,2–14,5 | Levanta, mostra o resultado "consertado" |
| 14,5–16 | Close da casquinha suja, com minhoca espiando |
| 15,5–17 | Menina de cabelo vermelho chega com a própria casquinha |
| 17–19,6 | Brian dá a mordida e fecha em close, sorriso safado, segurado ~2 s |

Pontos fracos do original: o fim é meio solto (a menina entra e sai sem payoff). Cenário "ok" mas chapado. Dá pra melhorar aí.

## Nossa versão: "Brian's Ice Cream Fix" (~19 s)
Premissa levada ao pé da letra: "consertou o sorvete dela" -> ele realmente SERVE o sorvete consertado pra ela. **Uma escalada só:** a Maya come.

Parte real: 0–4,8 s do vídeo do amigo (corta no gesto da mão suja).

| # | Tempo | Plano | Ação | Som |
|---|---|---|---|---|
| 1 | 0,0–1,6 | Médio frontal, câmera empurra | Brian no estacionamento da "Scoop Shack", 2 casquinhas, oferece uma pra câmera (igual ao original) | ambiente de tarde, passos |
| 2 | 1,6–2,6 | Baixo, câmera lenta | A casquinha escorrega e cai na calçada | pop do dedo, "splat" |
| 3 | 2,6–3,8 | Detalhe do chão | Sorvete espalhado na calçada, serragem, folhas, pé dele entrando | silêncio com pingo |
| 4 | 3,8–5,4 | Close | Olhos arregalados -> cara de paisagem -> `smug` (silêncio 0,3 s antes) | respiro, "ding" |
| 5 | 5,4–7,0 | Lateral aberto + detalhe | Agacha e amassa serragem e gravetos no sorvete | squish, crocante |
| 6 | 7,0–8,4 | Close da casquinha | Resultado "consertado", a minhoca espia | squeak |
| 7 | 8,4–10,6 | Dois personagens | A Maya chega pedindo o sorvete que ele tinha prometido. Brian entrega com reverência: "For you." | whoosh, voz opcional |
| 8 | 10,6–12,6 | Close da Maya | Dá uma lambida, congela, 0,5 s de silêncio total, olha pro Brian | silêncio, mastiga |
| 9 | 12,6–14,6 | Close do Brian | Ela dá uma mordida enorme e diz "...good" -> Brian `hollowShock`, segurado 2 s | stinger curto |

Melhorias sobre o original:
- Payoff claro (a Maya come e GOSTA), em vez de o final solto.
- Causa visível da queda (escorrega) e plano de reação em cada beat.
- Corte a cada 1–2 s, sempre fecha em reação segurada.
- Gráfico Empire Cinema 2.5: Cycles OptiX, serragem/calçada/pinheiros reais (PBR Poly Haven), luz de pôr do sol, quiosque + casquinha + minhoca em Sculta, profundidade de campo. Só o elenco é Roblox.

## Sons
- Cortes do vídeo (em `sons/`): queda/splat, whoosh, squish, squeak, crocante, e a parte Roblox inteira (06) e a real (07). **Ainda não ouvi nenhum:** foram cortados pelos picos do áudio e pelas cenas; confirma ouvindo quais valem a pena.
- Resto vem de `sfx/` e síntese NumPy (créditos ElevenLabs só se você aprovar, ~0–30).
- Cota compartilhada com os jogos: sem voz paga por padrão.

## Itens novos a construir
Cenário `scoop_shack_lot` (quiosque Sculta + pinheiros + serragem PBR), props `prop_icecream_cone`, `prop_icecream_dirty` (gravetos) e `prop_worm`. Elenco: Brian (jaqueta roxa ES) e `maya` já existem.

## Perguntas em aberto (padrão que eu recomendo)
1. A menina é a Maya? (sim)
2. Termina com a Maya comendo e o Brian chocado, em vez da minhoca + Brian comendo? (sim)
3. A fala "good" da Maya com a voz aprovada (Ivanna), ~10 créditos? (sim, ou sem fala)

## Andamento (2026-12-17, sem GPU, esperando o Blender das outras sessões acabar)
Feito:
- Props Sculta em `empire-studio-blender/assets/props/sculta/`: `prop_icecream_cone`, `prop_icecream_dirty` (serragem + gravetos), `prop_worm` (GLB + prévia PNG, `WT=ok`).
- 7 sons sintetizados com NumPy em `empire-studio/sfx/gen_icecream_*.wav` (drop_plop, splat_wet, squish_mulch, worm_squeak, big_bite, shock_stinger, silence_drip), script em `empire-studio-blender/projects/icecream_fix/make_sfx.py`. Sem crédito ElevenLabs.
Falta (precisa de GPU ou de OK):
- Cenário `scoop_shack_lot` e look board (Blender).
- Textura PBR de serragem/mulch (Poly Haven CC0): não existe em `assets/textures/`; baixo só com seu OK.
- Quiosque Scoop Shack em Sculta (dá pra fazer sem GPU).
