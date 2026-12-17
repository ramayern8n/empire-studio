# Vídeos finais e Google Drive

Todo vídeo aprovado pelo usuário é salvo com o script abaixo, que **classifica automaticamente o vídeo em uma das 3 pastas, coloca o número sequencial independente daquela pasta no início do nome (`001 - Nome.mp4`, `002 - ...`)**, guarda em `Videos finais` e manda para o Google Drive (`G:\Meu Drive\Videos finais`), visto pelo amigo do usuário:

- **`Shorts`**: vídeos verticais curtos (até 60 s) — numeração própria (`001`, `002`, ...)
- **`Historinhas`**: vídeos verticais de historinha (~2 a 3 min, acima de 60 s) — numeração própria começando do `001` (`001`, `002`, ...)
- **`Videos longos`**: vídeos horizontais (16:9) — numeração própria começando do `001` (`001`, `002`, ...)

```
python empire-studio/scripts/save_final.py <video.mp4> "Nome do Video" --social textos.json
```

`textos.json` (UTF-8, tudo em inglês) é obrigatório para vídeo novo: `youtube_title`, `youtube_description`, `tiktok`, `instagram`, `snapchat`. O script grava em `Videos finais/posts.json` e gera **3 arquivos de títulos separados (um para cada pasta), cada um em ordem numérica estrita (`001`, `002`, `003`...)**:
- `titulos - Shorts.txt`
- `titulos - Historinhas.txt`
- `titulos - Videos longos.txt`
Cada arquivo traz índice numerado, nome do arquivo, título, descrição/tags do YouTube e legendas/hashtags de TikTok, Instagram e Snapchat; não edite esses `.txt` à mão.

- **Numeração sequencial automática por pasta:** passe só o nome limpo do vídeo em inglês (`"Nome do Video"`). O script detecta a pasta por orientação/duração (ou use `--folder Shorts|Historinhas|"Videos longos"` se precisar forçar), adiciona o próximo número daquela pasta no início do arquivo e atualiza automaticamente o arquivo `titulos - <Pasta>.txt` correspondente em ordem numérica. Ao reenviar um vídeo já salvo com o mesmo nome na mesma categoria, ele mantém o número original e substitui o arquivo.
- YouTube: título curto que dá curiosidade (até uns 60 caracteres, sem hashtag); descrição de 1 ou 2 frases e 4 hashtags numa linha nova (`#Shorts #roblox ...`).
- TikTok: legenda em tom de conversa (POV, pergunta) e até 5 hashtags específicas, sem `#fyp`.
- Instagram: frase que puxe comentário ou envio para um amigo e no máximo 5 hashtags.
- Snapchat: frase bem curta e 3 hashtags.
- Os textos descrevem o que acontece de verdade no vídeo.
- Só vídeo aprovado. Sem prévias nem versões de teste.
- Nome em inglês, Com Iniciais Maiúsculas, sem emoji e sem `-v1` (o número no início é colocado automaticamente pelo script).
- A saída precisa terminar com `Drive ok`. Se aparecer `WARNING`, rode o script com `--sync`; se continuar, avise o usuário.
- Não copie nem apague arquivos no Drive à mão sem o usuário pedir.

# Padrão Gráfico Empire Cinema 2.5 — Blender 5.2 Fotorrealista + Sculta + Handoff Multi-IA (rota Blender; a rota Código está no guia acima)

> **LEITURA OBRIGATÓRIA PARA TODAS AS IAs (Gemini, Claude e GPT — NUNCA começar do zero nem cair de volta para Three.js!):**
> 1. Leia **`ESTADO-ATUAL-PROJETOS.md`** na raiz da pasta para ver todos os vídeos já feitos/em andamento (`player2_ep1`, `player2_open`, `brian_cinema25_test`, Shorts `001–037`), cenários `.blend`, 19 cameos `cast/viral/`, criaturas/pets (`deer_99nights`, `owl_99nights`, `frost_dragon`), 13+ props Sculta, vozes aprovadas e **Roteiro v4** (`PLAYER-2-ROTEIRO-LEITURA.md`).
> 2. Siga **`empire-studio/docs/empire-cinema-master-playbook.md`** (Cinema 2.5: Sculta primeiro para props/bosses, `ed.setup_cinema_compositor()` Fog Glow + Glitch, `cc.enable_hair_motion()`, denoiser GPU `OPTIX`, 1 prancha única no QC e economia de 70–80% da cota semanal!).
> 3. **SOMENTE os personagens são Roblox quadradinhos canônicos; TODO o cenário, iluminação, céu, árvores, vegetação, calçadas, prédios, veículos e animais são REALISTAS (Poly Haven 2K PBR + modelos 3D fotogramétricos + Cycles OptiX / EEVEE Raytracing + AgX - Punchy)!**

