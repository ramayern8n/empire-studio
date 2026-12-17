# Empire Studios no Mac — montar tudo e continuar (criado em 17/12/2026)

> Este arquivo está no GitHub (`studio-root`). O chat do Claude/GPT do Mac começa **sem memória**: o contexto vem dos arquivos abaixo.

> **Guia completo (PDF, do zero, com MCPs, Blender e skills):** Drive pessoal Empire Studio Assets/mac-setup/GUIA-INSTALACAO-MAC.pdf (+ `mac-setup-pack.zip` com o instalador de skills). Ele substitui as seções 2 e 3 abaixo; o prompt de retomada da seção 5 continua valendo.

## 1. Onde está cada coisa

| O quê | Onde | Observação |
|---|---|---|
| Motor (Three.js legado/exportador de elenco), skills, docs, scripts de projeto, sfx leves | GitHub `ramayern8n/empire-studio`, branch **`main`** | Repositório **público** hoje. |
| `CLAUDE.md`, `AGENTS.md`, `ESTADO-ATUAL-PROJETOS.md`, pipeline Blender (scripts, `.sculta`, docs), roteiros (`ideias/`) | mesmo repositório, branch **`studio-root`** | Só arquivos leves (texto/código), 2 MB. |
| Backup da 2ª cópia de trabalho (10/12): `funny-dog-police`, `cityAvenue`, `vehicles` | mesmo repositório, branch `backup-copia-github-20261210` | Não está na `main`; juntar à mão se quiser. |
| Jogo **Mining Empire** | GitHub privado `PietroBomm/MiningEmpire`, branch **`codex/transferencia-20261216`** + Drive pessoal `RobloxProjetos/MiningEmpire/2026-12-16` | Siga o `LEIA_PRIMEIRO_MAC.md` dessa pasta/branch. |
| Jogo **Studio Empire** | Drive pessoal `RobloxProjetos/StudioEmpire/2026-12-16` (sem Git) | Tem `LEIA_PRIMEIRO_MAC.md`, `.rbxl` e zips com SHA256. |
| Arquivos pesados dos vídeos (`.blend`, `.glb`, texturas, HDRIs, renders, áudios pagos, mapas, personagens) | Drive pessoal **`Empire Studio Assets`** → `empire-studio-blender/` e `empire-studio/` | Copiar por cima das pastas locais (mesmos caminhos). |
| Vídeos finais e ganchos | Drive do estúdio → `Videos finais` | Só o PC roda `save_final.py`. |

## 2. Instalar no Mac (uma vez)

1. Ferramentas: Git, Node.js, Python 3, ffmpeg (`brew install git node python ffmpeg`) e **Blender 5.2** (build Apple Silicon).
2. Claude Code (ou Codex/Gemini) e login no GitHub.
3. Sculta: `npm install -g sculta-3d` (motor em Rust/WASM, roda no Mac; o comando é `sculta`, onde as skills dizem `sculta.cmd`). Registrar o MCP: `claude mcp add sculta -- sculta-mcp`.
4. Clonar, nesta ordem:
   ```sh
   git clone -b studio-root https://github.com/ramayern8n/empire-studio.git "Empire studio videos"
   git clone https://github.com/ramayern8n/empire-studio.git "Empire studio videos/empire-studio"
   ```
   (`empire-studio/` é ignorado pelo repositório da raiz; os dois repositórios convivem.)
5. Baixar do Drive pessoal `Empire Studio Assets` e **mesclar** nas pastas de mesmo nome (`empire-studio-blender/{cast,assets,sets,projects,sfx,renders}` e `empire-studio/{sfx,public,projects}`). Baixe só o que a tarefa pedir (os `.blend` têm 0,3–0,8 GB cada).
6. Skills: `mkdir -p ~/.claude/skills ~/.agents/skills && cp -R "Empire studio videos/empire-studio/skills/"* ~/.claude/skills/ && cp -R "Empire studio videos/empire-studio/skills/"* ~/.agents/skills/`
7. `cd "Empire studio videos/empire-studio" && npm install` (necessário para `export_cast_glb.ts`).

## 3. O que adaptar (não testado no Mac ainda — confira antes)

- Caminho do Blender nos scripts: Windows usa `C:\Program Files\Blender Foundation\Blender 5.2\blender.exe`; no Mac é `/Applications/Blender.app/Contents/MacOS/Blender`.
- Render: **OptiX não existe no Mac**. Usar `compute_device_type = "METAL"` e denoiser `OPENIMAGEDENOISE`. Bem mais lento que a RTX 4060 (≈5,7 s/frame no PC).
- Scripts `.ps1` (HUDs, render em segmentos): instalar `pwsh` (`brew install powershell`) ou converter para `.sh`. Os HUDs usam `System.Drawing`, que não existe no Mac: trocar por Python/Pillow.
- Sculta MCP: o caminho permitido para jogos no Windows é `~/Documents/RobloxProjetos`; no Mac ajuste a pasta.

