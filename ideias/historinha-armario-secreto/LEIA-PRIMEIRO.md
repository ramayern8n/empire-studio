# LEIA PRIMEIRO: instruções para o chat que vai produzir a historinha

Você vai produzir a próxima **historinha vertical (9:16, ~2 min 20 s a 2 min 45 s)** da **Empire Studios**:
**"My Secret Closet Upgraded Every Time Kyle Bullied Me"**.

O dono quer **qualidade acima de tudo**, sem nada bugado, e deixou bem claro qual é a prioridade número 1:
> **O gancho nos primeiros 5 segundos tem que chamar muita atenção e ficar impecável.**

Pasta do projeto: `C:\Users\Administrador\Desktop\Empire studio videos` (o estúdio é `empire-studio/`).

## 1. Leia nesta ordem antes de fazer qualquer coisa

| # | Arquivo | Para quê |
|---|---|---|
| 1 | `ideias/historinha-armario-secreto/roteiro.md` | **o roteiro completo** (37 falas, gancho, progressão de níveis, música, cenários, custo) |
| 2 | `ideias/historias-longas/analise-do-sistema.md` | regras de qualidade, música trocando por clima e reaproveitamento |
| 3 | `AGENTS.md` e `CLAUDE.md` (raiz) | regras da pasta, `save_final.py`, Drive e textos das redes |
| 4 | `C:\Users\Administrador\.agents\skills\empire-studios-story-video\SKILL.md` | processo de produção (etapas, comandos e aprovações) |
| 5 | `empire-studio/lab/lessons.md` | **lições de todos os vídeos anteriores (valem mais que a skill quando discordam)** |
| 6 | `empire-studio/docs/audio-elevenlabs.md` | vozes, sons, música, reaproveitamento e créditos |
| 7 | `empire-studio/docs/refinement-loop.md` | ciclo de refinamento de todo cenário/objeto novo |
| 8 | `empire-studio/projects/grandma-soup/` e `empire-studio/projects/cookie-trade/` | **modelos diretos** de historinha vertical de ~2 min (`make.py`, `mix.py`, `voices.py`, `roteiro.md`) |

## 2. Etapas (pare e espere o "ok" do dono em cada ✋)

1. **Revisar o roteiro (com foco total no gancho!)** ✋:
   - Leia o roteiro com olho bem crítico.
   - Veja se os **primeiros 5 segundos** estão absurdos de bons (visual + ritmo + corte) e se a história inteira se conecta bem e mantém retenção até o fim.
   - Proponha melhorias numa lista curta com o porquê. Só mude depois do ok do dono.
2. **Vozes** ✋:
   - **Nenhuma voz nova é obrigatória:** Brian (Geno), Kyle (Charlie), Josh (Matt Marlow) e Nana (Carol) já estão em `data/voices.json` com `approved: true`.
   - Orce todas as falas com `estimate_only: true` (contando as `[tags]` de emoção!), diga o custo exato ao dono e espere o "sim". Gere **1 versão** por fala.
3. **Cenários, props e efeitos novos** ✋:
   - Procure no registro antes de criar qualquer coisa: `npx tsx scripts/registry.ts search <palavra>`.
   - Reaproveite ao máximo o que já existe (`school`, mansão/piscina do `cookie`, `aerialKingdoms` para o Level 999,999 da Nana, `livingRoom`).
   - Passe cada item novo pelo **ciclo de refinamento** (folha de revisão, olhar você mesmo, mostrar ao dono, "bom ou refina?", repetir até aprovar):
     - a porta do armário com placa brilhante `LEVEL X` (tem que ler fácil na tela vertical!);
     - os 3 interiores novos (`LEVEL 0` vassouras, `LEVEL 1` quarto aconchegante, `LEVEL 10` fliperama neon) + a versão roxa-dourada da cobertura `LEVEL 999`;
     - a **barreira invisível roxa** (translúcida, brilho bonito na batida, sem mancha escura!).
4. **Linha do tempo a partir das falas + storyboard + quadros de ação** ✋:
   - Monte o projeto em `empire-studio/projects/secret-closet/` dirigindo a linha do tempo a partir da duração real das falas (como em `aura-zero/make.py` e `grandma-soup/make.py`).
   - Mostre o storyboard e também quadros de 15 % e 85 % dos planos com movimento/ação importante (principalmente o chute da porta, o *BONK* na barreira, as evoluções de nível, o derreter da barreira e o reino da Nana).
5. **Mixagem de áudio (música + sons)** ✋:
   - Reaproveite primeiro as 4 músicas de `projects/grandma-soup/audio/music/` (`action`, `suspense`, `piano`, `happy`) e os 105 sons em `sfx/`.
   - Só gere algum som no ElevenLabs se faltar algo essencial (como o *BONK* elétrico da barreira), sempre orçando antes e guardando em `sfx/gen_*.wav` + `sfx/usage.md`.
   - Diga ao dono onde está cada música e som e peça para ele ouvir.
