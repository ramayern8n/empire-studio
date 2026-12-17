# Roteiro da gag: "Donkey Excited" (`teste-hydrogen`) · RASCUNHO PARA APROVAÇÃO

**Título provisório:** "He wanted to feed the donkey… the donkey wanted HIM 😭🐴"
**Duração total:** ~17,1 s = original 3,6 s + versão Roblox 13,5 s (hits: mediana 15,7 s; regra 13–20 s)
**Formato:** 720×1280 (vertical 9:16), corte seco do original para a versão Roblox, sem narração e sem texto na parte Roblox.

## Premissa do clipe, levada ao pé da letra
O clipe é *"a criança estava animada para conhecer o burro, até o burro ficar animado demais para conhecer ela"*.
A escalada pergunta: **e se o burro ficasse TÃO animado para conhecer o Brian que não ficasse só na cerca — e sim arrombasse a porteira da baia e saísse correndo atrás dele pelo celeiro?**
Uma única escalada nascida da premissa ("o burro quer muito conhecer ele"). Sem piadas genéricas coladas.

## Parte 1: original (3,6 s)
Trecho **0,0 s → 3,6 s** do clipe real, com o som original: menino apontando animado, abertura mostrando o burro na baia, burro abrindo a boca com o pico sonoro e o menino disparando pelo corredor do celeiro.
O corte seco acontece em **3,6 s**, ainda com o menino correndo em pânico no corredor (antes de chegar seguro no adulto lá fora), mantendo a tensão alta para a versão Roblox.
*(Alternativa: usar os 4,6 s inteiros, onde ele já chega no adulto e o som cai para -38,8 dB.)*

## Parte 2: versão Roblox (13,5 s, 7 planos)
- **Elenco:** **Mini Brian** (`brian` em escala infantil ~0,65, **sempre com a jaqueta roxa ES, símbolo ES, boné roxo para trás e cabelo castanho dele**, nunca com a roupa bege do menino do clipe), **Donkey** (novo animal articulado), **Nana** e **Josh** ao fundo na saída do celeiro.
- **Objeto nas mãos:** Mini Brian segura uma **cenoura** (`carrot`) para oferecer ao burro — dá motivo visual imediato para ele querer se aproximar e cria interação clara até o fim.
- **Cenário:** `barn` (novo): corredor rústico de celeiro em madeira texturizada, parede vermelha da baia à direita, porteira de madeira (que abre/quebra na escalada), carrinho de mão escuro ao lado da baia, cordão de luzes vermelhas nas vigas, feno/folhas no chão e saída aberta ensolarada com árvores ao fundo.

| # | Tempo | Plano | Ação (causa e mudança visíveis a cada 1–2 s) | Som (só `sfx/`, síntese ou clipe) | Etapa |
|---|---|---|---|---|---|
| 1 | 0,0–2,0 (2,0 s) | Médio próximo, enquadramento fiel ao início do clipe (carrinho de mão e baia atrás) | Mini Brian aponta animado para a direita com uma mão e ergue a cenoura na outra; olha rápido para a câmera (`amazed` → `bigHappy`) e volta para a baia | Ambiente de fazenda + `pop_b` quando ergue a cenoura + risadinha (`gen_child_giggle`) | Fiel |
| 2 | 2,0–4,0 (2,0 s) | Geral abrindo (câmera recua revelando o corredor do celeiro, vigas, luzes, Nana/Josh lá atrás) | O burro debruça cabeça e orelhas por cima da cerca da baia olhando para Mini Brian e para a cenoura; Mini Brian dá dois passos para frente estendendo a cenoura | `whoosh_air` curto na abertura de câmera + bufada/respiração (`gen_giant_inhale` suave) | Fiel |
| 3 | 4,0–5,8 (1,8 s) | Médio lateral/3/4 pegando burro + Mini Brian | **Causa:** o burro estufa o peito, abre a boca enorme e solta um zurro estrondoso com ondas sonoras (`soundRings`) saindo do focinho. Mini Brian leva um susto (`amazed` → `terror`), recua segurando a cenoura e gira o corpo para fugir | Zurro forte (trecho do clipe original tratado ou síntese + `soundRings`) + `gen_shock_sting` | Fiel |
| 4 | 5,8–8,0 (2,2 s) | Geral de ação (câmera acompanha de trás/lado) | Mini Brian dispara correndo pelo corredor olhando para trás em pânico. **ESCALADA (causa visível):** o burro, empolgadíssimo, dá uma patada/encontrão na porteira de madeira da baia — as tábuas estilhaçam (`splinters`), a porteira escancara e o burro salta para o corredor atrás dele! | Passos rápidos + `rockslide`/`explosion` curto de madeira estilhaçando + grito curto do Brian (`brian_mmm-aaah-hot` cortado) | Escalada |
| 5 | 8,0–10,0 (2,0 s) | Tracking frontal recuando à frente do Brian | Mini Brian corre em direção à câmera acenando os braços e segurando a cenoura (`terror`); logo atrás, o burro vem galopando rápido e ganhando distância, orelhas balançando e boca aberta; ao fundo, Nana vê e ergue as mãos (`hollowShock`) | Galope ritmado (síntese `numpy` de cascos) + zurro em crescendo (`riser` + zurro) | Escalada |
| 6 | 10,0–11,5 (1,5 s) | Médio baixo / quase alcance | O burro alcança bem atrás do Mini Brian, estica o pescoço sobre o ombro dele, abocanha a cenoura da mão de Brian (`chomp`) e solta um zurro feliz bem na nuca dele, balançando palhas e poeira | `pop_c` / mordida crocante + zurro alto + `whoosh_quick` | Escalada |
| 7 | 11,5–13,5 (2,0 s) | **Close de reação do Brian**, segurado 2,0 s | Mini Brian congelado em `hollowShock` / `surprised` (olhos arregalados, boca aberta, cenoura sumiu da mão). Bem atrás do ombro dele, a cabeçona do burro sorri feliz mastigando a cenoura, com as orelhas caídas de alegria | `gen_shock_sting` suave seguido de mastigação / bufada feliz baixa do burro | Reação final |

