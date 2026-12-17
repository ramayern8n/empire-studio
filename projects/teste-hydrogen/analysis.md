# Análise do clipe: "Donkey Excited" (`teste-hydrogen`)

Arquivo: `C:\Users\Administrador\.gemini\antigravity\brain\09e24855-b154-4725-8dce-7ad0eb082862\.user_uploaded\media_1797278739882_69797e51.mp4` · 576×1024 (9:16 vertical), 4,67 s, tomada contínua (sem cortes de cena detectados).
Folha de contato a 4 fps: `contact_sheet_4fps.png` (19 quadros, cada quadro = 0,25 s, leitura da esquerda para a direita, de cima para baixo).
Texto na tela do clipe original: *"My son was excited to meet the donkey until the donkey was excited to meet him"* + sticker de coração desfocado no canto superior direito.

> **Transparência sobre análise de vídeo e áudio:** Não assisti ao vídeo em reprodução contínua e **não ouvi o áudio**. Analisei apenas os quadros extraídos (6 amostras do leitor de mídia + os 19 quadros da folha de contato a 4 fps) e a tabela numérica de níveis RMS por 0,25 s gerada pelo `remix_analyze.py`. Portanto, os eventos sonoros abaixo descrevem apenas variação de volume (dB RMS), não palavras ou timbres ouvidos diretamente.

## Premissa (1 frase)
Uma criança aponta animada para conhecer um burro na baia de um celeiro, mas recua apavorada e sai correndo pelo corredor assim que o burro se debruça na cerca e abre a boca bem perto dela.
A piada se entende em ~1,25–1,50 s (criança animada → burro aparece por cima da cerca abrindo a boca → criança foge correndo). O clipe tem 4,67 s (dentro do limite ≤ 10 s).

## Tabela de momentos (tempo no original)
| t (s) | O que acontece (visto nos quadros) | Câmera | Movimento (0-100) | Som (nível RMS, não ouvido) |
|---|---|---|---|---|
| 0,00–0,75 | Menino pequeno (camiseta bege, bermuda escura, tênis cinza) em plano médio próximo aponta com a mão direita para a direita, em frente a um carrinho de mão escuro e parede de celeiro vermelha; olha rápido para a câmera em 0,25 s e volta a olhar para a direita em 0,50–0,75 s | Próxima, leve movimento | 15,8–23,4 (pico em 0,5 s) | -23,6 dB → -26,0 dB → pico local -18,9 dB em 0,50 s |
| 1,00 | **Revelação:** câmera afasta/abre para o corredor amplo do celeiro (vigas de madeira no teto, luzes vermelhas penduradas, saída ensolarada com árvores e pessoas ao fundo). O burro cinza-marrom se debruça sobre as tábuas da baia à direita; o menino olha para cima perto do carrinho de mão | Abertura rápida (zoom out / recuo) | 22,8 | -19,8 dB |
| 1,25–1,50 | O burro abre a boca bem grande debruçado sobre a cerca; o menino recua encolhido, vira o corpo para longe da baia e começa a correr | Estável, enquadrando o corredor | 22,8 → 6,7 | **Pico do clipe:** -17,9 dB (1,25 s) e **-17,6 dB** (1,50 s) |
| 1,75–3,00 | O menino dispara correndo pelo meio do corredor em direção ao fundo ensolarado e aos adultos lá atrás; o burro continua debruçado na cerca com a boca aberta | Fixa no corredor (sombra de quem filma aparece no chão) | 6,7–11,4 | Sustentado entre -21,7 dB e -26,5 dB (mantém -24,6 dB até 3,00 s) |
| 3,25–4,67 | O menino chega perto da saída e do adulto de preto ao fundo; o burro recolhe a cabeça para dentro da baia (às 4,50 s só se vê a parte de cima da cabeça/orelhas atrás da cerca) | Fixa | 7,2–11,4 | Cai de -29,6 dB (3,25 s) para **-38,8 dB** (4,50 s) |

Cortes: nenhum corte duro detectado (tomada contínua).

## O que o motor já tem e o que falta (busca em `docs/registry.md` / `registry.ts`)
- **Já existe:**
  - `brian` (e variante de escala `characterVariant:miniBrian` — mantendo roupa roxa ES, boné para trás e cabelo castanho), `nana`, `josh` (para as pessoas no fundo do celeiro).
  - Expressões: `amazed`, `bigHappy`, `terror`, `hollowShock`, `surprised`, `laugh`.
  - Efeitos reutilizáveis: `soundRings` (ondas sonoras visíveis para o zurro), `splinters` (estilhaços quando a porteira quebrar), `props` (caixas/objetos extras).
  - Sons em `sfx/` (sem ElevenLabs): `sfx/voz/brian_mmm-aaah-hot.wav`, `sfx/gen_giant_inhale.wav`, `sfx/gen_shock_sting.wav`, `sfx/whoosh_air.wav`, `sfx/whoosh_quick.wav`, `sfx/riser.wav`, `sfx/riser_fear.wav`, `sfx/rockslide.wav`, `sfx/explosion.wav`, `sfx/crowd_panic.wav`, `sfx/pop_b.wav` — além de podermos extrair/usar áudio do próprio clipe original e sintetizar em Python (`numpy`).
- **Não existe (precisa criar após aprovação):**
  - Set `barn` (corredor de celeiro com vigas de madeira, baia com tábuas/porteira parametrizável aberta ou quebrada, parede vermelha texturizada, luzes penduradas, carrinho de mão, saída ensolarada com árvores).
  - Animal/efeito `donkey` (burro estilizado em malha suave/articulada com cabeça, orelhas grandes expressivas, focinho, boca que abre largo, corpo e pernas para poder sair da baia e correr).
  - Prop `carrot` (cenoura na mão do Mini Brian, presa via `handOf` / soquete de mão).
  - Poses/clips se necessário (apontar + segurar cenoura, recuo e corrida olhando para trás).