- **Engine obrigatório:** `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe` via `empire-studio-blender/scripts/empire_director.py` (`CYCLES` OptiX `24–48 spp` + `OPENIMAGEDENOISE` em `1080×1920` para Shorts; `BLENDER_EEVEE` Raytracing para Historinhas e Vídeos Longos; sempre `AgX - Punchy` + Depth of Field real `f/2.8–f/5.0`). Three.js/Remotion é a **rota Código**, igual em elenco e muito mais rápida (Short 1080×1920 em ~2–3 min contra ~36 min no Blender). **Antes de cada vídeo escolha a rota** com `empire-studio/docs/escolher-rota-codigo-ou-blender.md` (regra: Mac e vídeos longos/Historinhas = Código; vidro, líquido, fogo, DOF e natureza realista = Blender; importantes = híbrido) e diga a escolha ao dono em 1 frase. FFmpeg faz montagem final e áudio nas duas.
- **Elenco 100% canônico intacto:** carregue Brian e o elenco SEMPRE via `canonical_cast.load_canonical_character()` a partir de `empire-studio-blender/cast/glb/*.glb` (exportados de `empire-studio/data/cast.json` com `npx tsx scripts/export_cast_glb.ts`), preservando mãos quadradas clássicas, roupas, boné `ES` e trocando as 26 expressões oficiais de `cast/faces_canonical/` com `set_canonical_face()`. Upgrade automático de shader (SSS na pele + micro-trama/sheen na cor do tecido).
- **Cenários, texturas e natureza REALISTAS (zero cenário de "blocos Roblox/Lego"):**
  - **HDRIs 360° reais 2K CC0 (Poly Haven)** em `empire-studio-blender/assets/hdris/` (céu com nuvens reais, luz solar física).
  - **Texturas PBR 2K reais CC0 (Poly Haven — Diffuse + Normal + Roughness + AO + Displacement)** em `empire-studio-blender/assets/textures/` para TODA superfície (pedra, calçada, tijolo, asfalto, grama, madeira, reboco). Baixe novas texturas CC0 com `empire-studio-blender/scripts/download_polyhaven.py` sempre que o cenário precisar e salve na biblioteca permanente!
  - **Vegetação, árvores e LOD realistas:** use SEMPRE árvores e folhagens 3D fotogramétricas reais CC0 (`jacaranda_tree`, `tree_small_02`, `shrub_01`, `grass_medium_01/02`, `fern_02`, `potted_plant_01`) com sombras rendadas reais e profundidade em 3 camadas (primeiro plano, plano médio detalhado, fundo/horizonte realista com DoF natural). **Proibido** árvores estilizadas de bolas/blocos ou pisos procedurais chapados!
- **Zero Z-fighting e QA visual rigoroso:** nunca deixe faces coplanares no mesmo plano (use folga real >= `1–2 cm` ou recorte físico real na malha), confira um **Look Board** (`--mode board`, 12–14 quadros-chave em `540×960`) antes do render final `1080×1920` para validar câmera, olhares, enquadramento, iluminação e zero clipping.
- **Evolução contínua:** salve todo novo cenário reutilizável em `empire-studio-blender/sets/*.blend`, novas texturas/HDRIs/modelos em `empire-studio-blender/assets/` e novos SFX em `empire-studio-blender/sfx/` e `empire-studio/sfx/`.

# Roteamento de skills de vídeo

- **Roteador (2026-12-17):** para QUALQUER vídeo, carregue primeiro a skill `empire-video` (em `.claude/skills/`): ela decide formato (`empire-format-historinha`, `empire-format-episode`, remix) e rota de render (Código ou Blender; a rota Roblox Studio foi descartada) e usa `empire-core` para regras comuns. As skills `empire-studios-*` abaixo continuam valendo como detalhe de remix e de elenco.
- **Padrão:** se o usuário mandar um clipe ou pedir um vídeo normal sem citar outro estilo, use `empire-studios-funny-remix` (clipe viral + versão Roblox) ou `empire-studios-story-video` (história narrada com o Brian).
- **Apoio técnico:** `remotion-best-practices` e `motion-design` (timing/easing/Disney; ignorar Creator MCP) podem apoiar nos bastidores sem mudar a identidade da Empire Studios.
- **`cinetic` (só sob demanda):** nunca ative por padrão nos Shorts Roblox e nunca imponha as regras editoriais do `cinetic` (sem shake/flash/ALL CAPS) sobre eles. Só use quando o usuário pedir explicitamente esse estilo (launch film, UI demo, tipografia cinética, vinheta/trailer editorial) ou aprovar uma sugestão sua.
