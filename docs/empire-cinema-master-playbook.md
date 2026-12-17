# Empire Cinema 2.5 — Playbook Mestre de Qualidade, Ferramentas & Economia de Cota

> **Documento permanente compartilhado por TODAS as IAs (Gemini, Claude e GPT)** na produção de Shorts, Historinhas e Vídeos Longos da **Empire Studios**.
> Baseado em benchmark frame a frame de referências nível Hollywood Roblox (**@BlackBunnyStudioss — "SYSTEM ERROR"** + **032 - Never Laugh At The Baby Cow**) e em medições reais na **RTX 4060 + Blender 5.2 + Sculta**.
> **Identidade inviolável:** preservamos **100% os personagens canônicos da Empire Studios** (Brian de roxo/dourado com boné `ES` virado e mãos quadradas, elenco em `cast/glb/` e figurantes em `cast/extras/`), aplicando técnicas de cinema em cabelo, olhos, câmera, luz, VFX, HUDs, cenários e áudio.

---

## 1. Matriz de Ferramentas — O Que Usar Para Gastar MENOS Cota e Entregar MAIS Qualidade

| Tarefa | Melhor Ferramenta | Por quê? (Tokens, Tempo e Qualidade) |
|---|---|---|
| **Props 3D reutilizáveis, máquinas, móveis, veículos, troféus, Bosses/Robôs** | **Sculta (`sculta.cmd`)** -> `.glb` -> `sculta_props.load_prop()` | Um `.sculta` de 30–60 linhas compila em **~200 ms**, gera malha 100% fechada (`WT=ok, NM=0`) com prévia quad automática e gasta **~5× menos tokens** que scripts longos de `bpy.ops.mesh`. Salvar sempre em `empire-studio-blender/assets/props/sculta/`. **Biblioteca já tem 47 modelos** (escola, casa, comida, restaurante turco, quarto gamer, estádio, bosses, criaturas 99 Noites, pets Adopt Me): **liste a pasta antes de modelar** — veja `ESTADO-ATUAL-PROJETOS.md` seção 4. |
| **Árvores, grama, arbustos, texturas 2K PBR e céus HDRI 360°** | **Poly Haven CC0** (`scripts/download_polyhaven.py`) | Zero modelagem manual; sombras rendadas reais e materiais fotorrealistas reutilizáveis em `assets/{hdris,textures,foliage}/`. |
| **Personagens principais, figurantes & cameos virais** | **Exportador canônico** (`export_cast_glb.ts`) -> `canonical_cast.py` | 100% identidade fiel + **17 juntas canônicas `Av_`** em todos: **9 principais** (`cast/glb/`), **11 figurantes** (`cast/extras/`, usar via Collection Instancing) e **19 cameos virais** (`cast/viral/`: `viral_speed`, `viral_cr7`, `viral_messi`, `viral_mrbeast`, `viral_caseoh`, `viral_noob`, `viral_bacon`, `viral_guest`, `viral_1x1x1x1`, `viral_c00lkidd`, etc.)! |
| **Criaturas, Monstros (99 Noites) & Pets** | **Biblioteca Roblox 3D** (`assets/roblox_library/creatures/*.glb`) + `assets/creatures/*.blend` | Já prontos: `deer_99nights.glb`, `owl_99nights.glb`, `frost_dragon.glb` (escala mini `0.28–0.35` vira Pet!), `krampus_boss.glb`, `tungtung_sahur.glb` + 141 cabelos extras em `assets/roblox_library/{anime40,pack85,hairs}/`! *(Atenção: os `.glb` de `creatures/` são multi-malha sem esqueleto — agrupar sub-malhas em pivôs via helper Python para animar cabeça/mandíbula/asas.)* |
| **HUDs 2K, placas, cardápios, banners, contact sheets** | **PowerShell `.NET System.Drawing`** | Roda em < 1 s sem instalar nada (`PIL` não existe no Python do sistema). **Atenção:** em PowerShell, variáveis são *case-insensitive* (nunca use `$S` e `$s` no mesmo script!) e escape `$` em preços com aspas simples `'Pizza $2.50'`. |
| **Montagem de cenas, luz, câmera, animação, cabelo, Bloom/VFX e render** | **Blender 5.2 + RTX 4060** (`empire_director.py`) | Motor dos planos herói (vidro, líquido, fogo, DOF, natureza realista). Vídeos simples, longos e Mac usam a **rota Código** (Remotion, ~2–3 min por Short 1080p): escolha com `docs/escolher-rota-codigo-ou-blender.md`. |
| **Áudio, mix estéreo, filtro de pensamento e mux MP4** | **FFmpeg + NumPy (Python do Blender)** | Grátis, instantâneo, controle cirúrgico de estéreo/reverb/ducking. Use `sfx/` grátis -> síntese NumPy -> ElevenLabs **somente** após orçamento (`estimate_only: true`) e "sim" do dono. |

