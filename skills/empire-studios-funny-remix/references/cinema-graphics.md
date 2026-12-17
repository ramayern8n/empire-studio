# Empire Cinema Graphics Standard (Padrão Visual Obrigatório — Shorts, Historinhas e Vídeos Longos)

> **Regra da Empire Studios (aprovada em 2026-12-14):** Qualidade visual é o diferencial do canal. Todo vídeo novo — Short (`empire-studios-funny-remix`), Historinha ou Vídeo Longo (`empire-studios-story-video`) — deve usar automaticamente o padrão **Empire Cinema**: **personagens quadradinhos icônicos (Brian e elenco)** inseridos em um **mundo estilizado semi-realista de nível filme animado (Pixar / Blender Cycles)**, nunca "bloco liso de Roblox barato" e nunca fotorrealismo estranho.

---

## 1. Os 5 Looks Padrão (`src/engine/looks/index.ts`) — SEMPRE use um destes em vídeos novos!

Todos os looks `CINEMA_*` já ativam automaticamente:
- **HDRI Procedural PMREM** (`src/engine/looks/env.ts` → `scene.environment` com reflexos reais e rebote suave de ambiente)
- **Tone Mapping `AgX`** (o mesmo mapeador cinematográfico do Blender 4+, que protege os claros e aprofunda os pretos)
- **Iluminação cinematográfica em 3 pontos** (luz solar lateral forte com sombra 4K + rim light de céu/lua recortando o personagem + `hemi` contido para não lavar sombras)
- **GTAO apertado** (sombras de contato em dobras, pés, quinas e móveis)
- **`cinemaAvatar: true`** (upgrade automático não-destrutivo em `reel.ts` que dá pele aveludada, tecido com relevo/sheen e jeans sarja com costura mantendo 100% das cores originais e do visual do Brian e do elenco!)

| Look | Quando usar | HDRI (`env`) |
|---|---|---|
| **`CINEMA_DAY`** | Quintal, rua, parque, quadra de dia, campo, praça | `outdoorSun` (sol lateral dourado, céu azul profundo, grama natural oliva) |
| **`CINEMA_LIVING`** | Sala de estar, quarto, casa ensolarada com janela | `interiorSun` (luz solar entrando de lado pela janela projetando sombras nítidas + rim de céu) |
| **`CINEMA_INDOOR`** | Escola, cozinha, loja, lanchonete, corredor, ginásio | `studioSoft` (luz interna limpa e quente + GTAO nítido) |
| **`CINEMA_SUNSET`** | Fim de tarde, drama, desfecho épico, pôr do sol | `outdoorSun` (sol baixo âmbar, céu magenta-índigo, rim dourado) |
| **`CINEMA_NIGHT`** | Noite na rua, quadra noturna, mistério, susto | `nightMoon` (luar frio + acentos quentes práticos, rostos sempre legíveis, bloom limpo sem neon) |

> **Nunca** comece um vídeo novo usando looks legados com `toneMapping: "none"` (`DAY_COOL`, `DAY_SUN`, `INTERIOR_NEUTRAL`, etc.) salvo quando o usuário pedir explicitamente manter um projeto antigo idêntico.

---

## 2. Biblioteca PBR Obrigatória (`src/engine/tex/pbr.ts`) — Zero superfícies lisas!

Todo material principal de piso, parede, deck, grama, tijolo, asfalto, couro e roupa deve usar `MeshPhysicalMaterial` com **trio PBR (`map` + `bumpMap` + `roughnessMap`)** em vez de cor chapada:

- `makeWoodPlankPbr(baseHex, seed, rx, ry, planks)` — decks, pisos de madeira, tábuas, mesas, cercas.
- `makeFloorTilePbr(seed, rx, ry)` — piso cerâmico/travertino com rejunte profundo e variação de brilho acetinado.
- `makeRibbedWallPbr(seed, rx, ry)` — papel de parede canelado fino (pega luz lateral incrivelmente bem).
- `makePlasterPbr(baseHex, seed, rx, ry)` — reboco/parede pintada tátil (nunca plástico liso!).
- `makeBrickPbr(baseHex, seed, rx, ry)` — alvenaria/tijolo com argamassa funda e variação por bloco.
- `makeGrassPbr(seed, rx, ry)` — gramado natural oliva/esmeralda com variação orgânica (**nunca verde-limão neon!**).
- `makeAsphaltPbr(baseHex, seed, rx, ry)` — ruas, quadras e calçadas com grão mineral e rugosidade variada.
- `makeLeatherPbr(baseHex, seed)` — sofás, poltronas, bolsas e acessórios de couro envelhecido com pátina.
- `makeDenimPbr(baseHex, seed)` — sarja diagonal com costura dourada (usado automaticamente pelo `cinemaAvatar`).
- `makeLeafPbr(seed)` — folhas tropicais/arbustos com nervuras e relevo.

---

## 3. Kit de Cenário & Mapa Bonito (`src/engine/sets/cinemaProps.ts`) — Nunca árvores de bola facetada!

