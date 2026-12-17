# Empire Studios — Estado Atual dos Projetos, Vídeos, Cenários & Roteiros (Handoff Multi-IA: Gemini · Claude · GPT)

> **Última atualização:** 17/12/2026 (madrugada — entraram os 2 remixes do Speed, 3 cenários e 8 props Sculta novos; ver seção 1B)  
> **Como usar este arquivo:** passe este documento para **qualquer IA (GPT, Claude ou Gemini)** antes de continuar um projeto. Ele resume exatamente o que **já existe pronto em disco**, o que está **em andamento** e o que precisa ser adaptado — evitando retrabalho e economizando 70–80% da cota semanal!  
> **Padrão técnico obrigatório:** leia também [`empire-studio/docs/empire-cinema-master-playbook.md`](empire-studio/docs/empire-cinema-master-playbook.md) (Cinema 2.5 + Sculta Híbrido + Economia de Cota).

---

## 1. Projeto Principal em Andamento: Série Longa **PLAYER 2 — Episódio 1 ("The Weakest NPC")**

- **Formato:** Vídeo longo horizontal **16:9 (`1920×1080`, 30 fps, ~9m05s–9m30s)** para o canal Empire Studios (`UCfY8yB_N87wi72UIaVhr0sA`, inglês global 10–15 anos + kids), planejado em blocos para virar **9 Shorts verticais + 14 Micro-Shorts**!
- **Título campeão VidIQ:** `The Weakest Kid Got a Level-Up System… Then Shocked the Whole School` (**97/100**) / runner-up `The Weakest Kid Unlocked a Secret System… His Bully Was Level 38` (**96/100**).

### 1.1 Roteiros & Planejamento (Versão mais recente = **v4**)
| Arquivo | O que contém | Status |
|---|---|---|
| [`ideias/historias-longas/PLAYER-2-ROTEIRO-LEITURA.md`](ideias/historias-longas/PLAYER-2-ROTEIRO-LEITURA.md) | **Roteiro v4 completo (149 falas · 1.215 palavras · ~9m15s)** com tradução PT-BR linha por linha! Inclui **Cervo de 99 Noites** (mini-boss Bloco 4), **Byte** (mini Frost Dragon pet do Brian), **Speed** (B1, B5, B8), **Cristiano #7 (`"SIIIUUU!"`)** (B4, B8), **MrBeast** (B8), **CaseOh** (B1) e **Coruja de 99 Noites** (B4, B9). | ✅ Atualizado v4 (aguardando leitura final do dono) |
| [`ideias/historias-longas/player-2-roteiro-ep1.md`](ideias/historias-longas/player-2-roteiro-ep1.md) | **Roteiro de Produção v4** (mapa de cenários, assets `.glb`, câmeras Cinema 2.5 e cortes de Shorts por bloco). | ✅ Atualizado v4 |
| [`ideias/historias-longas/player-2-biblia-serie.md`](ideias/historias-longas/player-2-biblia-serie.md) | **Bíblia da Série v2** (Trilogia Ep. 1–3, elenco completo + pets + monstros `Krampus`/`1x1x1x1`/`c00lkidd`/`Messi` no Ep. 2, e mapa completo dos **9 Shorts + 14 Micro-Shorts**). | ✅ Atualizado v2 |
| [`ideias/historias-longas/player-2-cameras.md`](ideias/historias-longas/player-2-cameras.md) | Guia de enquadramento, lentes e linguagem de câmera do Ep. 1. | ✅ Pronto |
| [`ideias/historias-longas/player-2-plano.md`](ideias/historias-longas/player-2-plano.md) e [`serie-e-shorts-plano.md`](ideias/historias-longas/serie-e-shorts-plano.md) | Pesquisa VidIQ de mercado, nicho manhwa/system e estratégia de monetização. | ✅ Prontos |

### 1.2 O Que JÁ Foi Construído & Renderizado do **PLAYER 2** em Disco
> **ATENÇÃO PARA TODAS AS IAs:** já existe MUITO código, áudio, HUD e pranchas prontas em `empire-studio-blender/projects/player2_ep1/` e `projects/player2_open/`. **NUNCA comece do zero!** Aproveite e adapte o que já existe:

- **Cold Open (Abertura 0:00–0:30):**
  - `empire-studio-blender/projects/player2_open/player2_open_final.mp4` (**46,6 MB**, 1080p v1 já renderizado) + `animate_open.py` (v2 corrigido com sapato transparente, olhos emissivos do Kyle, lip-sync 3 estágios, bola na mão e áudio estéreo do pensamento em `audio/player2_open_mix.wav` + `board_v2_sheet.png`).
  - `empire-studio-blender/projects/player2_ep1/ep1_open_v3_cinema25.py` + `open_v3_board_sheet.png` (versão Cinema 2.5 já com Bloom + cabelo vivo!).
  - **Importante:** as **8 falas do Cold Open já foram gravadas no ElevenLabs** (`projects/player2_open/audio/v01..v08`) e o Roteiro v4 preservou 100% dessas falas para não desperdiçar créditos!
- **Blocos 1 a 9 (base v3 já montada em `empire-studio-blender/projects/player2_ep1/`):**
  - Scripts prontos: `p2_cinema25.py` (helper compartilhado), `ep1_block01_rope_boy.py` até `ep1_block09_player_zero.py`, `assemble_ep1_full.py`, `render_ep1_chunked.ps1`, geradores de HUD (`gen_cinema25_huds.ps1`, `gen_half2_huds.ps1`), **23 arquivos de áudio** em `player2_ep1/audio/` e 4 pranchas de revisão (`ep1_review_sheet_b1_b2.png`, `b3_b4`, `b5_b7`, `b8_b9`).
  - **Próximo passo após aprovação do Roteiro v4:** atualizar pontualmente os blocos afetados pela v4 (**B1** = Speed + CaseOh; **B4** = Cristiano + Bosque Noturno + Mini-Boss Cervo de 99 Noites + nascimento do pet Byte; **B5** = Speed + mortal + Byte; **B7** = Byte no Cold Mode; **B8** = Byte + Speed latindo + Cristiano `"SIIIUUU!"` + MrBeast; **B9** = Byte + Coruja de 99 Noites), mantendo intacta toda a base que já funciona!
- **Benchmark Visual Cinema 2.5 (Teste de 5 s em 1080p já renderizado!):**
  - `empire-studio-blender/projects/brian_cinema25_test/brian_cinema25_test.mp4` (**15,8 MB**, 1080p 30fps — prova viva de **cabelo vivo em 17 mechas**, **olhos ciano/dourado com chamas e Fog Glow Bloom**, **cilindros 3D de código holográfico**, **Chromatic Glitch** e **Motion Blur**!).

---

## 1B. Funny Remix Cinema 2.5 com o **IShowSpeed** (17/12/2026) — 2 Shorts em andamento

Formato **Funny Remix** (skill `empire-studios-funny-remix`): clipe real viral curto (~4–5,5 s, com som original) + corte seco para a versão 3D Cinema 2.5 em Blender 5.2 Cycles OptiX `1080×1920 @ 30 fps`, **UMA escalada absurda** sobre a premissa do clipe, terminando em **reação final parada de 1,5–2,5 s** no rosto do personagem. Duração total alvo 13–20 s. Cada pasta de projeto traz `analysis.md` + `gag_script.md` (tabela de planos com quadros, lente, ação e SFX + checagem das 8 regras).

