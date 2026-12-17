# Escolher a rota do vídeo: Código (Three.js + Remotion) ou Blender 5.2

> Criado em 2026-12-17. Vale para qualquer IA (Claude, GPT, Gemini). **Antes de começar um vídeo, escolha a rota aqui e diga a escolha ao dono em 1 frase.** O elenco é o mesmo nas duas rotas (`data/cast.json` é a fonte; o Blender usa os `.glb` exportados dele), então Brian e o resto ficam idênticos.

## 1. Números medidos (PC do dono, RTX 4060, 17/12/2026)

| | Rota Código (Remotion + Three.js) | Rota Blender 5.2 (Cycles OptiX) |
|---|---|---|
| Resolução de saída | 720×1280, ou **1080×1920 só com `--scale=1.5`** (sem mexer no vídeo) | 1080×1920 |
| Tempo medido | 45 quadros 1080×1920 em **18 s** (inclui ~10 s de preparo) → Short de ~400 quadros em **~2–3 min** | `speed_balloon`: 378 quadros em **~36 min** (≈5,7 s/quadro) |
| Look board (12–14 quadros) | ~70 s | ~25–35 s na GPU, mas só com a GPU livre |
| Ocupa a GPU | Sim, mas por poucos minutos | Sim, por meia hora ou mais: bloqueia o resto |
| Roda no Mac | **Sim, nativo** (Chrome headless usa Metal; Node e ffmpeg via brew) | Só em Metal, bem mais lento; renders pesados ficam para o PC |
| Custo de renderizar de novo | Quase nada: refaz a cena inteira a cada ajuste | Alto: só vale re-render cirúrgico (`--only`, `--frames`) |

Medição feita com `funny-grandpa-ramp` (look `CINEMA_DAY`, cena simples). Cenas com fogo ou muitas partículas custam mais (o piloto do fogo levou ~1,5–2,5 min para 375 quadros numa placa de 1 GB; na RTX 4060 deve ser menor, mas não foi medido).

## 2. Onde cada rota ganha em qualidade

**Código ganha ou empata** quando a cena é: personagens + cenário opaco + props simples, luz direcional com sombra, bloom, AgX, texturas PBR, motion blur, câmera com movimento. É o caso da maioria das piadas de Short. O quadro 1080p do `grandpa-ramp` mostra isso: sombras, madeira PBR, mar, motion blur e roupa com relevo.

**Blender ganha** quando o plano depende de:
- vidro, bolha, líquido, gel, balão translúcido (refração e transmissão de verdade);
- profundidade de campo real em close (olhos, rosto, objeto herói);
- natureza fotogramétrica Poly Haven (árvores, grama, folhagem densa) e HDRI real de céu;
- fumaça, fogo e volumétricos com cara de filme;
- cabelo com física, rim light cinematográfico, "despertar do sistema" (olhos emissivos + Fog Glow).

## 3. Regra de escolha (use na ordem)

1. **Vai ser feito no Mac?** → Código. (Blender no Mac só para cenário/props/roteiro.)
2. **É vídeo longo ou Historinha (muitos planos, 2–10 min)?** → Código para o corpo do vídeo. Blender só em 1–3 planos herói (abertura, clímax), se valerem.
3. **A graça do Short depende de vidro, líquido, fogo, DOF ou natureza realista?** → Blender.
4. **É uma piada simples (queda, empurrão, objeto opaco, reação)?** → Código a 1080p.
5. **Dúvida?** → Faça o look board nas duas rotas só se custar menos de 5 min; senão Código. Se o board em código já mostra o que a piada precisa, ficou decidido.
6. **GPU ocupada por outro render?** → Código (leva minutos, não trava ninguém) ou espere.

**Rota híbrida (a melhor para vídeos importantes):** monte o vídeo inteiro em código (timing, câmera, som, legendas) e troque por Blender só os 1–3 planos que precisam. Junte no `ffmpeg` com o mesmo fps (30) e o mesmo tamanho (1080×1920). Como o elenco e o áudio são os mesmos, o corte não denuncia a troca. Use o look `CINEMA_*` correspondente e a mesma lente.

**Previz em código:** mesmo quando o final é Blender, rode o roteiro em código primeiro (minutos) para aprovar timing, enquadramento e piada. Só depois gaste a GPU do Blender.

## 4. Como renderizar na rota Código