---

## 2. Regras de Ouro de Economia de Cota Semanal (Cortar 70–80% do Gasto!)

1. **Sculta PRIMEIRO, Blender DEPOIS:** nunca escreva 200 linhas de cubos/cilindros `bpy` para modelar um objeto (máquina, bicicleta, fogão, robô, troféu, carrinho). Escreva um `.sculta` limpo, confira a prévia quad de 200 ms e importe o `.glb` no Blender.
2. **Use os helpers de 1 linha da engine (ZERO boilerplate repetido):**
   - `ed.setup_cinema_compositor(...)` (Bloom + Chromatic Aberration)
   - `cc.enable_hair_motion(char, ...)` (cabelo vivo ancorado na raiz)
   - `cc.load_canonical_character(...)` + `cc.set_canonical_face(...)`
   - `sp.load_prop(...)` (importa `.glb` do Sculta já com vidro/emissão calibrados)
3. **1 ÚNICA PRANCHA (Contact Sheet) na revisão visual:**
   - **NUNCA** chame `read_file` em 8–12 PNGs individuais! Junte todos os quadros do Look Board ou todos os cenários em **UM único `sheet.png`** e inspecione **1 imagem** (economiza milhares de tokens de visão!).
4. **Re-renders cirúrgicos (`--only` / `--frames`):**
   - Todo script de cenário ou animação deve aceitar filtro (`--only hallway`, `--frames 24,910`). Se só 1 cena teve ajuste, re-renderize **só ela** em 5 segundos — nunca reconstrua os 6 cenários inteiros!
5. **Organização de conversas:**
   - 1 conversa limpa por Short ou por bloco (1–2 min) de vídeo longo; recomendar `/compact` sempre que o histórico crescer.
6. **Check rápido de armadilhas que já custaram tempo/tokens:**
   - **glTF Emission padrão:** Blender 5.2 importa materiais glTF com `Emission Color = branco` e `Strength = 0`. Só aumente `Emission Strength` se `Strength > 0.05` ou nome emissivo explícito (`sculta_props.py` já corrige isso!).
   - **`transform_apply` em planos:** passe sempre `location=False, rotation=False, scale=True` e aplique `o.location = Vector(loc)` depois para o plano não voltar para `(0,0,0)`.
   - **PowerShell:** execute `npx.cmd` (não `npx`), use Python do Blender (`5.2\python\bin\python.exe`) quando precisar de `numpy`, e nunca reuse nomes de variável diferindo só por maiúscula (`$S` vs `$s`).

---

## 3. Cabelo Vivo & Movimento Secundário (Secondary Motion)

