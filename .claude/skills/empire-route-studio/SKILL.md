---
name: empire-route-studio
description: Rota de render da Empire Studios no Roblox Studio (Luau + MCP do Studio + gravação em tempo real). Use quando o vídeo for Historinha, Episódio longo ou qualquer cena com magia, luz, partículas e muitos planos, ou quando o trabalho for no Mac. Cobre conexão MCP, preparo do Studio, construção de cenário por Luau, elenco R15, câmera por shot list, gravação, pós em ffmpeg e armadilhas já medidas.
---

> **ROTA DESCARTADA (17/12/2026).** O dono recusou o Roblox Studio: o visual fica feio e o vídeo de referência não foi feito nele. NÃO use esta skill. Fica só como registro técnico.


# Rota Studio — Roblox Studio como motor de cinema (piloto, 2026-12-17)

**Por quê:** o vídeo de referência que o dono analisou (escola de magia, 2:28) é Roblox Studio com pós. Luz Future, sombra, bloom, DOF e partículas rodam em **tempo real**: 1 min de cena grava em ~1 min, contra ~5,7 s por quadro no Cycles. Roda no Mac. Custo de render zero.

## 1. Conexão (uma vez)
1. No Studio: **Assistant → … → Manage MCP Servers → Enable Studio as MCP server** (indicador verde).
2. Claude Code, Windows: `claude mcp add Roblox_Studio -- cmd.exe /c "%LOCALAPPDATA%\Roblox\mcp.bat"` · Mac: `claude mcp add Roblox_Studio -- /Applications/RobloxStudio.app/Contents/MacOS/StudioMCP`. Vale a partir da próxima sessão.
3. **Sem o MCP registrado**, use o cliente de reserva `empire-studio/scripts/studio_mcp.py` (fala com `mcp.bat` por stdio): `python studio_mcp.py list | schema <tool> | call <tool> '<json>'`. Imagens vêm salvas em `cap_*.png`.
4. Toda chamada leva `studio_id` (`call list_roblox_studios`). **Nunca abra o Studio pelo computer-use** (roda o instalador e fecha o Studio aberto). Peça ao dono para abrir.
5. `execute_luau` em `Edit` **altera o lugar de verdade**. Confirme que o `studio_id` é o lugar certo (o dono tem `mapaempirestudios.rbxl`; o lugar de vídeo é separado).

## 2. O que foi VERIFICADO (17/12/2026, RTX 4060, Studio em pt-BR)
- `execute_luau` cria cenário, luzes, pós-efeitos (Atmosphere, Bloom, DepthOfField, ColorCorrection, SunRays) e um R15 (`Players:CreateHumanoidModelFromDescription`). `screen_capture` (exige `capture_id`; aceita `camera_position` e `look_at_position` como **arrays** `[x,y,z]`) devolve a imagem.
- `video_capture` (`datamodel_type:"Client"`, só durante playtest via `start_stop_play`) grava MP4 H.264 **com o áudio do jogo**, ~12 Mbps. Devolve caminhos em `%LOCALAPPDATA%\Roblox\tmp-capture-storage\mcp\<id>\` (vídeo, `manifest.json`, `pts.json`). **Copie para fora logo** (é pasta temporária).
- **A resolução do vídeo é a do viewport** (teste: 1904×800). **A taxa é variável** (~30 fps médio): sempre converta com `ffmpeg -vf fps=30` (ou `-fps_mode cfr`).
- `Lighting.Technology` **NÃO é editável por script** (erro de capability). O dono troca à mão: Explorer → Lighting → Technology = **Future**. Sem isso a luz sai "Voxel" e sem sombra suave.
- O Studio traz tools úteis: `generate_animation` (texto → animação R15), **`generate_animation_from_video`** (MP4/MOV → KeyframeSequence: promissor para os remixes de clipe viral), `auto_setup_avatar` (modelo estático → R15), `generate_avatar`, `generate_material`, `generate_scene`, `generate_mesh`, `search_asset`/`insert_asset`. Marque o que usar como **não testado** até rodar.

## 3. Fluxo de um vídeo (dados → imagem)
1. **Entrada:** `shots.json` + `words.json` + `narration.wav` vindos do formato (`empire-format-historinha`).
2. **Studio preparado:** lugar de vídeo com Technology=Future, grade de cor e pós por *look* (função Luau `applyLook("golden"|"night"|"torchlit")`). Guarde o lugar em `empire-studio/studio/<serie>.rbxl` (fonte de verdade para o Mac).
3. **Cenário:** função Luau por set (`buildAcademyHall()`), chamada por `execute_luau`; props de `.glb` Sculta entram por `rbx-import-asset` (upload exige permissão do dono) ou ficam em Part/Neon. Reuse sets entre episódios.
4. **Elenco:** R15 por `HumanoidDescription` (cabelo, roupa, cara = decal) com a mesma identidade do `data/cast.json`: **Brian sempre roxo com o símbolo ES e boné para trás**. Faça uma ficha de cada personagem em um quadro antes de usar (refinement-loop).
5. **Câmera por dados:** um LocalScript lê `shots.json` (posição, alvo, FOV, tween, duração, DOF) e corta/tween na hora certa; expressões e gestos trocam na palavra que os motiva (`words.json`). Cortes a cada 1–3 s.
6. **Gravar:** `start_stop_play` → `video_capture` start → o script roda → stop. Uma tomada por cena (30–60 s) para refazer barato.
7. **Pós (ffmpeg/Remotion):** `fps=30`, junta as tomadas, legenda palavra por palavra a partir de `words.json`, SFX, música só em cena-chave, voz do Brian. Salve com `save_final.py`.

## 4. Formato vertical (9:16) e 16:9 — ponto ainda ABERTO
A gravação segue o viewport. Para 1080×1920 e 1920×1080 preciso de viewport nessas proporções (Device Simulator, `rbx-device-simulator-lua`, ou janela redimensionada). **Teste antes do primeiro vídeo**: grave 3 s em cada proporção e meça com `ffprobe`. Plano B: gravar 16:9 grande e recortar o centro; a câmera já enquadra com margem.

## 5. Armadilhas
- Rig sem `HumanoidDescription`/`BodyColors` sai **preto**.
- O lugar novo traz a plataforma de spawn; apague no preparo.
- Mudanças feitas durante o play somem ao parar; construa em `Edit`.
- Backdoors em modelos da loja: inspecione scripts antes de manter.
- Pare sempre o play ao terminar (`start_stop_play` false).
- Conteúdo gerado por IA do Studio (`generate_*`) pode gastar cota/Robux: pergunte antes.

## 6. Comparar com a referência
Antes de aprovar um look, monte uma prancha 1 quadro Studio × 1 quadro de referência do dono e mostre. Checklist do que deu qualidade ao vídeo de referência: paleta de 2 cores (azul-marinho + dourado) com acento quente, closes com fundo desfocado, cortes de 1–3 s, efeitos com brilho forte, rosto expressivo, legenda palavra a palavra.
