# Roteiro da gag: "FIIIYAAA" (piloto Funny Remix) · RASCUNHO PARA APROVAÇÃO

**Título provisório:** "The baby wanted MORE fire 🔥😂"
**Duração total:** ~16,5 s = original 4,0 s + versão Roblox 12,5 s (hits: mediana 15,7 s)
**Formato:** 720×1280, corte seco do original para a versão Roblox, sem narração e sem texto na parte Roblox.

## Premissa do clipe, levada ao pé da letra
O clipe é "um show de fogo tão grande que deixa o bebê de olhos arregalados e encantado". A escalada pergunta: **e se o fogo fosse grande demais para o restaurante?** O fogo fura o teto, todos ficam chamuscados e horrorizados, e o Brian (no papel do bebê) continua encantado.
Uma única escalada: o fogo cresce. Sem piadas genéricas.

## Parte 1: original (4,0 s)
Trecho **1,1 s → 5,1 s** do clipe real, com o som original: esguicho, ignição, bola de fogo, whip pan e os primeiros olhos arregalados do bebê. O corte seco acontece nos olhos enormes (o público reconhece e já quer ver a reação).
(Alternativa: 1,1 s → 6,6 s, 5,5 s, se você preferir mostrar o bebê abrindo a boca. Passa um pouco do limite de 3-5 s das regras.)

## Parte 2: versão Roblox (12,5 s, 7 planos)
Elenco: **Brian** no papel do bebê (com babador, cadeirão baixo ao lado da **Nana**, que faz a mulher de óculos), **cozinheiro** (novo) fazendo o papel do chef. Cenário: restaurante hibachi com paredes roxas, chapa de aço, frasco de shoyu vermelho em primeiro plano, luz de interior quente.

| # | Tempo | Plano | Ação | Som | Etapa |
|---|---|---|---|---|---|
| 1 | 0,0-2,0 | Geral baixo, enquadramento igual ao original (frasco de shoyu e pratos em primeiro plano, chapa, cozinheiro à esquerda) | Cozinheiro esguicha líquido na chapa | Ambiente de restaurante, esguicho, chiado | Fiel |
| 2 | 2,0-3,5 | Detalhe: bico do frasco e isqueiro | Chama pequena acende na ponta ("pop") | Pop curto + "fwoosh" pequeno | Fiel |
| 3 | 3,5-5,0 | Médio, câmera sobe seguindo o fogo | Bola de fogo do tamanho do original sobe até a coifa; rostos dos clientes iluminados de laranja | Rugido do fogo em crescendo | Fiel |
| 4 | 5,0-6,5 | Whip pan para o Brian de babador; Nana de óculos ao lado, boca aberta | Brian: olhos enormes (`amazed`), balança os bracinhos de alegria | Whoosh de câmera + "uuuh" da plateia | Fiel |
| 5 | 6,5-9,0 | Geral, a câmera recua e sobe | **ESCALADA:** o cozinheiro aperta o frasco de novo e o fogo vira uma coluna que **fura o teto**; telhas e a coifa voam, entra céu azul pelo buraco; todos os outros clientes chamuscados e correndo | Rugido enorme, estrondo do teto, silêncio de 0,3 s, chuva de brasas | Escalada |
| 6 | 9,0-10,5 | Detalhe: cozinheiro com o chapéu de chef sumido, cabelo fumegando, frasco vazio na mão; brasas caem como neve | Cozinheiro olha o frasco, depois o buraco (`hollowShock`) | Crepitar, um "plink" de metal caindo | Escalada |
| 7 | 10,5-12,5 | **Close de reação do Brian**, segurado 2,0 s | Rosto preto de fuligem, sobrancelha sumiu, fiapo de fumaça sai do cabelo; boca abre devagar em `amazed` e vira `laugh` encantado, igual à cara do bebê; Nana ao fundo em `hollowShock` | Crepitar baixo e um "ooooh" fino de bebê | Reação final |

## Como a regra de fidelidade é cumprida
Planos 1-4 repetem a sequência do original na mesma ordem (esguicho, ignição, bola de fogo, whip pan para quem assiste). Só a partir do plano 5 a versão Roblox passa do que o clipe mostra.

## Checagem contra as regras da análise
- Total 13-20 s: 16,5 s ✔ · original 3-5 s: 4,0 s ✔ · Roblox 10-15 s: 12,5 s ✔
- Piada entendida em 1-2 s ✔ · planos ~2 s (média 1,8 s), com geral, detalhe (plano 2 e 6), câmera em movimento (3, 4, 5) ✔
- UMA escalada, nascida da premissa (fogo grande demais) ✔
- Termina em close de reação segurado 2,0 s, nunca em tela vazia ✔
- Brian protagonista, expressão forte e variada (`amazed` → `laugh`), personagem de apoio recorrente (Nana) ✔
- Animais: não há. Esta gag não pede animal; a regra "animais em 6 de 10 hits" fica como lacuna da biblioteca, não deste piloto.

## Itens novos que o motor precisaria (só após sua aprovação; nada foi construído)
Todos conferidos com `registry.ts search`: nenhum existe.
1. Set `hibachi` (restaurante, chapa, paredes roxas, coifa, teto que quebra)
2. Personagem `chef` (cozinheiro com chapéu; pode partir do `baker`)
3. Props: `squeezeBottle`, `soySauceBottle`, `bib` (babador), `lighter`
4. Efeito: `flame` / `fireballs` em escala de coluna até o teto + `ceilingDebris` (telhas voando)
5. Aparência `sooted` (rosto de fuligem, sobrancelha sumida) em Brian e cozinheiro
6. Movimento de câmera whip pan (verificar se o motor já tem)
7. Sons: whoosh grande, desabamento de teto, "ooooh" de bebê (existe só `fire`)

## Perguntas para você
1. **Brian de babador** no papel do bebê, ou prefere criar um personagem bebê? (Recomendo o babador: é mais barato e o Brian continua protagonista.)
2. **Original com 4,0 s** (corte nos olhos arregalados) ou 5,5 s (mostra a boca abrindo)?
3. A escalada "o fogo fura o teto" funciona, ou prefere outra que nasça do mesmo clipe (por exemplo, o bebê "cospe fogo" depois de se encantar)?
