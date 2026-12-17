# Empire Cinema 2.0 — Padrão Definitivo de Qualidade (Elenco Canônico + Mundos Realistas em Blender 5.2)

> **Regra oficial Empire Studios (Shorts, Historinhas e Vídeos Longos):** **100% dos nossos personagens originais intactos** (Brian, Nana, Kyle, Josh, Baker, Guard e novos personagens criados no `empire-studio/data/cast.json`, exportados direto para `.glb` com **mãos quadradas clássicas**, cabelo, boné, roupas e estilo oficial de rosto) + **upgrade de shader/luz em Blender 5.2 (Cycles OptiX / EEVEE Raytracing na RTX 4060)** dentro de **cenários, árvores, grama, iluminação, reflexos e animais fotorrealistas**!

---

## 1. Regra de Elenco & Identidade (Inviolável)
- **NUNCA remodelar o Brian nem o elenco do zero no Blender!** Todos os personagens vêm diretamente do código canônico `empire-studio/data/cast.json` via `cmd /c "npx tsx scripts/export_cast_glb.ts"`, preservando:
  - Geometria 100% idêntica (cabelo em camadas, boné virado `ES` com costura/fivela, jaqueta varsity roxa com gola/punhos listrados e 5 botões dourados, tênis chunkies).
  - **Mãos quadradas clássicas** sempre por padrão (mão mais realista/esculpida só em planos POV específicos quando a cena pedir, como no vídeo do sorvete).
  - Todos os pivôs originais nomeados (`Av_Root`, `Av_Lean`, `Av_Upper`, `Av_Head`, `Av_FaceShell`, `Av_Shoulder_L/R`, `Av_Fore_L/R`, `Av_Hip_L/R`, `Av_Knee_L/R`).
- **Upgrade visual sem descaracterizar (`scripts/canonical_cast.py`):** ao carregar o `.glb` no Blender, mantemos 100% das cores e texturas originais e aplicamos apenas **Subsurface Scattering suave na pele**, **micro-trama + sheen na cor do tecido** (nunca branco puro para não lavar o roxo), **metal PBR nos botões/fivela** e **sombras/rebote reais do Cycles**.
- **Expressões canônicas aprimoradas (`cast/faces_canonical/`):** 26 expressões exportadas direto de `detailed/face.ts` no estilo oficial do Brian (incluindo `laughChevron`, `smugTongue`, `smugSweat`, `bigHappy`, `confident`, `hollowShock`, `surprised`, `doneStare`, `terror`, `crying`, etc.) — trocáveis em **1 frame exato** via `set_canonical_face(char, "smugTongue")`.
- **Novos personagens:** sempre criar/definir em `empire-studio/data/cast.json`, rodar `export_cast_glb.ts` e salvar o `.glb` + `*_canonical.blend` em `empire-studio-blender/cast/`.

---

## 2. Cenários, Natureza, Luz e Animais Realistas (`empire-studio-blender/assets/`)
- **HDRIs 360° reais CC0 (Poly Haven):** `autumn_meadow`, `kiara_interior`, `hausdorf_meadow` (baixar novos via `scripts/download_polyhaven.py`).
- **Texturas PBR 2K reais (Diffuse + Normal + Roughness + AO + Displacement):** concreto, grama com folhas, madeira carvalho, reboco — zero superfícies lisas procedurais.
- **Natureza 3D fotogramétrica real:** árvores (`jacaranda_tree`), gramas 3D espalhadas (`grass_medium_01/02`), samambaias (`fern_02`), arbustos (`shrub_01`), tocos escaneados (`tree_stump_01`) projetando **sombras rendadas reais** e desfoque de lente (**DoF `f/2.8`**).
- **Animais e Props Heróis Realistas:** salvos em `assets/creatures/` e `assets/props/` (`snapping_turtle.blend`, `wooden_crate_01`, `dry_branches_medium_01`, etc.).
- **Efeitos Sonoros salvos (`empire-studio-blender/sfx/`):** Foley seco em WAV 48 kHz + micro-falas caricatas do Brian nos Shorts (sem música cobrindo tudo).

---

## 3. Render GPU RTX 4060 (`scripts/empire_director.py`) + Finalização
- **Color Management:** sempre `AgX` (`AgX - Punchy`).
- **Cycles OptiX (`64 samples` + `OpenImageDenoise RGB_ALBEDO_NORMAL`):** qualidade máxima de filme animado (~10–25 s/frame em 1080×1920 na RTX 4060).
- **EEVEE Raytracing (`BLENDER_EEVEE`):** ideal para animações mais longas (Historinhas e Vídeos Longos) em ~0,5–1,5 s/frame.
- **Pós & Entrega:** FFmpeg/Remotion junta clipe real (nos Funny Remix), áudio ElevenLabs/SFX e legendas/HUD (nas Historinhas e Longos) → salvar aprovado sempre via `python empire-studio/scripts/save_final.py`.


---

## 4. Upgrade Hollywood Cinema 2.5 (Estudo BlackBunnyStudios — Expressões, Cabelo Vivo, Pós-Produção & Layouts)
Mantendo **100% a identidade canônica da Empire Studios** (Brian roxo/dourado, elenco canônico e mãos quadradas), aplicar SEMPRE estes diferenciais cinematográficos em Shorts, Historinhas e Vídeos Longos:

1. **Movimento Secundário de Cabelo (`cc.enable_hair_motion(char, wind_amp=0.014)`):**
   - Nunca deixar o cabelo totalmente congelado em closes, corridas, saltos ou golpes!
   - Em `canonical_cast.py`, o helper `enable_hair_motion` identifica as mechas/franja sob `Av_Head` (excluindo rosto/cabeça/boné) e aplica deformação procedural leve ancorada na raiz (base travada no crânio, **pontas balançando** com vento/respiração e *follow-through* em movimentos rápidos).
2. **Compositor do Blender 5.2 ATIVADO (`ed.setup_cinema_compositor()` — Custo ~0,05 s/frame!):**
   - **Bloom / Fog Glow real (`Glare -> FOG_GLOW`):** faz olhos brilhantes (Kyle vermelho, poderes do Sistema), HUDs, chamas, raios e portais irradiarem halo cinematográfico real sem peso no Cycles.
   - **Chromatic Aberration / Glitch (`Lens Distortion`):** `dispersion = 0.004` sutil permanente ou `0.018–0.032` animado em impactos, erros do Sistema, *rewind* VHS e choques.
   - **Motion Blur (`motion_blur=True, shutter=0.45`):** ligar em cenas de corrida, arremesso, chicotada de câmera e explosões.
3. **Expressões & Lip-Sync Sem Piscar Rosto (`faces_canonical/`):**
   - **Proibido** alternar `cocky` ↔ `neutralTalk` (muda sobrancelha/olho e buga!). Usar SEMPRE as variantes sincronizadas por expressão (`face_<expr>_talkE.png`, `face_<expr>_talkA.png`, `face_<expr>_blink.png`) + variantes de emissão para olhos brilhantes (`face_<expr>_redeyes.png` + `_emit.png`, **zero esferas 3D clipando**).
   - Em momentos de poder/tensão dramática, derrubar a luz frontal do rosto para sombra profunda deixando **só os olhos brilhantes + chamas/auras verticais saindo dos olhos** iluminando a franja!
4. **HUDs, Modais e Title Cards Nível Cinema (Sem "caixotes PowerPoint"):**
   - Preferir **colchetes minimalistas `[  ]`**, tipografia limpa com espaçamento cinematográfico, linhas finas brilhantes e partículas/brasas flutuando em vez de retângulos pesados opacos.
   - Em momentos de despertar do Sistema / hack / boss: envolver o personagem com **paredes cilíndricas 3D de código luminoso** ou **anéis concêntricos rotativos** + rajadas de **voxels coloridos/cianos** em vez de uma única janelinha plana.
5. **Escala Épica de Bosses, Câmeras Extremas & Atmosfera:**
   - Alternar planos extremos: *bird's-eye* bem alto olhando para baixo, macro ultra-close nos olhos (`f/1.8`), contra-plongée dramático em Bosses/vilões.
   - Bosses (como `THE TRIAL`) devem ter silhueta monumental, anéis luminosos duplos com Bloom real, névoa/volumetria sutil na base e iluminação de recorte (rim light) forte.
6. **Elenco Secundário Reutilizável (`cast/extras/*.glb` — Zero Bloquinhos Crus!):**
   - Sempre popular arquibancadas, corredores, refeitórios e ruas com os **11 figurantes canônicos salvos** (`student_chloe`, `student_liam`, `student_zoe`, `student_noah`, `student_sofia`, `student_ethan`, `student_lily`, `student_tyler`, `student_mia`, `student_sam`, `coach_miller`) via **Collection Instancing** (quase zero RAM/tempo extra!). Nunca vestir figurantes de roxo.

---

## 5. Economia Extrema de Tokens / Cota Semanal (OBRIGATÓRIO para Gemini, Claude e GPT!)
Para nunca desperdiçar cota semanal do usuário (cortando 70–80% do consumo por vídeo):
1. **Sculta PRIMEIRO para todo Prop, Móvel, Máquina, Veículo, Troféu e Boss (`sculta.cmd` -> `assets/props/sculta/*.{sculta,glb}`):**
   - Um `.sculta` de 30–60 linhas compila em ~200 ms com prévia quad automática (`WT=ok, NM=0`), gastando **5× menos tokens** que scripts longos de `bpy.ops.mesh` e evitando idas e vindas no Blender. Importar em 1 linha via `sculta_props.load_prop(...)`.
   - Salvar tudo na biblioteca permanente (`assets/props/sculta/`, `sets/`, `cast/extras/`) para reutilizar em futuras séries e Shorts sem remodelar nunca!
2. **Módulos Reutilizáveis (Zero Boilerplate Repetido):**
   - Sempre chamar helpers prontos (`ed.setup_cinema_compositor()`, `cc.enable_hair_motion()`, `cc.load_canonical_character()`, `sp.load_prop()`) em vez de reescrever nós de shader/compositor em cada projeto.
3. **Inspeção Visual em 1 Prancha Única (NUNCA ler 8–12 PNGs soltos!):**
   - Juntar todos os quadros do Look Board ou todos os cenários em **UM único contact sheet** (`board_sheet.png` / `sets_sheet.png`) e ler **1 imagem** em vez de abrir 10 PNGs individuais (economiza milhares de tokens de visão!).
4. **Re-renders Cirúrgicos (`--only` / `--frames`):**
   - Nunca reconstruir/re-renderizar todos os 6 cenários quando só 1 mudou! Sempre suportar filtro por cena/frame e corrigir tudo em lote antes de rodar o Blender de novo.
5. **Sessões Limpas por Etapa:**
   - 1 conversa por vídeo (ou por 1–2 blocos de vídeo longo) e usar `/compact` quando a conversa ficar extensa.