6. **Render vertical (9:16)**, verificação completa (seção 4) e entrega para aprovação.
7. **Depois do "aprovado"**: salvar via `python empire-studio/scripts/save_final.py <video.mp4> "My Secret Closet Upgraded Every Time Kyle Bullied Me" --social textos.json` (vai automático para `Historinhas` com o próximo número e envia pro Drive). Atualizar `lab/lessons.md`, `docs/cost_log.md` e registro.

## 3. Qualidade da imagem, animação e conexão das cenas (não deixar bugar!)

**O gancho (0:00 – 0:08) merece atenção dobrada:**
- Corte seco e claro: portinha velha fechada com `LEVEL 999` → Kyle chuta → clarão dourado joga o boné dele pra trás → câmera mostra o contraste absurdo da cobertura roxa-dourada com piscina dentro da portinha → Kyle corre e bate de cara na barreira roxa (com impacto visual claro, faísca/ondulação no ponto exato do rosto dele!) e escorrega pro chão.
- Tudo legível em tela de celular (9:16), rosto sempre nos 45 % de cima, legenda nunca em cima de rosto nem da placa `LEVEL`.

**Animação viva e causa na tela (regras do dono):**
- Rosto nunca congelado: boca mexe na fala (`talk`), todos piscam, expressão troca na palavra certa, olhos olham para o objeto/pessoa (`look`).
- Quem anda ou corre percorre o chão de verdade (`to`/`path`) com câmera acompanhando.
- Toda ação tem a causa clara na tela: a cadeira travando a porta, o esfregão varrendo, o refrigerante caindo no tênis, o chaveiro caindo do bolso do Kyle, a mão do Brian atravessando a barreira para convidar o Kyle.
- Para cair ou sentar no chão (Kyle depois do *BONK*), use `sitFloor`/`slipFall` (nunca `sitLookUp` sozinho).
- Nada de dois personagens de lado com móvel no meio: use over-the-shoulder, close e plano de frente.
- Multidão no corredor com rosto, humor certo e movimento.

**Bugs antigos proibidos:**
- Luz atrás dos personagens escurece rostos → luz principal sempre na frente.
- Brilhos, placas holográficas e a **barreira roxa** deixam mancha escura com oclusão de ambiente (`ao`) → use transparência com `depthWrite: false` (e teste numa folha antes!).
- Texto preso na cabeça sai da tela quando a câmera mexe → fixe a placa na porta e o selo de nível numa posição segura da tela.
- Personagem atravessando porta, parede, barreira ou móvel → confira quadros de 15 %, 50 % e 85 % de toda ação!
- Algo mudando na tela a cada 1 a 3 s (push-in de câmera, gesto, multidão, brilho) sem deixar a cena confusa.

## 4. Áudio e conexão das trocas de música

- **Reaproveitar sempre** (regra do dono): músicas existentes + 105 sons em `sfx/` + reações em `sfx/voz/`.
- **Música conectada à cena:** troca certinho quando muda o clima (`action` no gancho e na correria do Kyle, `suspense` na desconfiança, `piano` na confissão do Kyle, `happy` na casa da Nana), com **crossfade suave** ou corte numa batida (`whoosh`/`bell_pop`) e **silêncio de propósito (🔇)** antes do primeiro DING, no *BONK* e antes da fala emotiva do Kyle.
- Música ~12 dB abaixo da voz, abaixando mais durante a fala. Vozes niveladas entre si, sem sobreposição acidental, sem clique em cortes, volume final em ~-14 LUFS.
- Ffmpeg do sistema (9.1) trava em AAC com silêncio longo: use o binário do `imageio_ffmpeg`. Em `mix.py`, use soma acumulada em vez de `np.convolve` na trilha inteira.

## 5. Verificação obrigatória antes de entregar

- Rodar `glitch_check.py` no MP4 final e conferir qualquer quadro suspeito renderizando ele sozinho.
- Conferir quadro a quadro as cenas críticas:
  1. Gancho (chute + abertura pra cobertura + *BONK* na barreira).
  2. As 4 evoluções (`LEVEL 0 → 1 → 10 → 999`) — o número da placa tem que bater com a fala e nunca ficar trocado!
  3. Barreira derretendo no convite + pizza aparecendo.
  4. Porta da Nana abrindo para o `LEVEL 999,999` (reino no céu) + *BONK* final do Kyle.
- Só afirmar que algo ficou bom depois de ver no arquivo renderizado ou número de script.

## 6. Regras do dono

- **Responda sempre em português simples e direto.** Textos do vídeo em inglês.
- **ElevenLabs:** veja saldo (`account_get_usage`), orce com `estimate_only`, espere "sim", 1 versão por geração, nunca compre créditos nem crie chave de API.
- Pergunte antes de baixar qualquer coisa ou renderizar o vídeo completo.
- Nunca dê um cenário/objeto novo por pronto sem aprovação do dono na folha de revisão.
- Comece com `git pull` em `empire-studio` (outro chat pode ter atualizado algo); não sobrescreva `voices.json`, `cast.json` ou `lessons.md` sem ler antes.
- Não mexa no Drive nem edite `titulos para postar.txt` à mão (só via `save_final.py` depois da aprovação).
- Anote em `docs/cost_log.md` e `lab/lessons.md`.