```powershell
# Short 1080x1920 (padrão novo). Roda de dentro de empire-studio.
.venv\Scripts\python scripts\render_parts.py projects\<nome> out\<nome>.mp4 --size 500 --concurrency 2 --scale 1.5
```
- `--scale 1.5` sobre um projeto 720×1280 dá 1080×1920. Use `--concurrency 1` em cenas pesadas (fogo, enxame) ou placa de 1 GB.
- Look board: `scripts/remix_board.sh projects/<nome>`.
- Use SEMPRE looks `CINEMA_*`, texturas de `src/engine/tex/pbr.ts` e o kit de `src/engine/sets/cinemaProps.ts` (ver `empire-cinema-graphics.md`).
- Regras de vídeo final, `save_final.py` e `textos.json` não mudam.

## 5. Backlog para subir a qualidade da rota Código (ainda NÃO feito)

Ordem sugerida, da maior melhoria para o menor custo:
1. **Render a 1080p por padrão** (feito agora via `--scale`).
2. **FEITO (teste 17/12): HDRI real do Poly Haven.** Look `CINEMA_DAY_HDRI` (céu com nuvens reais + luz de ambiente). Qualquer look aceita `env: { hdri: "arquivo.exr", background: true, intensity: 0.45 }` em `lookOverrides`; os `.exr` ficam em `public/hdri/` (3 copiados: `kloofendal…puresky`, `hausdorf_meadow`, `kiara_interior`). Cuidado: intensidade 0.9 apagou a sombra do chão; use ~0.45. Um quadro 720p leva ~15 s (inclui carregar o `.exr`). Os `.hdr`/`.exr` já estão em `empire-studio-blender/assets/hdris/`; copiar 3–5 para `public/` e carregar com `RGBELoader`. Mesmo céu e mesma luz nas duas rotas.
3. **Props Sculta (`.glb`) dentro do código** com `GLTFLoader`: uma biblioteca de props para as duas rotas (hoje são 47 props só para o Blender).
4. **Profundidade de campo opcional** (`BokehPass`) só para closes, ligada por plano.
5. **Pós igual ao Cinema 2.5** (aberração cromática leve + grão fino) para os cortes híbridos combinarem.
6. **Texturas Poly Haven 2K** (`assets/textures/`) nos materiais PBR do código, no lugar das procedurais, nos sets que mais se repetem.
7. **Teste lado a lado:** mesma cena nas duas rotas, mesma câmera, e o dono escolhe. Serve para calibrar esta tabela.

Limites que a rota Código não vai vencer: refração/vidro de verdade, volumétricos e fotogrametria densa. Para esses planos, Blender.

## 6. Teste real: paper_burger na rota Código (17/12/2026)

Mesmo roteiro e mesmos 10 planos do `paper_burger` em Blender, refeitos em código: `projects/paper-burger-code/make_final.py` (`python projects/paper-burger-code/make_final.py`, depois `render_parts.py ... --scale 1.5`).
- **Tempo:** 300 quadros em 1080×1920 em **~48 s** (Blender estimado 25–30 min). Look board de 20 quadros: 20 s.
- **Montagem:** clipe real + render, com o mesmo áudio 3D de 0 créditos (`public/paper-burger_roblox_audio.wav`). Resultado: `out/paper_burger_CODE_route.mp4` (13,5 s). Não aprovado, não salvo em Videos finais.
- **Peças novas do engine (reutilizáveis):** efeito `glb` (props Sculta `.glb` em `public/props/`, com `keys`, `handOf`, `showFrom/hideFrom`), cenário `burgerStand`, look `CINEMA_DAY_HDRI`.
- **Escala:** Brian (`scale 1`) tem ~7,9 studs de altura no engine; use `scale: 0.7` no Brian e props Sculta com `scale` 3,57 studs por metro.
- **Falta para ficar igual ao Blender:** o gato e a placa não aparecem nos enquadramentos, a tira de papel não sai da boca (falta `mouthOf` no efeito glb), o cartão cobre o rosto no plano 4, o fundo do poster é preto chapado e não há profundidade de campo. Luz e textura ficam mais planas que no Blender.

## 7. Por que o teste ficou ruim perto do vídeo de referência (análise dos quadros, 17/12/2026)