Nos vídeos de referência, o que mais dá sensação de "filme vivo" em closes e cenas de ação é que **o cabelo nunca fica congelado**:
- **Nível 1 — Padrão para TODO close, corrida e cena de energia (já pronto em `canonical_cast.py`):**
  ```python
  hair_mods = cc.enable_hair_motion(char, wind_amp=0.045, speed=0.22)
  ```
  Detecta automaticamente todas as mechas sob `Av_Head` (excluindo rosto, cabeça de pele e boné), cria grupo de vértices `HairTips` com queda quadrática (**raiz 100% travada no crânio, pontas livres**) e aplica `WAVE` leve em tempo real — zero baking, zero clipping!
  - Em golpes, saltos ou explosões de poder, aumente `m.height = 0.085` por 10–15 frames e volte suavemente para `0.032` (*follow-through*).
- **Nível 2 — Cabelos longos / rabos de cavalo / capas (Maya, vilões com capa):**
  - Para cenas hero de câmera lenta com cabelo muito longo (Maya) ou capa balançando: usar **Lattice** ou **Cloth/Soft Body com Pin Group na raiz** + malha invisível de colisão simples nos ombros/cabeça.
- **Respiração & Micro-vida em TODOS os personagens em cena:**
  - Mesmo parado ouvindo alguém falar, sempre animar respiração sutil no tronco (`lean += 1.5° * sin(f*0.18)`), micro-inclinação de cabeça e piscada a cada ~3–4 s.

---

## 4. Olhos, Expressões Faciais & Lip-Sync Nível Cinema

- **Lip-Sync Consistente em 3 Estágios (PROIBIDO trocar o rosto inteiro!):**
  - Nunca troque `cocky` ↔ `neutralTalk` (faz sobrancelhas e olhos pularem a cada 2 frames!).
  - Use **SEMPRE** as variantes sincronizadas por expressão exportadas em `cast/faces_canonical/`:
    - `0` = base (`face_<expr>.png`) · `1` = semi-aberta (`_talkE.png`) · `2` = aberta (`_talkA.png`) + piscada (`_blink.png`).
  - No áudio (`build_audio_mix.py`), aplique média móvel de 3 frames no RMS antes de classificar `0 / 1 / 2` para a boca fluir sem tremedeira de 1 frame.
- **Olhos Brilhantes (Zero Esferas 3D Clipando!):**
  - Pinte a cor do olho + halo diretamente na textura canônica (`face_<expr>_redeyes.png` ou `_sysglow.png`) + máscara de emissão (`_emit.png`) ligada ao `Emission Color` do `Av_FaceShell` via `cc.set_canonical_face(char, expr, emit_strength=11..14)`.
- **Truque Assinatura "Despertar / Poder Sombrio" (Referência BlackBunny):**
  - Em momentos de fúria, despertar do Sistema ou revelação do vilão: **derrube a luz frontal do rosto (`key_face` -> 15–30 W)** para criar sombra dramática profunda, deixando **só os olhos emissivos + 2 filetes verticais finos de chama/energia (`Curve` com bevel afunilado) subindo dos olhos** e iluminando a franja com o `Fog Glow` do Compositor!
  - Opcional para cenas *sci-fi/System*: projetar micro-números de código brilhando suavemente na bochecha!
- **Ação física real nas mãos:**
  - Todo objeto segurado (bola de queimada, bandeja, celular, arma) deve ser preso ao socket real da mão via `cc.get_hand_world_pos(char, "R"|"L")` — nunca flutuar longe da palma (salvo quando telecinese for o roteiro explícito).

---

## 5. Câmera Cinematográfica, Ritmo & Retenção (Estilo BlackBunny + MrBeast)

