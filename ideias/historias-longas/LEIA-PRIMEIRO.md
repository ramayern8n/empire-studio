# LEIA PRIMEIRO: instruções para o chat que vai produzir o filme

Você vai produzir o próximo filme longo da **Empire Studios**: *"I Swapped Bodies With the Richest Kid in Town"*. O dono quer **qualidade acima de tudo**: cenários bonitos, animação viva, áudio limpo e uma história que prenda. Nada pode sair com bug. Leia este arquivo inteiro antes de qualquer coisa.

Pasta do projeto: `C:\Users\Administrador\Desktop\Empire studio videos` (o estúdio é `empire-studio/`).

## 1. Leia nesta ordem

| # | Arquivo | Para quê |
|---|---|---|
| 1 | `ideias/historias-longas/swapped-bodies-roteiro.md` | **o roteiro**: 8 blocos, 108 falas, plano de música, lista do que construir, capa, custo |
| 2 | `ideias/historias-longas/analise-do-sistema.md` | o que funciona, o que melhorar, regras de música e reaproveitamento |
| 3 | `AGENTS.md` e `CLAUDE.md` (raiz) | regras da pasta, `save_final.py`, Drive, textos das redes |
| 4 | `C:\Users\Administrador\.agents\skills\empire-studios-story-video\SKILL.md` | o processo de produção completo (etapas, comandos, aprovações) |
| 5 | `empire-studio/lab/lessons.md` | **lições de todos os vídeos anteriores. Valem mais que a skill quando as duas discordam** |
| 6 | `empire-studio/docs/audio-elevenlabs.md` | vozes, sons, música, créditos (regras do dono) |
| 7 | `empire-studio/docs/refinement-loop.md` | ciclo de refinamento de todo item novo |
| 8 | `empire-studio/projects/studio-empire-ep1/` | **o modelo a seguir**: o filme longo que o dono mais gostou (`script.py`, `make.py`, `mix.py`, `cues_*.json`, `short1..7.json`) |
| 9 | `empire-studio/projects/aura-zero/make.py` | linha do tempo montada a partir das falas |

## 2. Etapas (pare e espere o "ok" do dono em cada ✋)

1. **Revisar o roteiro** ✋: leia com olhos críticos. Ritmo (nenhum bloco acima de 75 s), clareza sem som, piadas, emoção, ganchos. Proponha melhorias numa lista curta, cada uma com o porquê. Só mude depois do ok.
2. **Vozes novas** ✋: Tanner, Madame Mirella e o mordomo Higgins. Proponha 2 ou 3 vozes do ElevenLabs para cada um e grave as escolhidas em `data/voices.json` com `approved: true` só depois da escolha. O pai do Kyle reusa a voz do jurado (Zach).
3. **Construir o que falta** ✋, cada item no ciclo de refinamento (folha de revisão, olhar você mesmo, mostrar, "bom ou refina?", repetir):
   - mansão do Kyle (quarto dourado, cozinha enorme, sala de jantar de 20 cadeiras, jardim da festa com portão): o item mais importante, tem que ficar rico e bonito;
   - cabine da Madame Mirella (vidro, senhora mecânica, bola de cristal, olhos que acendem);
   - Tanner (sem roxo, sem jaqueta vermelha); mordomo e segurança restilizados; mini-Kyle de 6 anos;
   - quartinho do Brian; bolo de 7 andares; urso gigante; foto antiga; telas de celular;
   - **brilho nos olhos** (roxo = alma do Brian, vermelho = alma do Kyle).
   Antes de criar, procure o que já existe: `npx tsx scripts/registry.ts search <palavra>`.
4. **Gerar as falas** ✋: orçamento com `estimate_only` (conte as marcas de emoção, elas são cobradas), 1 versão por fala, depois do "sim".
5. **Linha do tempo a partir das falas, storyboard e quadros do meio dos planos** ✋: veja a seção 3.
6. **Som e música** ✋: reaproveite primeiro (seção 4). Gere só as 3 faixas novas do roteiro, depois do "sim".
7. **Render deitado (16:9)**, verificação completa (seção 5) e entrega ao dono.
8. **8 Shorts em pé** (um por bloco, cortados no gancho), renderizados com câmera vertical própria, como no Ep. 1.
9. **Capa**: um quadro renderizado no motor (o corpo do Kyle com olhos roxos no espelho, o reflexo do Brian, texto "WRONG BODY").
10. **Depois da aprovação**: `save_final.py` com `textos.json`; atualizar `lab/lessons.md`, `docs/cost_log.md` e o registro; música nova em `music/` com um `music/usage.md` (crie a pasta).

## 3. Qualidade da imagem e da animação (confira tudo)

