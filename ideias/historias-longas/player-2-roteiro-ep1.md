# PLAYER 2 — Episódio 1: "The Weakest NPC" (Roteiro de Produção v4 — Empire Cinema 2.5)

**Formato:** Vídeo longo horizontal **16:9 (1920×1080 · 30 fps · ~9m50s–10m15s)** em **Empire Cinema 2.5 (Blender 5.2 + Sculta Híbrido + EEVEE Raytracing nos diálogos / Cycles OptiX nos clímax)** — fatiável em **9 Shorts verticais + 14 Micro-Shorts**!
**Playbook técnico obrigatório:** `empire-studio/docs/empire-cinema-master-playbook.md` (cabelo vivo `cc.enable_hair_motion`, Compositor `ed.setup_cinema_compositor` com Fog Glow + Chromatic Glitch, lip-sync travado `_talkE/_talkA/_blink`, olhos emissivos `_emit.png`, denoiser GPU `OPTIX`).

---

## 1. Mapa de Elenco, Criaturas, Pets & Assets Já Prontos no Estúdio

| Personagem / Entidade | Arquivo `.glb` (Pronto!) | Papel no Ep. 1 | Voz (`voices.json`) |
|---|---|---|---|
| **Brian** (Player 2) | `cast/glb/brian.glb` | Protagonista (roxo exclusivo!) | `brian` (Geno — `approved`) |
| **Kyle** (Player 1, Lv. 38) | `cast/glb/kyle.glb` | Vilão → Aliado | `kyle` (Charlie — `approved`) |
| **Josh** | `cast/glb/josh.glb` | Melhor amigo / coração do `BOND` | `josh` (Matt Marlow — `approved`) |
| **Maya** | `cast/glb/maya.glb` | Interesse amoroso / voz da consciência | `maya` (Ivanna — `approved`) |
| **Nana** (Player 0) | `cast/glb/nana.glb` | Avó com segredo de 1985 | `nana` (Carol — `approved`) |
| **SYSTEM** | HUD 3D + cilindros de código | Voz educada → fria → calorosa (Walter) | A escolher (`Escolher vozes.html`) |
| **Byte (Pet do Brian)** | `assets/roblox_library/creatures/frost_dragon.glb` (escala mini `0.28–0.35`) | Dragão de Gelo fofo que nasce do ovo do Cervo no Bloco 4! | SFX fofos grátis (sem fala!) |
| **The Deer (Mini-Boss)** | `assets/roblox_library/creatures/deer_99nights.glb` (2,6 m!) | Mini-Boss de 99 Noites no Bloco 4 (Bosque da Meia-Noite!) | SFX rugido/estática (0 créditos!) |
| **The Owl (99 Nights)** | `assets/roblox_library/creatures/owl_99nights.glb` | Espreita no bosque (Bloco 4) e no gancho final (Bloco 9) | SFX pio coruja |
| **SPEED** | `cast/viral/viral_speed.glb` (17 juntas `Av_`!) | Streamer caótico (Bloco 1, Corrida Bloco 5 + Mortal latindo Bloco 8!) | A escolher (energia altíssima!) |
| **CRISTIANO (#7)** | `cast/viral/viral_cr7.glb` (17 juntas `Av_`!) | Lenda convidada da Semana de Esportes (Bloco 4 + Bicicleta `"SIIIUUU!"` Bloco 8!) | A escolher (2 falas curtas!) |
| **MrBeast** | `cast/viral/viral_mrbeast.glb` (17 juntas `Av_`!) | Cameo na 1ª fila da final (Bloco 8 — 1 fala épica!) | A escolher (1 fala!) |
| **Marcus & Erik** | `cast/glb/marcus.glb`, `erik.glb` | Colegas da escola (Erik = Sanduíche de Atum!) | A escolher |
| **Easter Eggs & Multidão** | `cast/extras/*.glb` (11 alunos + Coach) + `viral_caseoh`, `viral_noob`, `viral_bacon`, `viral_guest` | Refeitório, corredor, pátio e arquibancadas (Collection Instancing!) | Sem fala |

---

## 2. Mapa de Blocos, Cenários, Câmeras & Cortes para Shorts

| Bloco | Tempo | Cenário (`sets/*.blend`) | Engine / Estilo | ⚡ Hook (Short) | 🔥 Peak (Clímax do Bloco) | 🪝 Cliff |
|---|---|---|---|---|---|---|
| **Abertura** | 0:00–0:30 | `school_gym.blend` | **Cycles OptiX** + Bloom + Hair + Motion Blur | Tênis sumindo transparente (`HP 1/100`) | Freeze-Frame 3D orbital da bola em chamas | Logo **PLAYER 2** + rewind 7 dias |
| **Bloco 1** | 0:30–1:35 | `school_hallway_cafeteria.blend` + `nana_house_brian_room.blend` | EEVEE Raytracing + Cycles no despertar | Armário batido + espaguete + **Speed** em live (+ CaseOh no fundo!) | **Maya** ajuda Brian + conselho 1985 da Nana | Janela **[YES][NO]** no quarto escuro |
| **Bloco 2** | 1:35–2:40 | `nana_house_brian_room.blend` + `school_courtyard.blend` | EEVEE Raytracing | Flexão na parede → **ZAP!** (cabelo arrepiado!) | Brian **ultrapassa a bike do Josh** | Scanner revela **`KYLE · LV. 38`** (olhos vermelhos!) |
| **Bloco 3** | 2:40–3:40 | `school_hallway_cafeteria.blend` → `school_gym.blend` | EEVEE + Cycles no freeze-frame | *"You're 33 levels behind."* + `Intimidate` | Perseguição corredor → carrinho de bolas do ginásio tomba (40 bolas no ar!) | **0:03** — bola vermelha no rosto! |
| **Bloco 4** | 3:40–5:00 | `school_courtyard.blend` (Dia → Noite com neblina + árvores 3D!) | **Cycles OptiX** (noite!) + Fog Glow | **Cristiano (#7)** no treino (`LV. ???`) + fenda noturna | **MINI-BOSS: CERVO DE 99 NOITES!** Farol da bike + Overclock + Ovo choca **Byte (Frost Dragon)**! | Voz morta: **`Humanity: 85%`** |
| **Bloco 5** | 5:00–6:00 | `school_hallway_cafeteria.blend` + `school_courtyard.blend` | EEVEE + Motion Blur na corrida | Kyle cai no próprio espaguete (+ Byte rindo!) | Corrida no pátio narrada pelo **SPEED** (borrão azul + **mortal pra trás do Speed**!) | Dedo parado em **`[POST]`** |
| **Bloco 6** | 6:00–7:00 | `school_hallway_cafeteria.blend` + `kyle_mansion.blend` | EEVEE + Cycles na Mansão | **40.000 views** → Maya decepcionada → `Humanity 31%: Progress?!` | Mansão de 20 cadeiras vazias + bolo intacto + foto apagada de 2024 | Janelas colidem: **`FINAL QUEST 38 vs 38`** |
| **Bloco 7** | 7:00–7:50 | `school_gym.blend` (3h da manhã) + corredor | Cycles (clima sombrio) | Overclock fora de controle empurra Josh E o pequeno **Byte**! | **`Humanity: 0% — Cold Mode`** + reflexo sem rosto na vitrine | Aba `BOND` pisca `JOSH ONLINE` → Brian fecha |
| **Bloco 8** | 7:50–9:30 | `school_gym.blend` + `player2_boss_trial.blend` (Sculta Mecha!) | **Cycles OptiX** + Bloom + Impact Frames | Relógio `0:09` → **`Invite to Party: Kyle!`** → **`THE TRIAL`** | Caos anti-cálculo: **Byte** congela piso + **Erik** (atum) + **Maya** + **Speed** (mortal latindo!) + **CRISTIANO ("SIIIUUU!")** + Co-op **`BEST FRIENDS`**! | Raio dourado explode o Boss! |
| **Bloco 9** | 9:30–10:15 | `school_gym.blend` + refeitório + varanda da Nana | EEVEE Raytracing | `Humanity: 1% and rising` + Kyle pede desculpas | **Maya** pede para sentar na mesa do Brian (romance Ep. 2!) | **Nana = Player Zero (1985)** + **Coruja de 99 Noites** voa para a escola! |

---

## 3. Notas de Direção & Economia de Produção (Empire Cinema 2.5)
1. **Aproveitamento Máximo dos Cenários Já Construídos:**
   - **ZERO cenários gigantes novos do zero!** O Bosque da Meia-Noite do Bloco 4 (luta contra o **Cervo de 99 Noites**) usa o **mesmo `school_courtyard.blend`** (que já tem árvores 3D `jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01`!) apenas trocando o HDRI para noite azulada + neblina volumétrica leve + luz do farol da bike do Josh!
2. **Animação das Criaturas (`deer_99nights`, `owl_99nights`, `frost_dragon`):**
   - Os `.glb` de `assets/roblox_library/creatures/` vieram como malhas multi-peça sem esqueleto (`skins: 0`, 11–34 sub-malhas separadas — cabeça, mandíbula, patas, asas!).
   - Antes de animar o Bloco 4, faremos um helper rápido em Python (`creature_rig.py`) que agrupa automaticamente as sub-malhas por nome/posição em pivôs simples (`root`, `head`, `jaw`, `wing_L/R`, `arm_L/R`) + `enable_hair_motion` / balanço procedural!
3. **Cameos (`viral_speed`, `viral_cr7`, `viral_mrbeast`, `viral_caseoh`):**
   - Todos já possuem **17 juntas canônicas `Av_`** — funcionam direto no `canonical_cast.py` com as mesmas poses, lip-sync 3 estágios (`_talkE/_talkA/_blink`) e cabelo vivo!
4. **Tempo de Fala Medido:** **149 falas · 1.215 palavras faladas** (~7m22s de fala a 165 wpm + ~1m45s de pausas, ação, risadas e silêncios dramáticos = **~9m05s a 9m30s**, ponto doce para 2–3 mid-rolls no YouTube!).
