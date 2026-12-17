# Roteiro da gag (`teste-neon`): "O Burro Empolgado Demais" · RASCUNHO PARA APROVAÇÃO

**Título provisório (EN):** "The donkey was TOO excited to meet him 🐴💨😂"
**Duração total:** ~19,0 s = clipe real 4,2 s + versão Roblox 14,8 s (dentro da faixa de hits: 13–20 s)
**Formato:** 720×1280 (9:16), corte seco do clipe real para a versão Roblox, sem narração e sem texto na parte Roblox.

## Premissa do clipe, levada ao pé da letra
No clipe real, o menino vai todo feliz conhecer o burro, mas o burro fica animado demais e dá um zurro gigante que faz o menino fugir correndo.
**A escalada (UMA única escalada, nascida direto da premissa):** e se o burro ficasse **TÃO** empolgado para conhecer o Brian que o zurro de alegria virasse uma **onda sônica** capaz de arrebentar as tábuas da baia, virar o carrinho de mão e soprar o Brian pelo corredor do celeiro até um monte de feno — e, quando a poeira baixa, o burro ainda viesse todo feliz dar "oi" e pegar a cenoura bem atrás do ombro dele?

## Parte 1: clipe real (4,2 s)
Trecho **0,0 s → 4,2 s** do clipe original, com o áudio original intacto: menino apontando animado ("see the donkey"), correndo para a baia, o burro abrindo o bocão com o zurro gigante e o menino disparando correndo pelo corredor até a saída com o início da risada.
*(Alternativa: cortar em 3,8 s, bem no meio da corrida, ainda mais seco.)*

## Parte 2: versão Roblox (14,8 s · 7 planos, média 2,1 s/plano — nada apressado)
**Elenco:**
- **Brian** (sempre com sua roupa roxa com o símbolo **ES**, boné para trás e cabelo dele — nunca a roupa do menino do clipe), segurando uma **cenoura grande na mão**.
- **Burro** (cabeça/corpo expressivo, boca que abre gigante, orelhas que arrebitam e abanam).
- **Nana** ao fundo perto da saída ensolarada do celeiro (no papel da mãe que assiste à cena).

**Cenário:** corredor de celeiro de madeira (`set:barn` — vamos conferir e refinar em folha de revisão), baia com tábuas à direita, parede vermelha alta, luzinhas penduradas nas vigas, carrinho de mão escuro perto da baia, poeira dourada entrando pela saída de sol no fundo e um monte de feno perto da saída.

| # | Tempo | Plano | Ação (causa → mudança visível) | Som (100% grátis: `sfx/` + clipe + código) | Etapa |
|---|---|---|---|---|---|
| 1 | 0,0–2,2 s (2,2 s) | Médio baixo, enquadramento fiel ao 0,0 s do clipe (carrinho de mão ao lado, cerca à direita) | **Brian** (roxo ES + boné) segura uma **cenoura grande** na mão esquerda, olha para a baia e **aponta empolgado** com a direita (`bigHappy`), dando um pulinho animado; câmera faz push-in leve | Ambiente de fazenda suave + `pop_soft` + risadinha leve (`gen_child_giggle` curto) | Fiel |
| 2 | 2,2–4,4 s (2,2 s) | Aberto no corredor do celeiro (fiel ao 1,2 s do clipe; Nana lá no fundo na luz do sol) | Brian corre animado até a cerca e **estende a cenoura com as duas mãos** para a baia. O **burro** estica a cabeça por cima das tábuas, fixa os olhos na cenoura e arrebita as orelhas feliz | Passinhos rápidos (sintetizados) + `door_creak` leve + fungada animada | Fiel |
| 3 | 4,4–6,4 s (2,0 s) | **Detalhe lateral de perfil** (Brian à esq. segurando a cenoura, cabeça do burro à dir. — mostra claramente a causa!) | **Antecipação (0,7 s):** burro puxa o ar bem fundo, estufa bochechas e suga palhinhas para perto da boca. **Ação (1,3 s):** abre o bocão gigante e solta o **1º ZURRO** com anéis sonoros (`soundRings`) e rajada na cara do Brian; Brian congela em `terror`, a cenoura balança na mão e ele pula para trás | `gen_giant_inhale` → pausa seca de 0,15 s → **zurro real do clipe** (`clip_audio.wav`) + `whoosh_short` | Fiel |
| 4 | 6,4–8,4 s (2,0 s) | Médio-aberto acompanhando o corredor (fiel à fuga do clipe) | Brian dá meia-volta e **dispara correndo** de braços abertos pelo meio do corredor (ainda agarrado na cenoura!) na direção da Nana lá no fundo, olhando por cima do ombro (`fright`) | Passinhos acelerados + `whoosh_air` leve + eco do zurro | Fiel |
| 5 | 8,4–10,8 s (2,4 s) | **Geral dramático na baia + corredor** (câmera recua com o impacto) | **ESCALADA:** o burro fica empolgado demais, puxa um ar colossal (as tábuas da baia tremem, luzinhas balançam) e solta um **MEGA ZURRO SÔNICO** — anéis gigantes (`soundRings` + `shockRing`) e vento visível (`windGust` + palha) **arrebentam as tábuas da baia** (`splinters` + `woodChips`), viram o carrinho de mão e varrem o corredor inteiro! | `riser_burst` → silêncio seco 0,25 s → **MEGA ZURRO** (zurro do clipe em camadas graves + sub-bass) + `rockslide` / estalo de madeira + `whoosh_air` forte | Escalada |
| 6 | 10,8–12,6 s (1,8 s) | Médio baixo perto do fundo do corredor (Nana ao fundo assustada com as mãos no rosto) | A rajada do zurro alcança o Brian em corrida — **sopra o Brian de costas**, deslizando e caindo sentado num **monte de feno** (a cenoura pula e cai no colo dele, palha sobe no ar); logo atrás, o burro sai trotando todo feliz pelo corredor vindo até ele! | `whoosh_short` + baque fofo no feno + trote rápido de cascos (código) + `pop_b` | Escalada |
| 7 | 12,6–14,8 s (2,2 s) | **Close-up de reação do Brian**, segurado 2,2 s (leve drift lateral; nada corta a cabeça) | Brian sentado no feno, palhinhas voando, segurando a cenoura com cara de choque total olhando direto pra câmera (`hollowShock` → `surprised` + piscada). **Atrás do ombro dele**, a cabeça gigante do burro entra toda feliz no quadro, **abocanha a cenoura** com um sorrisão bobo e abana as orelhas super contente! | Mordida crocante (`gen_sushi_munch`) + um zurrinho curto e feliz (trecho do clipe) + silêncio cômico nos últimos 0,6 s | Reação final |