| Projeto (`empire-studio-blender/projects/`) | Estado | O que existe em disco |
|---|---|---|
| **`speed_balloon`** — *Speed's Human Balloon Goes Orbital* (Speed preso no balão gigante → bomba travada em `MAX 999 PSI` → balão estoura a parede do quarto → cai no pênalti do estádio → **CR7** chuta o balão pro espaço e Speed fica em êxtase) | ✅ **Entregue, aguardando o dono assistir e aprovar** (NÃO foi salvo em `Videos finais/` ainda) | `out/speed_balloon.mp4` (**18,1 s · 1080×1920 · 30 fps · 22,3 MB · -13,5 LUFS**, cópia em `empire-studio/out/`), `out/final_qa_sheet.png`, `gag_script.md`, `build_sets.py`, `animate_speed_balloon.py`, `build_audio_mix.py`, `assemble_short.py`, `render_final_1080p.ps1`, `gen_textures.ps1`, `textures/` (6 HUDs/pôsteres), `board_sheet.png`, `textos.json` (conforme regras: sem `#fyp`, ≤5 hashtags). Parte 3D = 378 frames (12,60 s); render em 3 segmentos ≈ **36 min** na RTX 4060. Gastou **33,3 créditos ElevenLabs** (4 SFX gerados → `empire-studio/sfx/gen_balloon_pump_strain`, `gen_balloon_bounce`, `gen_supersonic_kick_boom`, `gen_stadium_siuuu_roar`). |
| **`speed_tea_prank`** — *"Nice Try! It's Empty!"* (garçom turco finge derrubar o bule em cima do Speed; no remix o **Brian** tenta o mesmo trote, o Speed pega o bule e vira na própria cabeça "provando" que está vazio → **gêiser de chá** o lança longe; Brian bebe tranquilo: *"Oops. Wrong pot."*) | 🟡 **Em andamento — Estágios 1–3 prontos, SEM render e SEM áudio** | `source_clip.mp4` (`5,52 s`, recorte real `0,00–3,95 s`), `analysis.md`, `gag_script.md` (**396 frames = 13,20 s**, total 17,15 s), `set_preview.png`, `animate_speed.py`, `mix_and_assemble.py`, **Look Board** de 12 quadros + `board_sheet.png`. Falta: aprovar o board, **escolher a voz do Speed** (ver seção 5), orçamento ElevenLabs (`estimate_only`) + "sim", render Cycles em segmentos, montagem. `textos.json` foi **corrigido** para as regras do `CLAUDE.md` (sem `#shorts` no título, sem emoji no título, sem `#fyp`, ≤5 hashtags). |
| **`speed_door_slam`** — *Speed's 10-Ton Vault Door Prank Backfires* (Speed tenta trollar com a porta do corredor; **CaseOh** vem correndo sacudindo o prédio → Speed troca pela **Porta de Cofre de 10 Toneladas** → CaseOh atravessa sem nem piscar e arremessa a porta + Speed na escada; reação final `2,30 s` com o volante girando e caindo + `speedSideEye`) | ✅ **Aprovado e salvo (`Videos finais/Shorts/039 - Speed's 10-Ton Vault Door Prank Backfires.mp4` + Drive OK)** | `out/speed_door_slam.mp4` (**17,70 s · 1080×1920 · 30 fps · 21,5 MB · -15,6 LUFS**, cópia em `empire-studio/out/`), `out/final_qa_sheet.png`, `analysis.md`, `gag_script.md`, `build_set.py`, `animate_door_slam.py`, `build_audio_mix.py`, `assemble_short.py`, `render_final_1080p.ps1`, `board_sheet.png`, `textos.json` (conforme `CLAUDE.md`). Parte 3D = 378 frames (`12,60 s`); **0 créditos ElevenLabs** (salvou `meme_vine_boom.wav` e `meme_metal_pipe.wav` permanentes em `sfx/` + cenário `apartment_hallway.blend` + 3 props Sculta: `prop_vault_door`, `prop_vault_wheel`, `prop_cardboard_box`). |
| **`speed_foam_cups`** — *IShowSpeed Used a Leaf Blower on the SIUUU Foam Cup* (`hook-2.mp4`: 3 canecas de espuma com olhinhos gritando `"SIUUU!"` → Speed sopra uma mixuruca → manda `speedSideEye` + Vine Boom → bate a **Caneca Gigante `#7 SIUUU MAX`** e dispara um **Soprador de Folhas Turbo** → a caneca puxa ar, trava os olhinhos nele e explode um canhão sônico `"SIUUU!"` de espuma colando o Speed na geladeira; reação final `2,40 s` com 2 olhinhos na testa + bolhinha estourando) | ✅ **Aprovado e salvo (`Videos finais/Shorts/040 - IShowSpeed Used a Leaf Blower on the SIUUU Foam Cup.mp4` + Drive OK)** | `out/speed_foam_cups.mp4` (**18,20 s · 1080×1920 · 30 fps · 15,1 MB · -13,1 LUFS**, cópia em `empire-studio/out/`), `out/final_qa_sheet.png`, `analysis.md`, `gag_script.md`, `gen_textures.ps1`, `build_kitchen_set.py`, `animate_foam_cups.py`, `build_audio_mix.py`, `assemble_short.py`, `render_final_1080p.ps1`, `board_sheet.png`, `textos.json`. Parte 3D = 378 frames (`12,60 s`); **0 créditos ElevenLabs**; ativos permanentes: cenário `sets/festive_kitchen.blend` + 2 props Sculta (`prop_foam_cup`, `prop_leaf_blower` 35 peças) + `sfx/meme_vine_boom.wav`. |
| **`paper_burger`** — *He Bit The Burger And It Was PAPER* (Brian morde o hambúrguer de papel e arranca o real do pôster MEGA BURGER; 300 quadros + clipe real de 3,47 s) | 🟡 **Roteiro aprovado e tudo montado SEM GPU (17/12)**: falta só o Look Board na GPU, o OK do dono e o render (~25–30 min) | `projects/paper_burger/`: `analysis.md`, `gag_script.md`, `source_clip.mp4`, `animate_burger.py` (board/render/`--cpu`), `build_audio_mix.py` + `audio/paper_burger_3d_audio.wav` (0 créditos), `gen_textures.py`, `render_burger_photo.py`, `assemble_short.py`, `render_final_1080p.ps1` (recusa rodar se a GPU estiver ocupada), `textos.json`, `board_cpu/` (prévias na CPU). Cenário novo `sets/burger_stand.blend` (`scripts/build_burger_stand.py`) + textura Poly Haven `herringbone_brick_02` + 7 props Sculta (`prop_burger_giant`, `_card`, `_card_bitten`, `_sign`, `_awning`, `_paper_strip`, `prop_menu_board`). |

