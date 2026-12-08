# Piloto Funny Remix: análise do clipe "FIIIIYAAAA" (AFV, hibachi + bebê)

Arquivo: `Downloads/FIIIIIIIIYAAAA 🔥 #afv #funny #shorts.webm` · VP9 1080×1920, ~30 fps, 8,88 s, áudio opus estéreo 48 kHz · marca "AFV!" no canto superior direito.
Folha de contato a 4 fps: `contact_sheet_4fps.png` (cada quadro = 0,25 s, leitura da esquerda para a direita, de cima para baixo).

## Premissa (1 frase)
Um cozinheiro de hibachi esguicha líquido e faz um show de fogo; um bebê no colo da mãe/avó fica de olhos arregalados e termina com a boca aberta, **maravilhado**, enquanto a mulher de óculos ao lado está chocada.
A piada se entende em ~1,5 s (cozinheiro + garrafa + chama).

## Tabela de momentos (tempo no original)
| t (s) | O que acontece | Câmera | Movimento (0-100) | Som |
|---|---|---|---|---|
| 0,0-1,2 | Cozinheiro (esq.) com frasco, esguicha na chapa. Chapa de aço, frasco de shoyu vermelho em primeiro plano, pratos | Fixa, baixa, mão na mesa | 33-40 (mão/câmera tremendo) | Ambiente de restaurante, -21 dB |
| 1,25 | **Ignição**: pequena chama na ponta do frasco | Fixa | 15-19 | Pequeno "pop" em 1,6 s (pico -17,6 dB) |
| 1,5-2,3 | Chama cresce na chapa | Leve inclinação | 15-22 | Ambiente -20 dB |
| 2,3-3,7 | **Bola de fogo** sobe até o teto, cobre o frame da esquerda, iluminação laranja | Câmera sobe um pouco | 23-32 | Rugido do fogo sobe de -20 para -11 dB (pico em 3,65 s) |
| 3,7-4,0 | Fogo baixa, cozinheiro sai de quadro | Fixa | ~23 | Queda para -21 dB em 3,9 s |
| **4,0-4,6** | **Whip pan** (chicote de câmera) para o bebê. Não há corte: borrão contínuo | Pan rápido | **48-51 (pico do clipe)** | Segundo pico -11 dB em 4,0 s (gente "uuuh") |
| 4,6-5,5 | Bebê olhando para o fogo, olhos enormes, boca fechada; mulher de óculos ao fundo | Estável na altura do bebê | 19-26 | Murmúrio da plateia -23 a -24 dB |
| 5,5-7,0 | Bebê abre a boca, começa o "ooooh"; mulher de óculos de boca aberta, chocada | Estável | 20-25 | Picos de voz em 5,7, 5,85, 6,4, 6,75 (-14 dB) |
| 7,0-8,9 | **Reação final**: bebê de boca aberta, sorriso/encantado, a mulher olha para ele | Aproxima levemente | 18-42 (mãe move o bebê em 7,0) | Voz do bebê em 7,1, 7,5, 7,9 (-14 a -17 dB), depois ambiente caindo para -33 dB |

Cortes: nenhum corte duro detectado (limiar 0,25). O clipe é uma tomada contínua com um whip pan em 4,0-4,6 s.

## Curva de movimento (diferença entre quadros, máximo a cada 0,5 s)
```
0.0 ################################   (mão)
0.5 ########################################
1.0 ###################
1.5 ###############        <- ignição
2.0 #####################
2.5 ###############################   <- bola de fogo
3.0 ############################
3.5 ######################
4.0 ################################################### <- whip pan (pico)
4.5 ###############################################
5.0 ##################
5.5 ########################    <- bebê, estável
6.0 ###################
6.5 ########################
7.0 ##########################################  <- mãe mexe o bebê
7.5 #####################
8.0 ###############################
8.5 ##################
```

## Áudio (só níveis e picos; não consigo ouvir o conteúdo)
- Base: ambiente de restaurante, -21 a -24 dB RMS, constante.
- Rugido do fogo: rampa de 2,3 s a 3,7 s (+9 dB), é o "FIIIYAAA" do título.
- Dois picos fortes sincronizados com o fogo e com o whip pan (3,65 s e 4,0 s).
- Vozes agudas do bebê a cada ~0,4 s entre 5,7 s e 7,9 s; queda para -33 dB nos últimos 0,8 s.
- Para o Short: manter o som real do original; na parte Roblox, usar efeitos sincronizados (existe `sound:fire`; faltam "whoosh" grande, desabamento, grito de bebê).

## O que o motor já tem e o que falta (para o roteiro abaixo)
Já existe no registro: personagens `brian`, `nana`; efeitos `flame` e `fireballs`; `sound:fire`; look `FIRE_WARM`; expressões `amazed`, `hollowShock`, `laugh`, `surprised`; set `kitchen` (mas não é restaurante).
Não existe (busca no registro sem resultado): cozinheiro, chapa/hibachi, restaurante, bebê, frasco, babador, cenário de teto que quebra, rosto chamuscado.