- **Regra do Estímulo Constante (1,3 s a 2,5 s):** nunca deixe uma câmera estática por mais de 2,5 s. Mesmo numa fala de 4 s, faça um *push-in* suave, órbita lenta, troca de expressão ou *rack focus*.
- **Catálogo de Planos Obrigatórios para Variar Sempre:**
  1. **Macro Ultra-Close nos olhos (`65–85 mm`, `f/1.8`):** despertares, medo, determinação, cabelo mexendo na frente da lente.
  2. **Contra-Plongée (Low-Angle `26–34 mm`, roll `±3°`):** faz vilões (Kyle) e Bosses (`THE TRIAL`) parecerem gigantes e intimidadores.
  3. **Bird's-Eye Extremo (Plongée 70°–90° de cima):** quedas, fugas no pátio, rajadas de glitch rasgando o chão.
  4. **Dutch Angle (`10°–18°` de inclinação):** desorientação, queda, susto, invasão de antivírus.
  5. **Over-The-Shoulder (OTS `42–50 mm`, `f/2.4`):** diálogos tensos e duelos — **nunca** diálogo plano de perfil com mesa no meio!
  6. **Spider-Verse Freeze-Frame 3D Orbital:** congela o tempo (`frozen_frame`) no pico da ação enquanto a câmera orbita 45°–60° em volta do projétil/personagem no ar!
- **Rig de Câmera & Impacto:**
  - *Camera Shake* sempre com **decaimento exponencial** no golpe (`amp * exp(-(f - f_hit) / 8.0)`) — treme forte na batida e estabiliza rápido, nunca fica balançando o vídeo inteiro.
  - Em golpes máximos/explosões: usar **1–2 Impact Frames** (contraste extremo / silhueta P&B ou pico de Aberração Cromática `0.025–0.035`) + congelar 3 frames na colisão (*hit-stop*) para vender peso absurdo!

---

## 6. Compositor Blender 5.2 & Pós-Produção (Custo ~0,05 s/frame!)

Sempre ligar em 1 linha no `setup_scene()`:
```python
comp = ed.setup_cinema_compositor(bloom_threshold=1.08, bloom_strength=0.45, bloom_size=0.65, chroma_disp=0.003)
```
- **`Fog Glow` (`Threshold ~1.05–1.20`):** só objetos emissivos e brilhos acima de 1.0 ganham halo cinematográfico (nunca lava a cena!).
- **`Lens Distortion` (`Dispersion`):** `0.003–0.005` constante para quebrar o aspecto "CG plástico"; suba para `0.022–0.032` por 6–10 frames em impactos, choques e erros do Sistema (`comp["lens"].inputs["Dispersion"].default_value = ...`).
- **`Motion Blur` (`motion_blur=True, shutter=0.45`):** ligar em renders finais com corrida, arremesso, chicotada de câmera ou cabelo rápido (desligar no Look Board estático para ser ainda mais rápido).
- **VFX Elegantes (ZERO cubos grossos ou cones sólidos opacos!):**
  - Energia/raios: curvas 3D finas (`bevel_depth=0.003–0.006`) com ponta afunilada (`radius = sin(u*pi)`).
  - Rastro de velocidade supersônica: anéis finos de Mach + 6–8 agulhas afuniladas atrás do projétil.
  - Dissolução digital (sapato/deleção): **shader transparente progressivo direto na malha** (`Principled BSDF -> borda Emissiva ciano -> Transparent BSDF` guiado por coordenada local + ruído Voronoi).
  - Rajadas de glitch no cenário: 50–80 micro-voxels coloridos/cianos espalhando no chão ou subindo em espiral.

---

## 7. HUDs, Modais, Legendas & Title Cards Nível Cinema

- **Modais / Janelas do Sistema (Sem "Caixote PowerPoint"):**
  - Preferir fundo escuro translúcido limpo (`alpha 0.55–0.72`), **colchetes de canto finos `[  ]`**, tipografia monospace/bold nítida e animação de entrada com *overshoot* elástico (`1.07 -> 1.00`).
  - Em despertares/hacks/bosses: usar **Cilindros 3D de Código Holográfico** girando em direções opostas (`radius >= distância_da_câmera + 1.0 m` para **NUNCA** passar na frente do rosto do personagem!) + anéis concêntricos rotativos.
- **Title Cards (Abertura / Episódio):**
  - Fundo preto/escuro com micro-brasas flutuantes, título com espaçamento cinematográfico, **linha horizontal fina dourada/ciana** (`─── EPISODE 1: THE WEAKEST NPC ───`) e leve fatiamento RGB glitch.