**Novos ativos permanentes criados nesses dois projetos (reutilizáveis por qualquer vídeo):**
- **Cenários (`sets/`):** `turkish_restaurant.blend` (76 MB — restaurante turco de mármore, `build_turkish_restaurant.py`), `speed_bedroom.blend` (302 MB — quarto de streamer do Speed: carpete de campo, neon `ISHOWSPEED`/`7`, camisa #7 emoldurada, parede que estoura), `soccer_stadium.blend` (207 MB — campo gramado listrado PBR, área do pênalti, trave Sculta, refletores, arquibancada com figurantes instanciados + árvores Poly Haven). *Atenção: `speed_bedroom.blend1` (316 MB) e `soccer_stadium.blend1` (654 MB) são backups automáticos do Blender — só apague com o OK do dono.*
- **Props Sculta (8 novos):** `prop_turkish_teapot` (+ `_lid`), `prop_turkish_teaglass`, `prop_serving_tray`, `prop_restaurant_chair`, `prop_gaming_chair`, `prop_air_pump` (manômetro `MAX` aceso), `prop_soccer_goal`.
- **Textura Poly Haven:** `assets/textures/marble_01/` (diffuse/normal/rough/AO/displacement 2K).
- **SFX:** 4 `gen_*.wav` em `empire-studio/sfx/`; guia atualizado em `empire-studio/sfx/usage.md` (leia antes de posicionar sons: pops/whooshes no quadro exato, risers terminando no corte).
- **Elenco usado:** `viral_speed` (kit Portugal #7 + dreads com física + faces exclusivas `speedSideEye`, `speedCrazyGrin`, `speedLaughHold`, `speedBark`, `speedSiuuu`, `starryEyed`…) e `viral_cr7`; Brian canônico com avental branco de garçom só como overlay.
- Registro de custo/tempo de tudo isso: `empire-studio/docs/cost_log.md` (última linha = `speed_balloon`).

---

### 1.3 Retomada do PLAYER 2 (17/12/2026, Nova/Claude) — leia antes de continuar
- Auditoria: [`ideias/historias-longas/player-2-auditoria-nova-20261217.md`](ideias/historias-longas/player-2-auditoria-nova-20261217.md). Melhorias por cena, cotação de vozes (≈594 créditos), áudios que sobram/faltam e viabilidade de render: [`player-2-melhorias-e-render-20261217.md`](ideias/historias-longas/player-2-melhorias-e-render-20261217.md).
- **Vídeo de estudo do episódio inteiro (11:06, só pranchas + áudio antigo):** `empire-studio-blender/projects/player2_ep1/estudo_episodio/Player2-Ep1-estudo-completo.mp4` (`build_study.py` refaz).
- A abertura do Astra (`Documents\Empire Studio Astra\...\abertura-astra`) é montagem de estudo; o bug dos quadrados flutuantes (`FixWristBridge`/`FixKneeCap`/`FixAnkleBridge`) existe só em `sets/school_gym.blend`. Render final do episódio só quando o dono voltar de viagem.
- Props Sculta novos: `prop_silver_briefcase`, `prop_frost_egg`, `prop_live_phone_rig`. Vozes `cristiano`/`mrbeast` entraram em `voices.json` só como candidatas (`approved: false`).

---

## 2. Vídeos Finais Já Aprovados e Salvos (`Videos finais/`)

- **Shorts (`Videos finais/Shorts/`):** **40 Shorts aprovados** (`001` a `040` — o próximo será **`041`**), incluindo os benchmarks **Empire Cinema 2.0 / 2.5 (Blender 5.2 Cycles OptiX)**:
  - `030 - Snapping Turtle Prank Gone Wrong.mp4` (`projects/snapping_turtle/`)
  - `032 - Never Laugh At The Baby Cow.mp4` (**referência visual oficial de cenário realista + Brian canônico**, `projects/baby_cow/`)
  - `036 - Its Just Paint Right.mp4` (`projects/paint_hole/`)
  - `037 - My Precious Keychains.mp4`
  - `041 - Speed Thought The Teapot Was Empty.mp4` (**Speed protagonista + Brian garçom em Cinema 2.5**, `projects/speed_tea_prank/`)
  - `038 - IShowSpeed Left The Air Pump On Max.mp4` (`projects/speed_balloon/`)
  - `039 - Speed's 10-Ton Vault Door Prank Backfires.mp4` (`projects/speed_door_slam/`)
  - `040 - IShowSpeed Used a Leaf Blower on the SIUUU Foam Cup.mp4` (`projects/speed_foam_cups/`)
- **Historinhas (`Videos finais/Historinhas/`):** **3 aprovadas** — `001 - My Aura Is ZERO`, `002 - My Grandma's Soup Made My Bully Fly`, `003 - I Traded One Cookie Until I Got A Mansion` (próxima = `004`).
- **Vídeos Longos (`Videos finais/Videos longos/`):**
  - `001 - Studio Empire Episode 1.mp4` (próximo = `002`; o PLAYER 2 Ep. 1 entra aqui)
- **Títulos e redes sociais:** mantidos automaticamente por `save_final.py` em `titulos - Shorts.txt`, `titulos - Historinhas.txt` e `titulos - Videos longos.txt` (nunca editar à mão!).

---

## 3. Cenários Fotorrealistas Permanentes (`empire-studio-blender/sets/*.blend`)

Todos já salvos, empacotados (`pack_all`) e reutilizáveis em qualquer episódio ou Short:

| Arquivo `.blend` | Tamanho | O que tem dentro (Pronto para importar!) |
|---|---|---|
| `school_gym.blend` | 57,2 MB | Ginásio oficial da Empire High: quadra de carvalho envernizado, placar LED, banners, tabelas de vidro, **arquibancada lotada com figurantes canônicos reais (Collection Instancing)** + carrinho de bolas, relógio e placas `EXIT` do Sculta! |
| `school_hallway_cafeteria.blend` | 68,6 MB | **Corredor americano largo** (forro modulado, 24 armários, vitrine iluminada com troféus de ouro do Sculta, banner `"EMPIRE HIGH TITANS"`, bebedouro Elkay, mochilas, alunos) + **Refeitório amplo pé-direito duplo** (janelão de vidro, cardápio luminoso, 2 máquinas de refri vermelhas do Sculta, bandejas de pizza, alunos). |
| `school_courtyard.blend` | 756,2 MB | Fachada de tijolos da Empire High, letreiro luminoso, mastro de bandeira, bancos, portão de ferro, **árvores 3D fotogramétricas reais Poly Haven** (`jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01`) + bicicletas Sculta! *(Serve também de **Bosque da Meia-Noite** pro Cervo de 99 Noites trocando só a luz para noite + neblina!)* |
| `nana_house_brian_room.blend` | 207,6 MB | **Cozinha clara e acolhedora da Nana** (fogão Sculta com chaleira, pia inox, armários verde-sálvia, geladeira com ímãs, mesa posta com sopa, **Troféu de Ouro 1985** do Sculta) + **Quarto do Brian** (cama roxa, escrivaninha, janela noturna). |
| `kyle_mansion.blend` | 14,0 MB | Salão de banquetes da mansão do Kyle: paredes azul-marinho/mogno bem iluminadas, **20 cadeiras**, pratos de prata/taças, **2 lustres de cristal dourados** + **bolo de 3 andares com velas** (Sculta) + tablet `DAD: CALL MISSED`. |
| `player2_boss_trial.blend` | 6,4 MB | **Antivírus `THE TRIAL`** (mecha esculpido no Sculta com armadura chanfrada, reator diamante vermelho, asas ciano e anéis duplos) + carrinho PE de bolas + colchonetes azuis. |
| `outdoor_meadow.blend` / `sunny_pasture.blend` / `london_promenade.blend` / `reptile_room.blend` | 37–471 MB | Cenários fotorrealistas reutilizáveis de Shorts anteriores (campo, pasto ensolarado, calçada de Londres, sala de répteis). |
| `turkish_restaurant.blend` | 80,1 MB | Restaurante turco chique fotorrealista: mesas de mármore 2K PBR (`marble_01`) com borda dourada, colunas caneladas com arandelas quentes, teto de carvalho ripado com sanca LED, lustres dourados, janelas ensolaradas com plantas 3D Poly Haven, figurantes canônicos e copinhos tulipa de chá turco. |
| `turkish_restaurant.blend` | 76,4 MB | **Restaurante turco de mármore** (mesa redonda `marble_01`, colunas, lustre Sculta, figurantes) — Speed Tea Prank. |
| `speed_bedroom.blend` | 301,8 MB | **Quarto de streamer do Speed** (carpete de campo, neon, camisa #7 emoldurada, cadeira gamer Sculta, parede que estoura) — Speed Balloon. |
| `soccer_stadium.blend` | 207,2 MB | **Estádio de futebol ensolarado** (gramado listrado PBR, área do pênalti, trave Sculta + rede, refletores, arquibancada instanciada, árvores Poly Haven). |

Pranchas de conferência visual já salvas em `empire-studio-blender/renders/player2_preview/`:
- `player2_sets_sheet_v2.png` (os 6 cenários do PLAYER 2 lado a lado)
- `sculta_props_catalog.png` (os 13 props do Sculta)
- `secondary_cast_lineup.png` (os 11 figurantes canônicos)
- `cameo_creature_sheet.png` (CR7, MrBeast, Cervo e Coruja de 99 Noites)

---

## 4. Biblioteca Permanente de Personagens, Criaturas, Pets & Props

- **Elenco Principal (9 `.glb` em `cast/glb/`):** `brian`, `kyle`, `josh`, `maya`, `nana`, `marcus`, `erik`, `baker`, `guard` *(17 juntas `Av_` cada)*.
- **Figurantes Reutilizáveis (11 `.glb` em `cast/extras/` — ZERO roxo!):** `student_chloe`, `student_liam`, `student_zoe`, `student_noah`, `student_sofia`, `student_ethan`, `student_lily`, `student_tyler`, `student_mia`, `student_sam`, `coach_miller`.
- **Cameos Virais (19 `.glb` em `cast/viral/` — TODOS com 17 juntas `Av_` e carregáveis direto por `cc.load_canonical_character("viral_speed", ...)`!):**
  - Celebridades/Streamers: `viral_speed`, `viral_cr7`, `viral_messi`, `viral_mrbeast`, `viral_caseoh`, `viral_kreek`, `viral_leah`, `viral_cleetus`.
  - Lendas Roblox: `viral_noob`, `viral_bacon`, `viral_guest`, `viral_1x1x1x1`, `viral_c00lkidd`, `viral_builderman`, `viral_acorn`, `viral_archer`, `viral_baller`, `viral_blondie`, `viral_bunny_npc`.
- **Criaturas, Monstros & Pets (`assets/roblox_library/creatures/` + `assets/creatures/`):**
  - `deer_99nights.glb` (Cervo de 99 Noites — 34 sub-malhas), `owl_99nights.glb` (Coruja de 99 Noites — 16 sub-malhas), `frost_dragon.glb` (Dragão de Gelo / pet **Byte** em escala mini!), `krampus_boss.glb` (Boss Ep. 2), `tungtung_sahur.glb` (meme Ep. 2). *(Nota: esses 5 GLBs não têm esqueleto `skins: 0` — animar agrupando sub-malhas em pivôs via Python!)*
  - Animais realistas rigados: `cow_calf.blend`, `giant_bull_cow.blend`, `snapping_turtle.blend`.
- **141 Cabelos Extras Roblox:** `assets/roblox_library/{anime40, pack85, hairs}/*.glb`.
- **47 modelos Sculta (`assets/props/sculta/*.{sculta,glb}` — importar via `sculta_props.load_prop()`; listar a pasta antes de modelar qualquer coisa nova!):**
  - **Escola/casa (PLAYER 2):** `boss_the_trial`, `prop_vending_machine`, `prop_water_fountain`, `prop_trophy_cup`, `prop_pe_dodgeball_cart`, `prop_cafeteria_tray`, `prop_school_clock`, `prop_exit_sign`, `prop_backpack`, `prop_kitchen_stove`, `prop_chandelier`, `prop_birthday_cake`, `prop_bicycle`, `prop_school_bus`, `prop_office_chair`, `prop_coach_clipboard`, `prop_wet_floor_cone`.
  - **Comida/objetos de cena:** `prop_apple_pie`, `prop_grocery_bag`, `prop_spaghetti_tray`, `prop_tuna_sandwich`, `prop_smartphone`, `prop_toothbrush`.
  - **Speed Remixes (novos, 16/12):** `prop_turkish_teapot` (+ `_lid`), `prop_turkish_teaglass`, `prop_serving_tray`, `prop_restaurant_chair`, `prop_gaming_chair`, `prop_air_pump`, `prop_soccer_goal`.
  - **Vet Escape (2026-12-17, Sculta, sem GPU):** `pet_adoptme_cute_dog` (Buddy fofo, 31 partes), `prop_dog_shades`, `prop_hatch_car_red`, `prop_car_door_red`, `prop_pet_potion`, `prop_plush_bone`, `prop_sign_adopt_shop`, `prop_sign_vet_clinic`. Plano em `ideias/gancho-vet/plano_producao.md`.
  - **Bosses/criaturas/pets (já em `.sculta`):** `boss_steal_egg_krampus`, `prop_steal_egg_golden`, `prop_steal_egg_tiny`, `creature_99nights_deer`, `creature_99nights_owl`, `creature_brainrot_tungtung`, `creature_doors_figure`, e os pets Adopt Me `pet_adoptme_{bat_dragon, blue_dog, bunny, cow, dog, frost_dragon, ginger_cat, strawberry_dragon, unicorn}`.
- **Expressões Faciais (`cast/faces_canonical/`):** 26 expressões base + variantes travadas de lip-sync 3 estágios (`_talkE`, `_talkA`, `_blink`) + olhos emissivos (`_redeyes`, `_sysglow`) + máscaras `_emit.png`.

---

## 5. Vozes Aprovadas (`empire-studio/data/voices.json`) & Regra ElevenLabs

- **✅ Já aprovadas (`approved: true`):**
  - `brian` → **Geno** (`cIfkIMSXHGM2ae7ndy9C`)
  - `kyle` → **Charlie** (`IKne3meq5aSn9XLyUdCD`)
  - `josh` → **Matt Marlow** (`jnqK4oKgAruCsCiylRIB`)
  - `nana` → **Carol** (`5u41aNhyCU6hXOcjPPv0`)
  - `maya` → **Ivanna** (`bMxLr8fP6hzNRRi9nJxU`)
  - `system` & `judge` → **Zach** (`laPSoOQSrXojk73yMvvq`)
  - `marcus` → **Aaron** (`B6uUx2p7cRgxseOUyP6P`)
  - `speed` → **Caliph - Upbeat Gamer** (`GzrA7L2rl4TVlFYss7aF`) *(aprovada em 17/12/2026 no Short 041!)*
- **⏳ Pendentes de escolha para o Roteiro v4:** `cristiano` (2 falas + `"SIIIUUU!"`), `mrbeast` (1 fala), `erik` (1 fala).
- **⏳ Pendente também para o `speed_tea_prank`:** voz do **Speed** (2 falas curtas: *"Nah bro! You can't prank me twice! It's EMPTY!"* e *"AAAHH! HOT! HOT! HOT!"* — ~35 créditos estimados). Brian (Geno, aprovada) tem 2 falas (~21 créditos). Escolher a voz do Speed **uma vez só** serve para o PLAYER 2 (4 falas) e para todos os remixes futuros dele.
- **Gasto recente ElevenLabs:** `speed_balloon` = 33,3 créditos (só 4 SFX; sem voz). Cota é compartilhada com os jogos (30k/mês) — reaproveite `sfx/` e síntese NumPy antes de gerar.
- **Regra fixa:** NUNCA gerar áudio pago no ElevenLabs sem checar saldo, rodar `estimate_only: true`, informar o custo exato em créditos e receber **"sim"** explícito do dono!


---

## 6. Sincronização GitHub · Drive · Mac (17/12/2026)

- **GitHub `ramayern8n/empire-studio`** (hoje **público**): `main` = motor, skills (funny-remix, story-video e **sculta**, versão master de 16/12), docs, scripts de projeto; `studio-root` = este arquivo, `CLAUDE.md`, `AGENTS.md`, pipeline Blender leve e `ideias/`; `backup-copia-github-20261210` = trabalho da 2ª cópia (funny-dog-police).
- **Jogos:** Mining Empire = GitHub privado `PietroBomm/MiningEmpire` (branch `codex/transferencia-20261216`) + Drive `RobloxProjetos/MiningEmpire/2026-12-16`; Studio Empire = Drive `RobloxProjetos/StudioEmpire/2026-12-16` (sem Git). Ambos têm `LEIA_PRIMEIRO_MAC.md`.
- **Drive pessoal `Empire Studio Assets`:** todos os arquivos pesados dos vídeos (sets `.blend`, elenco, assets, renders, sfx, áudios pagos e mídia de `empire-studio/projects`, mapas). Em 17/12 foram copiados os que faltavam (3 sets do Speed, sfx, renders, projetos novos).
- **Drive do estúdio (`G:`):** só `Videos finais` (e ganchos).
- **Guia completo do Mac + prompt de retomada:** [`empire-studio-blender/docs/MAC-SETUP.md`](empire-studio-blender/docs/MAC-SETUP.md).
- **Cópia "Empire Studio Astra"** (`Documents\Empire Studio Astra`, abertura do PLAYER 2 em outro agente) tinha trabalho ativo em 17/12 04:53 e remoto de push desativado: **não foi commitada**.
- **`toy_plate`** (17/12/2026) — Remix 'He gave the toy the whole plate': **roteiro APROVADO** (Doge Shiba + pelúcia Adopt Me Golden Dog, gag da barriga que derruba a pelúcia). Hook real 0–3,0 s + 3D 356 frames, áudio original. Pronto em `projects/toy_plate/`: `analysis.md`, `gag_script.md`, `animate_toy_plate.py` (**nunca rodado** — só `py_compile`), `assemble_short.py`, `render_final_1080p.ps1`; props Sculta `prop_doge_shiba`, `prop_bone_biscuit`, `prop_plate_white`. **Próximo:** quando a GPU estiver livre, `--mode board` -> corrigir enquadramento -> render. Nada renderizado.