Um mapa bonito tem **3 camadas de profundidade** (primeiro plano emoldurando sem tampar, plano médio com móveis/arquitetura detalhada e fundo rico com vegetação, cercas, telhados e névoa atmosférica):

- **`addCinemaTree(scene, x, z, scale, seed)`:** tronco curvo orgânico com casca PBR + galhos + 110 folhas curvas instanciadas com brilho e sombra real (**proibido criar árvores novas com `IcosahedronGeometry` ou blocos quadrados!**).
- **`addCinemaBush(scene, x, z, scale, seed)`:** arbustos densos com galhos e 42 folhas curvas projetando sombras rendadas.
- **`addCinemaPottedPlant(scene, x, y, z, scale, seed)`:** vaso de terracota com terra e folhas tropicais nervuradas (ótimo perto de janelas para projetar sombra de folha na parede!).
- **`addCinemaFence(scene, x0, z0, x1, z1, h, color, seed)`:** cerca de tábuas individuais com frestas que deixam a luz solar filtrar em listras reais.

### Checklist de Mapa & Arquitetura (aplicar em TODO cenário novo)
1. **Arquitetura com profundidade real:** janelas sempre fundas (moldura externa + caixilho + vidro reflexivo + vista/bokeh fora — nunca um retângulo chapado na parede); rodapés, sancas, vigas, quinas sombreadas e portas com batente e maçaneta.
2. **Móveis com construção real:** pernas, molduras, bordas arredondadas (`RoundedBoxGeometry`), almofadas com tecido/estampa, objetos do dia a dia na escala certa (livros, luminária acesa, tapete, quadro com moldura, caneca, planta).
3. **Natureza orgânica:** grama `makeGrassPbr` + tufos 3D discretos, árvores `addCinemaTree`, arbustos `addCinemaBush`, variação de altura e cor, casas vizinhas ou colinas no horizonte com névoa suave.
4. **Iluminação direcional + sombras visíveis:** posicione plantas, cercas, pérgolas e janelas no caminho da luz lateral para projetar sombras bonitas no chão e nas paredes (evite luz chapada de frente!).
5. **Props heróis em alta qualidade:** formas torneadas (`LatheGeometry`) ou chanfradas (`RoundedBoxGeometry`), artes nítidas em canvas 1024px, `clearcoat` em cerâmica/plástico/chocolate/vidro e `metalness` real em cromados e alumínio.

---

## 4. Cuidados Técnicos (armadilhas que estragam o gráfico)
- **ZERO Z-fighting (nunca duas faces na mesma camada/coordenada!):**
  - Nunca coloque dois planos, tampas de cilindro ou caixas com o mesmo `y`, `x` ou `z` (ex.: tampa do vaso e terra no mesmo `y`, bordas/coping de piscina se cruzando nos cantos, tapete colado no piso, quadro/adesivo no mesmo plano da parede). Isso gera listras/triângulos piscando na textura.
  - Sempre deixe folga física real de **`>= 0,03` a `0,05` studs** entre superfícies paralelas; use **`openEnded: true`** em cilindros ocos (vasos, copos, jarras, baldes) com o conteúdo recuado abaixo da borda; nunca sobreponha peças de moldura/borda nos cantos (encoste sem cruzar!).
  - Em faixas/adesivos planos sobre outra superfície, além da folga física, use `polygonOffset: true` (`polygonOffsetFactor: -1, polygonOffsetUnits: -1`) quando necessário.
  - Inspecione vasos, cantos de piscina/deck, pisos, tapetes e quadros na prancha de revisão para garantir zero Z-fighting antes do render.
- **Nunca usar `sheenColor` branco puro em tecido escuro:** lava o roxo da jaqueta para lilás pastel. Sempre derive o `sheenColor` da cor do próprio tecido.
- **Nunca empilhar luz ambiente forte + `PointLight` frontal + `AgX`:** lava os pretos e faz tênis brancos estourarem no bloom. Mantenha `env.intensity` entre `0.30` e `0.46`, `hemi` entre `0.28` e `0.44` e `bloom.threshold >= 1.12`.
- **Nunca recolorir o Brian:** `cinemaAvatar: true` melhora textura/pele/brilho respeitando 100% a jaqueta roxa ES, o boné virado e a cor original da calça do personagem.
- **Rosto sempre legível e vivo:** em planos sentados/close, mantenha `headPitch` entre `0` e `5°` (acima disso a franja tampa os olhos) e evite props cruzando na frente do rosto.
- **Fluidez de movimento:** dê antecipação leve antes de saltos/empurrões, contraposto sutil de cabeça/tronco (3–4 quadros de atraso em relação aos braços) e mantenha `motionBlur: "off"` só em arremessos/cortes muito rápidos que precisam de leitura cirúrgica.
- **Sem perda de velocidade:** `CINEMA_*` + `PMREM` + `AgX` + `GTAO` renderiza um quadro `1080x1920` em ~12 s e um Short inteiro (`720x1280`, ~450 quadros) em ~1,5–2 min na GPU local (`--concurrency 1`).