- **Legendas (Shorts e Vídeos Longos):**
  - Fonte bold limpa, máximo 2 linhas curtas por bloco, pílula escura semitransparente discreta (ou contorno limpo), posicionada fora do rosto e fora da zona dos botões do YouTube/TikTok.

---

## 8. Cenários Realistas, Bosses & Elenco Secundário

- **Pesquise referências reais antes de montar qualquer cenário:** use `search_web` 1 vez para checar escala, janelas, iluminação e props típicos (ex.: escolas americanas têm corredor largo com forro modulado, bebedouro Elkay, relógio redondo, placa `EXIT`, banners suspensos e refeitório de pé-direito duplo com janelão e balcão de inox).
- **Zero paredes pretas estouradas & Zero espaços vazios depressivos:**
  - Mesmo em cenas noturnas/sombrias (Mansão do Kyle), use painéis de madeira/frisos dourados + luz de rebote/arandelas + reflexo no piso para manter leitura arquitetônica.
  - Sempre dê vida com **props Sculta reutilizáveis** (`assets/props/sculta/`) + **figurantes canônicos** (`cast/extras/*.glb` via **Collection Instancing**, nunca roxo!).
- **Bosses / Robôs Monumentais (`THE TRIAL` e futuros):**
  - Modelar a silhueta em camadas chanfradas no **Sculta** (peitoral angular, reator central, ombreiras, visor, asas/anéis duplos), dar escala colossal (3,5–5 m), iluminar com **rim light forte** + **Fog Glow** + névoa/anéis no chão refletivo.

---

## 9. Performance RTX 4060 — Cycles OptiX vs EEVEE Raytracing (Medido na Máquina!)

| Formato / Cenário | Engine & Preset Recomendado | Velocidade Medida (RTX 4060) |
|---|---|---|
| **Look Board (`--mode board`)** | `CYCLES` OptiX · `960×540` (16:9) ou `540×960` (9:16) · `20 spp` · **`denoiser="OPTIX"`** · `motion_blur=False` | **~1,5–2,5 s/frame** (12 quadros em ~25–35 s!) |
| **Shorts (15–60 s) & Cenas Hero / Cold Open** | `CYCLES` OptiX · `1080p` · `22–32 spp` · `adaptive_threshold=0.035` · **`denoiser="OPTIX"`** · `use_persistent_data=True` | **~4–5 s/frame** (vs ~12,5 s/frame se deixar `OPENIMAGEDENOISE` na CPU + 2 cilindros transparentes!) |
| **Vídeos Longos (8–10 min · 14.000+ frames)** | **`BLENDER_EEVEE` Raytracing** (`taa_render_samples=32..48`, `use_raytracing=True`, `setup_cinema_compositor()`) para blocos de diálogo/escola + **`CYCLES` OptiX** só nos 2–3 clímax/hooks hero! | **~0,6–1,5 s/frame** (permite renderizar 8–10 min em ~3–4 horas em vez de 20+ horas!) |

> **Medição real recente (`speed_balloon`, 16/12):** Short Funny Remix com **378 frames 1080×1920** em Cycles OptiX levou **~36 min** (≈5,7 s/frame, cenas com estádio + balão translúcido + cabelo vivo + Motion Blur), renderizado em **3 segmentos** sem nenhum frame em branco. Planeje ~35–40 min de GPU para um Short desse porte e **não rode nada pesado em paralelo** (use `--concurrency 1`).

> **Regra prática de velocidade no Cycles:** SEMPRE configurar `scene.cycles.denoiser = "OPTIX"` na RTX 4060 nos renders de animação — economiza **~60% do tempo de render** comparado ao `OPENIMAGEDENOISE` em CPU!

---

## 10. Áudio de Cinema & Disciplina ElevenLabs