Referência: `empire-studio-blender/projects/paper_burger/ref/sheetA.png` e `sheetB.png` (Roblox part do clipe original). O que ele tem e o nosso teste não tinha:
1. **Texturas de foto nos itens principais:** hambúrguer, cartão e pôster parecem fotografia de verdade (queijo derretido, gergelim, sombra). O nosso era desenho vetorial chapado. É a maior diferença de "cara de filme".
2. **Atuação nas mãos e no rosto:** segura o hambúrguer com as duas mãos, inclina a cabeça, olho espremido na mordida, tira de papel pendurada na boca, olhar de lado e sorriso de canto em passos. O nosso só trocava o cartão (nem mordia).
3. **Luz de fim de tarde:** sol baixo e quente, sombras longas e duras, contraste forte e cor tratada. O nosso era sol de meio-dia, claro e plano.
4. **Câmera:** closes bem fechados com fundo desfocado (profundidade de campo), motion blur no hambúrguer voando, cortes curtos. O nosso quase não tinha desfoque.
5. **Detalhe de superfície:** calçada de tijolo em espinha de peixe, jeans costurado, pele com grão fino, cabelo com brilho.

Não dá para saber só pelos quadros se ele usou Blender ou Roblox Studio com pós-processamento. Não importa: todos esses ingredientes dá para reproduzir em código.

**Conclusão:** o problema do teste foi mais de ATUAÇÃO, TEXTURA e LUZ do que da rota. Plano em ordem:
1. Gerar as texturas de foto dos itens principais com geração de imagem (hambúrguer, pôster, embalagem) e usar nos props.
2. Look novo de código "golden hour": sol baixo, sombra longa, HDRI de entardecer, grade de cor, grão fino e profundidade de campo (`BokehPass`) por plano.
3. Clipes de atuação novos: segurar com as duas mãos, morder (cabeça + mandíbula + tira de papel), puxar o adesivo, empurrão do pão.
4. Refazer o `paper_burger` com isso e comparar quadro a quadro com a referência.

## 8. Teste 2 do paper_burger: v3 golden hour (2026-12-17)

O que mudou no motor: efeito `img` (foto plana como cartão, texturas em `public/tex/`), pôster com foto no `burgerStand` (`tex`), look `CINEMA_GOLDEN` (sol baixo quente, sombra longa, grão), `post.grain` e `post.dof` (`BokehPass`) por plano via `lookOverrides`, clipes `burgerBite/Chew/Show/EyeSide/Pull/Pat`. O áudio é o original inteiro (`ref/src.webm`, 48 kHz) por cima do clipe real (3,47 s) + render.
Resultado: `out/paper_burger_CODE_route_v3_golden_hour.mp4` (13,42 s). Render de 300 quadros em 1080x1920 levou 0,6 min.
Ainda fraco: foto de hambúrguer é o render do Blender (não foto real), pele sem grão de poro, mordida é só troca de cartão com a cabeça indo até ele, tira de papel na boca depende do `mouthOf`.

Atualização v3 (final do dia): emenda clipe real + render refeita com `filter_complex concat` (o `concat` demuxer travava no último quadro do clipe real). Furo do pôster em papelão sombreado, pedaço de papel estampado na boca (`paper_bit.png`), gato e placa no enquadramento do plano 1, pedaço de pão na mordida (`bun_chunk.png`, quase não aparece atrás da cabeça). `glitch_check`: 1 blip no quadro 87 (plano 4), pequeno. Falta: mordida que arranca pedaço de verdade, grão de poro na pele.

## 9. Refeito v4 (2026-12-17): ver o original ANTES de montar

Erro do v3: o cartão plano do roteiro antigo tapava o rosto e cada plano reiniciava a pose. No original (quadro a quadro, 5 fps) ele segura um hambúrguer 3D sobre papel, morde uma vez com a boca aberta e fica com uma tira listrada pendurada na boca. Regra: antes de refazer um remix, gerar a folha do trecho original (`ffmpeg -vf fps=5,tile`) e a lista de picos do áudio; encaixar a ação nos picos. v4: um único clipe `burgerSeq` contínuo (planos seguintes entram com `at` negativo), `glb` com `wrap` (papel) e `bite` (recorte por plano), tira `strip_stripes.png`. Áudio: mordida suave ~4,3 s, mastigada forte 5,7 a 6,0 s, resto é foley (whoosh, batida), não fala. Saída: `out/paper_burger_CODE_route_v4_3d_burger.mp4`.