## Como a regra de fidelidade e ritmo é cumprida
- Planos 1–3 repetem exatamente a sequência do clipe real (apontar animado → revelar corredor + burro na cerca → burro abre a boca e criança recua para fugir).
- A partir do plano 4 a história avança com causa visível na tela (o burro arromba a porteira e persegue Brian até pegar a cenoura), com mudança clara de ação e câmera a cada 1,5–2,2 s — sem pressa e sem cortes confusos.

## Checagem contra as 8 regras
1. Total 13–20 s: **17,1 s** ✔ · original 3–5 s: **3,6 s** ✔ · Roblox 10–15 s: **13,5 s** ✔
2. Piada entendida em 1–2 s ✔ · planos entre 1,5 e 2,2 s (média **1,93 s**), variando médio, geral abrindo, detalhe lateral, tracking de corrida e close final ✔
3. UMA escalada nascida da premissa ("o burro ficou animado demais para conhecer ele") ✔
4. Termina em close de reação segurado **2,0 s**, nunca em tela vazia, com o burro atrás da cabeça do Brian ✔
5. Brian protagonista (Mini Brian com jaqueta roxa ES, boné e cabelo originais), elenco de apoio recorrente (Nana, Josh) e expressões fortes (`amazed` → `bigHappy` → `terror` → `hollowShock` / `surprised`) ✔
6. Sem ElevenLabs nem API paga; sons apenas de `sfx/`, síntese Python e áudio do próprio clipe ✔
7. Sem texto e sem narração na parte Roblox ✔

## Itens novos que o motor precisará (nada será construído antes da sua aprovação)
Todos conferidos em `docs/registry.md`:
1. Set `barn` (novo — `src/engine/sets/barn.ts`, com parâmetro para porteira fechada vs. arrombada/aberta, carrinho de mão, vigas, luzes vermelhas, feno e saída ensolarada com árvores).
2. Animal/efeito `donkey` (novo — `src/engine/vfx/donkey.ts`, corpo liso/articulado com cabeça, mandíbula que abre grande, orelhas expressivas, pernas que galopam e estado mastigando cenoura).
3. Prop `carrot` (novo — cenoura presa na mão via `handOf` e removida/transferida para a boca do burro).
4. Sons: mistura de `sfx/` existentes + galope/mordida sintetizados em `numpy` + trecho do zurro extraído do próprio clipe original (0 custo).

## Perguntas para você (com padrões recomendados)
1. **Corte do clipe original:** prefere **0,0 → 3,6 s** (padrão recomendado: corta ainda no meio da corrida em pânico, mantendo o suspense) ou o clipe quase todo (**0,0 → 4,6 s**)?
2. **Objeto na mão (cenoura):** aprova o Mini Brian segurando uma **cenoura** para alimentar o burro (dá causa visual clara do início ao fim e o burro rouba ela no final), ou prefere sem objeto na mão?
3. **Escalada:** aprova **"o burro arromba a porteira e corre atrás do Brian pelo celeiro até pegar a cenoura e sorrir atrás dele"**, ou prefere outra variação (por exemplo, o zurro ser tão forte que sopra o Brian para fora do celeiro como um vento)?