- **Mix sempre em Estéreo 48 kHz** (mesmo vozes sendo mono no centro, efeitos espaciais/pensamentos/whooshes abrem em estéreo!).
- **Efeito "Dentro da Cabeça" (Pensamentos):**
  1. *Whoosh* aéreo suave entrando e saindo do pensamento;
  2. Ambiente/música afunda para **14%** e recebe **filtro passa-baixa** (som abafado "debaixo d'água");
  3. Voz interna com EQ quente íntimo (185–4300 Hz) + **reverb estéreo decorrelacionado** (L/R com tempos diferentes e cauda suavizada).
- **Efeito Voz do Sistema:** brilho em 3,3 kHz + micro-eco futurista bem curto (`16 ms / 34 ms`).
- **Silêncio Dramático:** 0,25–0,40 s de silêncio ou sub-grave antes do grande impacto multiplica a força do golpe.
- **Orçamento ElevenLabs:** 1) checar `sfx/` grátis -> 2) síntese NumPy -> 3) ElevenLabs só com `voices.json` (`approved: true`), `estimate_only: true`, aprovação explícita do dono e `generations_count: 1`.
- **Guia de posicionamento de sons:** `empire-studio/sfx/usage.md` (pack do dono + sons do mundo + `gen_*` gerados). Pops/cliques no quadro exato em que algo aparece; whooshes na 1ª frame do movimento; **risers terminam no corte/revelação** (dê `lead` = duração do riser); `transition` na 1ª frame do novo plano.
- **Mix final de Short:** masterizar perto de **-13,5 a -15 LUFS** com `alimiter` (`limit≈0.82–0.85`); som original do clipe real +6 dB e o lado Roblox com pico ≈ -4,5 dB para o corte não "cair" de volume.

---

## 11. Receita Funny Remix Cinema 2.5 (clipe real + versão 3D) — Padrão dos Speed Remixes

Referências vivas: `projects/speed_balloon/` (entregue) e `projects/speed_tea_prank/` (em andamento) — copie a estrutura de arquivos deles.

1. **Duração e estrutura:** 13–20 s totais = **clipe real (~4–5,5 s, som original)** + **corte seco** para o 3D (~12–13 s = 360–400 frames @ 30 fps). Piada legível em 1–2 s mesmo no mudo.
2. **Premissa tomada ao pé da letra → UMA escalada absurda** (ex.: bomba travada em `MAX 999 PSI` → balão estoura a parede; "bule vazio" virado na cabeça → gêiser de chá). Nada de segunda piada concorrente.
3. **Início fiel:** o 1º plano 3D reproduz o cenário/enquadramento do clipe (mesma sala, mesmas cores, mesma câmera) antes de a escalada começar. Cenários novos viram `.blend` permanente em `sets/`.
4. **Silêncio de 0,12–0,18 s antes do impacto** + hit-stop de 3 frames + 1–2 impact frames + pico de aberração cromática (`0.028–0.032`) na batida.
5. **Reviravolta de rosto** (ex.: Speed vai de `hollowShock` para `starryEyed`/`speedCrazyGrin`) em ≤ 20 frames — o rosto conta a piada.
6. **Final = reação parada de 1,5–2,5 s** num close do personagem olhando para a câmera (nunca terminar em plano aberto ou em corte seco).
7. **Fluxo com portões do dono:** Estágio 1 `analysis.md` → 2 `gag_script.md` (tabela de planos + checagem das **8 regras**) → 3 sets/props + **Look Board em 1 prancha** (`_stitch_board.ps1`) → 4 áudio (orçamento + "sim") → 5 render em segmentos (`render_final_1080p.ps1`) → 6 montagem (`assemble_short.py` / `mix_and_assemble.py`) + `final_qa_sheet.png` (1 prancha) → **só então** o dono assiste e aprova → `save_final.py` com `textos.json` conforme o `CLAUDE.md` (título sem hashtag/emoji, TikTok sem `#fyp`, ≤5 hashtags IG/TikTok, Snapchat curto com 3).
8. **Conferir `textos.json` antes de entregar:** descrevem o que acontece de verdade no vídeo; encoding UTF-8.
