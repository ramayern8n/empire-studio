# Análise do sistema Empire Studios (14/12/2026)

Baseada no que existe hoje: `Videos finais` (e a cópia no Drive), `empire-studio/projects`, `lab/lessons.md`, `docs/cost_log.md`, `docs/audio-elevenlabs.md` e o plano da série (`ideias/studio-empire-serie/PLANO.md`).

## 1. O que já foi feito

| Tipo | Quantos | Duração | Observação |
|---|---|---|---|
| Shorts (remix: clipe real + Roblox) | 25 | 15 a 24 s | rápidos: render em minutos, 0 a 200 créditos cada |
| Historinhas em pé | 3 | 1:55 a 2:08 | Aura Zero, Sopa da Vó, Troca do Cookie |
| Vídeo longo deitado | 1 | 8:13 | Studio Empire Ep. 1, 136 falas, 6 vozes, 7 Shorts cortados dele |

Números do canal (do plano de 13/12): 3,4 mi de views, quase tudo das compilações antigas. A única história longa medida teve 51 % de retenção e 1,7 mil views. **Ainda não temos número de um vídeo longo com várias vozes.**

## 2. O que está dando certo (manter)

- **Uma voz fixa para cada personagem** (`data/voices.json`) com marcas de emoção (`[screaming]`, `[whispering]`). É o nosso diferencial.
- **A linha do tempo montada a partir das falas** (`make.py` do Aura Zero e do Ep. 1): mudou uma fala, a boca, a legenda e o plano acompanham.
- **Abrir com o clímax e voltar no tempo** ("Let's go back twenty-four hours"). Pode virar a marca do canal.
- **Bloco de cerca de 65 s terminando em gancho**, que vira Short sozinho.
- **O sistema de lições** (`lab/lessons.md`): cada vídeo deixa o próximo melhor.
- **Render rápido de verdade:** o Aura Zero (3.816 quadros) renderizou em uns 7 min. Um filme de 9 min deve levar uns 30 min, não uma noite (corrigindo a minha estimativa anterior).

## 3. O que melhorar, por ordem de ganho

| # | Melhoria | Por quê | Custo |
|---|---|---|---|
| 1 | **Trilha por cena** (ver seção 4) | é o que você mais sentiu falta; muda o clima na hora da ação | créditos de música |
| 2 | **Capa (thumbnail) feita no motor** | vídeo longo vive de capa + título. Hoje não existe nenhum passo de capa no `save_final.py` | baixo: um quadro renderizado + texto |
| 3 | **Kit de vídeo longo reaproveitável** | o `make.py` do Ep. 1 tem 124 KB feitos para ele. Juntar as partes comuns (tipos de plano: por cima do ombro, dois juntos, close, reação; câmera; falas → tempo) num módulo só. Filme novo = roteiro + lista de cenas | médio, uma vez só. É o que mais economiza o seu plano depois |
| 4 | **Um formato padrão de roteiro** | você vai passar roteiros entre Gemini, Claude e este chat. O `swapped-bodies-roteiro.md` desta pasta serve de modelo: blocos, ação, falas com voz e emoção, trilha, cenários novos | zero |
| 5 | **Medir o público, não só o nosso placar** | depois de postar, anotar a retenção aos 30 s, a duração média e onde a curva cai, em `lab/` | zero |
| 6 | **Elenco que cresce e volta** | quem assiste se apega a personagem. Kyle, Josh, Nana e Bert devem aparecer em várias histórias, cada um com o seu jeito | já existe |
| 7 | **Um chat por vídeo e `git pull` antes** | com Claude e Gemini mexendo no mesmo estúdio, dois chats podem gravar por cima do `lessons.md`, do `voices.json` ou do `cast.json`. Regra: um vídeo, um chat; os outros só leem e revisam | zero |

## 4. Música: como eu faria o sistema

Regra do dono (14/12): **reaproveitar sempre que der** (música, sons, falas de reação), e criar novo só quando faltar.

Hoje existem só 4 músicas diferentes (`action` 30 s, `suspense` 10 s, `piano` 14 s e `happy` 8 s, da Sopa, copiadas no Cookie e usadas no Ep. 1), 105 sons em `sfx/` e 4 reações de voz em `sfx/voz/`.

