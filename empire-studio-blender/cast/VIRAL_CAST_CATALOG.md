# Empire Cinema 2.5 — Catálogo Permanente v3 (18 Personagens Virais + 16 Pets/Criaturas + Cabelo Vivo)

> **Biblioteca permanente reutilizável** em `empire-studio-blender/` (compatível com toda a série *PLAYER 2*, *Historinhas* e *Shorts* — Gemini, Claude e GPT).
> - **18 personagens humanos virais** (`cast/viral/*.glb` + `*_canonical.blend`, **0 arestas abertas `NM=0`**), com cabelos limpos sem "morrinho" (padrão canônico do Brian + esculturas Blender 5.2 em `viral_hair_blender.py` e `viral_accessories_blender.py`), **26+ expressões faciais**, **lip-sync em 3 estágios** (`_talkE/_talkA/_blink`), **olhos brilhantes (`_redeyes`)** e **Cabelo Vivo** (`cc.enable_hair_motion`).
> - **16 pets, ovos, bosses e criaturas virais** em **Sculta** (`assets/props/sculta/*.{sculta,glb}`, todos `WT=ok, NM=0`), incluindo todos os pets icônicos de *Adopt Me!* e as criaturas fiéis de *99 Nights in the Forest*, *DOORS*, *Steal an Egg* e *Tung Tung Tung Sahur*.

---

## 1. Como usar na série em 1 linha de código

```python
import canonical_cast as cc
import sculta_props as sp

# Qualquer um dos 18 humanos virais já vem automaticamente com upgrade Blender 5.2 + juntas limpas!
cr7 = cc.load_canonical_character("viral_cr7", expression="confident", location=(0.0, 0.0, 0.0))
speed = cc.load_canonical_character("viral_speed", expression="scream", location=(1.4, 0.0, 0.0), rot_z_deg=-15)
leah = cc.load_canonical_character("viral_leah", expression="playful", location=(-1.4, 0.0, 0.0), rot_z_deg=15)
cc.enable_hair_motion(speed, wind_amp=0.055, speed=0.25)  # 140 mods!
cc.enable_hair_motion(leah, wind_amp=0.050, speed=0.22)   # 156 mods!

# Qualquer um dos 16 pets e criaturas em Sculta:
frost = sp.load_prop("pet_adoptme_frost_dragon", col, location=(0.8, -0.5, 0.0), scale=0.95)
deer = sp.load_prop("creature_99nights_deer", col, location=(-2.0, 2.5, 0.0), scale=0.90)
```

---

## 2. Todos os 18 Personagens Humanos Virais (`cast/viral/`)