## 4. Divisão de trabalho PC × Mac

- **Mac (mais lento):** roteiros, bíblias, cenários e props (Sculta), Look Boards de poucos quadros, Shorts curtos; 1 vídeo longo pode renderizar a noite toda.
- **PC (RTX 4060):** renders pesados, `save_final.py`, Drive do estúdio.
- Ao terminar no Mac: atualizar `ESTADO-ATUAL-PROJETOS.md`, `git add -A && git commit && git push` nos dois repositórios, e subir os arquivos pesados novos para o Drive pessoal. No PC: `git pull` nos dois e baixar o que faltar.

## 4b. Rota de render no Mac: só Código (17/12/2026)

- **No Mac todo vídeo sai pela rota Código** (Remotion + Three.js, Chrome headless em Metal). Short 1080×1920 em ~2–3 min, mesmo elenco canônico do Blender (`empire-studio/data/cast.json` é a fonte). Guia de escolha e números medidos: `empire-studio/docs/escolher-rota-codigo-ou-blender.md`.
- Blender no Mac só para **cenário e props** (Sculta/.blend) e look boards pequenos; render pesado de Blender fica no PC.
- A rota "Roblox Studio em tempo real" foi **descartada** pelo dono em 17/12/2026: só existem Código e Blender. Ignore a skill `empire-route-studio`.
- As skills de roteamento (`empire-video`, `empire-core`, `empire-format-historinha`, `empire-format-episode`) vêm no clone `studio-root`, na pasta `.claude/skills/`; o Claude Code as carrega sozinho dentro de "Empire studio videos". Para qualquer vídeo, comece por `empire-video`.
- Cada vez que for começar um vídeo: escolha a rota e diga ao dono em 1 frase (no Mac, a resposta é sempre Código).

## 5. Prompt para colar no Claude do Mac

```
Você vai continuar o trabalho do meu estúdio (Empire Studios: vídeos em Blender + jogos Roblox). Este chat começa sem memória; reconstrua o contexto assim.

1. Leia primeiro, na pasta "Empire studio videos": empire-studio-blender/docs/MAC-SETUP.md, CLAUDE.md, AGENTS.md, ESTADO-ATUAL-PROJETOS.md, empire-studio/docs/escolher-rota-codigo-ou-blender.md e empire-studio/docs/empire-cinema-master-playbook.md. Para qualquer vídeo, carregue primeiro a skill empire-video (.claude/skills). Se ainda não clonou, o MAC-SETUP.md explica como (GitHub ramayern8n/empire-studio: branch studio-root na raiz e main em empire-studio/).
2. Instale as skills de empire-studio/skills/ em ~/.claude/skills e ~/.agents/skills (empire-studios-funny-remix, empire-studios-story-video, sculta) e o Sculta (npm i -g sculta-3d).
3. Os jogos: Mining Empire = GitHub privado PietroBomm/MiningEmpire, branch codex/transferencia-20261216 (leia LEIA_PRIMEIRO_MAC.md). Studio Empire = Drive pessoal, RobloxProjetos/StudioEmpire/2026-12-16 (leia LEIA_PRIMEIRO_MAC.md). Arquivos pesados dos vídeos = Drive pessoal "Empire Studio Assets". Vídeos finais = Drive do estúdio "Videos finais".
4. Depois de ler, me diga em até 10 linhas: o que está em andamento (speed_balloon aguarda minha aprovação; speed_tea_prank sem render e sem voz do Speed), o que depende de mim e o que dá para fazer neste Mac.

Regras: neste Mac todo vídeo sai pela ROTA CÓDIGO (Remotion + Three.js, elenco Roblox canônico idêntico); Blender só para cenário e props, e render pesado de Blender fica no PC. A rota Roblox Studio foi descartada. Antes de cada vídeo diga a rota em 1 frase. Modele props no Sculta primeiro (liste assets/props/sculta antes). Revise em uma prancha só. Nunca gaste ElevenLabs sem estimar, informar o custo e eu dizer "sim". Só salve vídeo aprovado, com save_final.py (só no PC). Este Mac renderiza em Metal, bem mais devagar: faça roteiros, cenários, props e Shorts curtos; renders longos só à noite e me avisando; renders pesados ficam para o PC. Antes de commit/push, me pergunte. No fim de cada sessão atualize ESTADO-ATUAL-PROJETOS.md e faça push para o PC e o Mac ficarem iguais.
```