## Checagem contra as regras da Empire Studios + foco do teste
- **Duração:** 19,0 s total (4,2 s real + 14,8 s Roblox) — dentro de 13–20 s ✔
- **Ritmo sem pressa:** cada batida tem 1,8–2,4 s, com antecipação → impacto → consequência visíveis ✔
- **Objeto nas mãos:** cenoura acompanhada do Plano 1 ao Plano 7 (aponta → oferece → segura correndo → cai no colo → burro abocanha no close final) ✔
- **Causa e mudança visíveis:** plano lateral de perfil mostra a inspiração e a onda sonora; plano aberto mostra as tábuas quebrando e o carrinho virando; close final mostra o burro atrás do ombro ✔
- **Brian fiel:** 100% roxo com símbolo **ES**, boné para trás e cabelo dele ✔
- **Apoio das skills novas:** curvas de easing, antecipação e follow-through (`motion-design`) + boas práticas de composição/áudio/Three.js (`remotion-best-practices`); **`cinetic` não usado** ✔
- **100% grátis:** zero ElevenLabs, zero IA de imagem/vídeo; só `sfx/`, áudio do próprio clipe e síntese leve em código ✔
- **Reação final segurada 2,2 s** com `hollowShock` → `surprised` (evitando `scream` que parece sorriso) ✔

## Itens a checar / criar (só após sua aprovação; nada foi alterado no motor ainda)
1. Inspecionar `set:barn` e `effect:donkey` que já existem no motor (sem olhar outros projetos de teste!) e gerar folha de revisão para ver se já estão no nível ou se vamos adicionar detalhes/expressões/tábuas quebrando (sempre salvando backup em `projects/teste-neon/backup` antes de alterar qualquer arquivo de `src/`, ou adicionando variantes novas).
2. Prop `carrot` (cenoura grande com folhinhas verdes, presa na mão do Brian via `handOf`).
3. Monte de feno + carrinho de mão que tomba + tábuas quebrando da baia na escalada.

## Perguntas rápidas antes de começar a construir
1. **Aprova essa história da cenoura + Mega Zurro Sônico que arrebenta a baia e termina com o burro feliz abocanhando a cenoura atrás do Brian?**
2. **Clipe original com 4,2 s** (corta já perto do final da corrida com começo da risada) ou **3,8 s** (corte mais seco ainda no meio da fuga)? *(Recomendo 4,2 s para pegar a corrida completa.)*
3. Quer que o Brian tenha tamanho normal ou versão criança (`miniBrian`, sempre com roxo ES, boné e cabelo dele)? *(Recomendo `miniBrian` com o uniforme roxo ES + boné e cabelo dele, porque aumenta o contraste cômico com a cabeçorra do burro — ou tamanho normal se você preferir!)*