1. **Biblioteca de músicas do estúdio** em `empire-studio/music/`, igual à de sons: cada faixa com clima, andamento, duração e o pedido usado, num `music/usage.md`. **Antes de gerar, procurar ali.** Cada música nova entra na biblioteca e passa a ser reusada nos próximos filmes.
2. **Gerar só o clima que falta**, no tamanho certo, de preferência faixas de 30 a 45 s que emendem bem em loop. Com umas 10 a 12 faixas (mistério, bagunça engraçada, ação, tristeza, emoção que cresce, final feliz, terror leve, épico), quase todo filme sai sem gastar com música.
3. **A troca acontece no momento:** quando começa a ação, a música corta numa batida (whoosh ou hit) ou faz crossfade de meio segundo. O `mix.py` do Ep. 1 já coloca música por cena com fade; falta o crossfade entre duas faixas e o "hit" na troca.
4. **Silêncio de propósito:** antes de uma piada, de uma revelação ou de uma fala triste, a música some. O silêncio faz o momento bater mais forte.
5. **Volume:** uns 12 dB abaixo da voz, baixando mais quando alguém fala (o `mix.py` já faz isso).
6. **Vale testar:** o ElevenLabs Music aceita um plano com seções. Dá para pedir uma faixa só com "30 s de mistério → 20 s de ação → 15 s de calma" no tempo das cenas, em vez de 3 faixas soltas.

> Regra atual (13/12): "música só nas cenas que pedem, nunca do começo ao fim". A sua ideia nova (trocar a música quando entra a ação) cabe nela, só que com mais trocas. Proposta: **música em uns 60 a 70 % do filme, mudando com o clima, e silêncio nos momentos-chave.** Se você concordar, atualizo a regra no `docs/audio-elevenlabs.md`.

## 5. Créditos do ElevenLabs por filme de 8 a 9 min (estimativa)

| Item | Créditos |
|---|---|
| Vozes (cerca de 120 falas, contando as marcas de emoção) | 2.500 a 3.500 |
| Música: só os climas que faltam (no primeiro filme, uns 3 de 40 s) | cerca de 900; depois tende a zero |
| Sons: biblioteca primeiro; gerar só o que faltar | 0 a 200 |
| **Total do primeiro filme** | **cerca de 3.500 a 4.500** |

Com uns 30 mil créditos por mês (divididos com os jogos), dá para fazer **de 4 a 5 filmes por mês**. Conforme a biblioteca de música e de reações cresce, cada filme fica mais barato: no fim, quase só a voz custa.

## 6. O que deve dar certo e o que não

| Aposta | Veredito | Por quê |
|---|---|---|
| Filme longo original com várias vozes | ✅ apostar | quase ninguém faz, conta para a monetização, você gosta |
| Shorts como "Parte 1, 2, 3" do filme | ✅ | levam público ao longo, custam pouco (já cortamos do Ep. 1) |
| Remix (clipe + Roblox) | ✅ como alcance | rápido e barato. O risco é o clipe de outra pessoa: manter curto |
| Série com o mesmo elenco | ✅ | o público volta pelo personagem |
| Historinha em pé de 2 min | ⚠️ testar mais | um só número (1,7 mil views). Fazer mais 2 ou 3 antes de decidir |
| Medo | ⚠️ com cuidado | funciona muito, mas sem sangue e sem susto pesado: o público é criança |
| 2 postagens por dia | ⚠️ | só remix aguenta esse ritmo. Filme: 1 por semana é realista |
| Compilação de clipes dos outros | ❌ | pode tirar a monetização do canal todo (já decidido parar) |
| Narrador único com voz fina de IA | ❌ | é o que todo mundo faz |
| Música de 8 s em loop no filme todo | ❌ | cansa, e você já não gostou |
| Copiar o "In this world..." igual | ❌ | saturado; usar só a ideia (regras estranhas) dentro de uma história nossa |

## 7. Uma decisão a tomar: "conteúdo para crianças"

No YouTube, quem decide se o vídeo é "feito para crianças" é o canal, pelo conteúdo (personagens de bloquinho, tema infantil). Marcado assim, o vídeo perde comentários e paga menos com anúncios; marcado errado, o canal pode ser punido. Vale ler a regra (https://support.google.com/youtube/answer/9528076) e decidir antes do primeiro filme. Histórias com tema de 10 a 15 anos (escola, amizade, rival, mistério) ficam num meio-termo mais seguro do que histórias de bebê.