**Continuidade da troca, o ponto mais fácil de bugar.** Antes do storyboard, faça uma tabela plano a plano dizendo qual alma está em qual corpo:
- Bloco 1: abertura trocada (falas 1 e 2); feira normal (falas 5 a 17).
- Blocos 2 a 7: trocados até a fala 91. Da fala 92 em diante, normais.
- Bloco 8: normais até a fala 106; nas falas 107 e 108, Nana e Josh trocados.
- Em todo plano trocado: brilho da cor certa nos olhos, postura da alma (Kyle: queixo erguido, mão no bolso; Brian: gestos abertos) e a **voz da alma saindo da boca do corpo que está na tela**.

**Animação viva (regras do dono):**
- Rosto nunca parado: boca acompanha a fala (`talk`), todos piscam, a expressão muda na palavra certa, os olhos olham para as coisas.
- Quem anda percorre o chão de verdade (`to`/`path`), e a câmera acompanha.
- Toda ação tem a causa na tela: quem empurra o carrinho, por que o bolo cai, onde a Nana cai (o pufe).
- Para sentar no chão ou cair, use `sitFloor`/`slipFall` (o `sitLookUp` só mexe o tronco).
- Nada de dois personagens de lado com móvel no meio: use por cima do ombro, close e plano dos dois de frente com o móvel baixo.
- Multidão com rosto, humor certo e movimento. Mão perto da câmera: malha lisa (`povHand`).

**Bugs que já apareceram (não repetir):**
- Luz de fundo (pôr do sol) escurece os rostos: luz principal sempre na frente.
- Brilhos e estrelas deixam manchas escuras (oclusão de ambiente): transparentes, com `depthWrite` desligado.
- Texto preso na cabeça sai da tela quando a câmera vira: fixe num ponto.
- Noite escura demais: suba a exposição e ponha lua, janelas acesas e um ponto de luz no quadro.
- Um cenário só por tempo demais: cada cenário em no máximo 1/3 dos planos.
- Asas e peças finas renderizando pretas com oclusão: use um visual sem `post.ao`.
- Algo mudando na tela a cada 1 a 3 s (aproximação de câmera, gesto, multidão), sem confundir a ação.

**Verificar além do storyboard:** para todo plano com movimento, renderize quadros a cerca de 15 % e 85 % do plano e olhe. Nenhum personagem atravessando outro, objeto ou parede; ninguém saindo do quadro na ação principal; legenda nunca em cima de rosto.

## 4. Áudio (confira tudo)

- **Reaproveitar sempre** (regra do dono): músicas em `projects/grandma-soup/audio/music/` (`action`, `suspense`, `piano`, `happy`), 105 sons em `sfx/` (ver `sfx/usage.md`), reações em `sfx/voz/`. Gere só o que faltar e guarde para reusar.
- **Música troca com o clima** (quando entra a ação, muda): crossfade de cerca de 0,5 s ou corte numa batida com whoosh/hit. Silêncio de propósito nos pontos 🔇 do roteiro. Uns 12 dB abaixo da voz, baixando mais durante a fala. Nunca a mesma faixa repetida demais no filme.
- Vozes no mesmo volume entre si; falas sem se sobrepor sem querer; sem clique nos cortes (fade curto); boca sincronizada com o áudio.
- Volume final em torno de -14 LUFS (o `mix.py` termina com volume e limitador).
- Ffmpeg do sistema (9.1) trava no AAC com silêncio longo: use o binário do `imageio_ffmpeg`. `np.convolve` no áudio todo é lento: use soma acumulada.
- **Você não consegue ouvir.** Diga ao dono onde está cada música e cada som e peça para ele ouvir antes de dar o filme por pronto.

## 5. Antes de entregar

- `glitch_check.py` no vídeo final; confirme qualquer suspeita renderizando aquele quadro sozinho.
- Assista quadro a quadro aos momentos-chave: as duas trocas (falas 15 a 17 e 91 a 93), a queimada, o bolo caindo, o POST/DELETE, o "HE TALKS?!".
- Confira a duração de cada bloco (cerca de 65 s, máximo 75 s) e que cada gancho corta no momento certo.
- Só diga que algo está bom se você viu num arquivo renderizado ou num número que um script imprimiu. Se pulou uma verificação, avise.

## 6. Regras do dono

- **Responda em português simples e curto.** Falas, títulos e textos do vídeo ficam em inglês.
- **Créditos do ElevenLabs:** veja o saldo, orce, diga quanto vai gastar e espere o "sim"; 1 versão por geração; nunca compre créditos nem crie chave de API. Estimativa deste filme: cerca de 3.500 a 4.000 créditos.
- Pergunte antes de baixar qualquer coisa.
- Nunca dê um item novo por terminado sozinho: o dono aprova nas folhas de revisão.
- **Um vídeo, um chat.** Comece com `git pull` dentro de `empire-studio`; no fim, faça commit e pergunte antes do `git push`. Não grave por cima de `voices.json`, `cast.json` ou `lessons.md` sem ler a versão atual (outro chat pode ter mexido).
- Não edite `titulos para postar.txt` nem mexa no Drive à mão.
- Registre cada etapa em `docs/cost_log.md` (tempo, rodadas, créditos).
- A skill diz que está "em construção": anote em `lab/lessons.md` todo defeito encontrado e o que corrigiu.