| ID (`char_id`) | Personagem | Destaque Visual v3 (`NM=0`) | Cabelo Vivo (`enable_hair_motion`) |
|---|---|---|---|
| `viral_speed` | **IShowSpeed** | 70 dreads 3D helicoidais mais cheios nas laterais + taper fade + uniforme Portugal #7 | **140 mods** |
| `viral_bacon` | **Bacon Hair (Pal Hair)** | Pal Hair plano fiel à referência (zero morrinho, mecha central na testa, jaqueta manga curta + tênis branco) | **44 mods** |
| `viral_noob` | **Classic Noob** | Clássico amarelo/azul/verde com membros 100% limpos | Careca clássico |
| `viral_acorn` | **Acorn Hair** | Coque canônico sedoso (sem morrinho) + elástico turquesa + suéter listrado limpo | **80 mods** |
| `viral_kreek` | **KreekCraft** | Boné de beisebol vermelho frontal estilo Brian + franja + fone + flanela xadrez | **36 mods** |
| `viral_caseoh` | **CaseOh** | Corpo `big`, cabelo `short` ruivo sem morrinho + barba ruiva contornada + moletom limpo | **40 mods** |
| `viral_archer` | **Robin Hood Gamer** | Cabelo `swoop` castanho sedoso (sem morrinho) + moletom verde `RH` | **54 mods** |
| `viral_guest` | **Guest 666** | Boné preto frontal + chifres vermelho-escuro curvados + olhos `_redeyes` | Cap + chifres |
| `viral_builderman` | **Builderman** | Capacete laranja polido + moletom `BM` + botas | Capacete |
| `viral_cr7` | **Cristiano Ronaldo (CR7)** | Cabelo `crop` preto + uniforme Portugal #7 + faixa azul de capitão + chuteiras rosa | **78 mods** |
| `viral_messi` | **Lionel Messi (#10)** | Cabelo `short` + barba aparada + camisa listrada Argentina #10 + faixa azul-marinho de capitão | **40 mods** |
| `viral_mrbeast` | **MrBeast** | Cabelo `swoop` + bigode/barba aparados + óculos aviador metálicos + camisa preta com pantera ciano/rosa | **54 mods** |
| `viral_leah` | **Leah Ashe** | Cabelo longo ondulado rosa-pastel (`long`) + fone de gatinho rosa 3D com laço branco | **156 mods** |
| `viral_cleetus` | **Cleetus (Flamingo)** | Corpo `big` sem camisa, macacão jeans com alças e fivelas + chapéu de cowboy marrom 3D | Chapéu cowboy |
| `viral_baller` | **Baller** | Cabeça/braços amarelos, camisa vermelha, sorriso debochado + bola vermelha 3D brilhante na mão direita | Careca clássico |
| `viral_c00lkidd` | **c00lkidd** | Corpo vermelho vibrante com `"team c00lkidd join today!"` + espada Firebrand vermelha na mão | Careca clássico |
| `viral_1x1x1x1` | **1x1x1x1** | Corpo preto + torso vidro verde-tóxico translúcido com costelas brilhantes internas + Coroa Dominó verde + olhos vermelhos | Coroa Dominó |
| `viral_bunny_npc` | **Coelho Ninja NPC** | Cabeça 3D de coelho branco + olhos azuis ferozes na máscara ninja vermelha + 1 orelha em pé e 1 dobrada + moletom vermelho | Orelhas 3D |

---

## 3. Todos os 16 Pets, Ovos & Criaturas Virais (`assets/props/sculta/*.glb`)

| Prop Name (`sp.load_prop`) | Origem | Descrição |
|---|---|---|
| `pet_adoptme_frost_dragon` | **Adopt Me!** | Frost Dragon azul-gelo com enormes asas recortadas, chifres curvados, espinhos de gelo e olhos ciano brilhantes |
| `pet_adoptme_bat_dragon` | **Adopt Me!** | Bat Dragon laranja/creme, asas chocolate recortadas, presas e olhos âmbar |
| `pet_adoptme_strawberry_dragon` | **Adopt Me!** | Strawberry Shortcake Bat Dragon (SSBD) rosa pastel com coroa de folhas de morango |
| `pet_adoptme_unicorn` | **Adopt Me!** | Unicórnio branco clássico com chifre dourado e crina/cauda arco-íris pastel |
| `pet_adoptme_dog` | **Adopt Me!** | Cachorrinho dourado clássico com orelhas caídas, olhões brilhantes e linguinha vermelha |
| `pet_adoptme_ginger_cat` | **Adopt Me!** | Gato laranja gordinho com listras tabby, narizinho rosa e rabo enrolado |
| `pet_adoptme_blue_dog` | **Adopt Me!** | Blue Dog OG lendário com coleira neon ciano |
| `pet_adoptme_bunny` | **Adopt Me!** | Coelhinho branco fofo com orelhas rosadas e pompom |
| `pet_adoptme_cow` | **Adopt Me!** | Vaquinha famosa malhada preto-e-branco com sininho dourado |
| `prop_steal_egg_tiny` | **Steal an Egg** | Tiny Egg secreto brilhando em esmeralda e ouro no mini ninho |
| `prop_steal_egg_golden` | **Steal an Egg** | Ovo Dourado Cósmico com anéis holográficos ciano e ouro |
| `creature_99nights_deer` | **99 Nights in the Forest** | O Cervo fiel à referência: olhões brancos, focinho bege, boca preta gritando, orelhas rosadas, galhada e garras pretas |
| `creature_99nights_owl` | **99 Nights in the Forest** | A Coruja branca assustadora com asas abertas, olhos pretos, bico vermelho, boca preta sorrindo, braços e pés cinzas |
| `boss_steal_egg_krampus` | **Steal an Egg** | Krampus sombrio com chifres pretos curvados, olhos vermelhos, manto carmesim com pele branca, correntes e cajado |
| `creature_doors_figure` | **DOORS** | The Figure esguio carmesim com boca circular cheia de dentes, costelas marfim expostas e braços longuíssimos |
| `creature_brainrot_tungtung` | **Meme Viral** | Tung Tung Tung Sahur fiel à foto: tronco liso marrom, olhões realistas, narizão, sorriso largo e taco de beisebol |

---

## 4. Biblioteca Expandida de Expressões Faciais (44 Expressões em `cast/faces_canonical/`)
Além das 26 expressões clássicas (`confident`, `bigHappy`, `smug`, `surprised`, `scream`, `angryFrown`, `playful`, `wink`, `terror`, `crying`, `doneStare` etc.), o estúdio agora conta com **18 novas expressões oficiais** com lip-sync e variantes `_redeyes`:
- **Vilões / Terror:** `creepyGrin` (c00lkidd), `manicGlitch` + `manicGlitch_redeyes` (1x1x1x1), `evilLaugh` + `evilLaugh_redeyes` (Guest 666 / Kyle)
- **Estrelas / Carisma:** `beastGrin` (MrBeast), `sigmaSmirk` (CR7), `stoicFocus` (Messi), `ballerCocky` (Baller), `goofyCleetus` (Cleetus)
- **Reações Virais para Shorts & Série:** `starryEyed`, `heartEyes`, `moneyEyes`, `catSmug`, `hypedPog`, `blushShy`, `skeptical`, `deadpanFlat`, `sweatPanic`, `knockedOut`

## 5. Pranchas Renderizadas (`renders/viral_cast/`)
- `01_viral_humanoids_lineup.png` — Lineup 1 (Clássicos, Memes & Criadores v3 + Brian)
- `01b_viral_new_stars_lineup.png` — Lineup 2 (9 Novas Estrelas: CR7, Messi, MrBeast, Leah Ashe, Coelho Ninja, Cleetus, Baller, c00lkidd, 1x1x1x1)
- `qa_closeups_sheet.png` — Close-ups QA em 4×3 dos cabelos refeitos e das novas estrelas
- `02_viral_pets_creatures_catalog.png` — Todos os 16 pets, ovos e criaturas reconstruídas
- `03_hair_motion_sheet.png` — Prova frame-a-frame (F01 / F12 / F24) do Cabelo Vivo no Brian, Speed e Leah Ashe
