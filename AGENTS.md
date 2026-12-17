# Roteamento de skills de vídeo (Empire Studios)

Nesta pasta (`Empire studio videos`), siga sempre esta prioridade:

1. **Padrão (estilo Empire Studios Roblox 3D):**
   - Clipe real viral para recriar/escalar/melhorar no estilo Roblox → **`empire-studios-funny-remix`**.
   - História narrada/legendada com o Brian e o elenco → **`empire-studios-story-video`**.
   - Se o usuário mandar um vídeo ou pedir para fazer/melhorar um vídeo sem citar outro estilo, assuma o estilo normal da Empire Studios.

2. **Apoio técnico (pode usar nos bastidores sem mudar o estilo):**
   - **`remotion-best-practices`**: boas práticas de Remotion, Three.js, áudio, legendas, efeitos e render.
   - **`motion-design`**: timing, curvas de easing, peso, princípios da Disney e coreografia (ignore sugestões do Creator MCP; renderizamos localmente).

3. **`cinetic` (sob demanda, nunca por padrão):**
   - Só use **`cinetic`** quando o usuário pedir explicitamente `cinetic`, ou pedir um vídeo no estilo editorial/motion graphics (launch film, demo de UI, tipografia cinética, vinheta/logo reveal, trailer de produto), ou quando você sugerir esse estilo e o usuário aprovar.
   - **Nunca** sobrescreva `empire-studios-funny-remix` ou `empire-studios-story-video` com o `cinetic`, nem aplique as restrições estéticas do `cinetic` (como "sem screen shake", "sem flash" ou "sem ALL CAPS") aos Shorts Roblox.

4. **Vídeos finais e Google Drive:**
   - Siga sempre as regras de `CLAUDE.md`: todo vídeo aprovado deve ser salvo via `python empire-studio/scripts/save_final.py <video.mp4> "Nome do Video" --social textos.json`.
   - **3 pastas, numeração independente e 3 arquivos de títulos separados:** o `save_final.py` separa automaticamente em `Shorts` (verticais até 60 s), `Historinhas` (verticais de ~2–3 min, > 60 s) e `Videos longos` (horizontais), cada pasta com sua própria contagem a partir do `001` (`001 - Nome.mp4`, `002 - ...`), e mantém **um arquivo de títulos separado por pasta em ordem numérica estrita** (`titulos - Shorts.txt`, `titulos - Historinhas.txt`, `titulos - Videos longos.txt`) com número, nome, títulos, descrições e tags/hashtags para YouTube, TikTok, Instagram e Snapchat. Passe o nome limpo em inglês (sem emoji, sem `-v1`, sem número manual); ao atualizar um vídeo já salvo, use o mesmo nome para manter o número original.
   - Nunca edite os arquivos `titulos - *.txt` nem copie/apague arquivos no Drive à mão sem o usuário pedir.

5. **Padrão Gráfico Empire Cinema 2.5 — Blender 5.2 Fotorrealista + Sculta Híbrido + Economia de Cota (OBRIGATÓRIO em TODO vídeo — Gemini, Claude e GPT):**
   - **LEITURA OBRIGATÓRIA (antes de produzir):** ler **`ESTADO-ATUAL-PROJETOS.md`** (handoff vivo com todos os vídeos feitos/em andamento, cenários `.blend`, elenco `glb/extras/viral`, criaturas `99 Noites`/pets, vozes e roteiros v4!), **`empire-studio/docs/empire-cinema-master-playbook.md`** e **`empire-studio/docs/empire-cinema-v2-blender.md`** — referências visuais: `Videos finais/Shorts/032 - Never Laugh At The Baby Cow.mp4` + benchmark Cinema 2.5 (`projects/brian_cinema25_test/brian_cinema25_test.mp4`).
   - **REGRA FIXA (nunca esperar o usuário pedir):** todo vídeo novo (Shorts, Historinhas e Vídeos Longos) DEVE ser renderizado no pipeline **`empire-studio-blender/` (Blender 5.2 + RTX 4060, `CYCLES` OptiX com `denoiser="OPTIX"` nos Shorts/clímax e `BLENDER_EEVEE` Raytracing nos longos, sempre `AgX - Punchy`)**.
   - **Estética obrigatória:** **SOMENTE os personagens são Roblox quadradinhos canônicos** (importados via `canonical_cast.py` de `cast/glb/*.glb` e **11 figurantes reutilizáveis** de `cast/extras/*.glb` via Collection Instancing + lip-sync travado por expressão `_talkE/_talkA/_blink` + `cc.enable_hair_motion(char)` para cabelo vivo + `ed.setup_cinema_compositor()` para Fog Glow Bloom & Chromatic Glitch). **TODO o resto do mundo é REALISTA:** HDRIs 2K CC0, texturas PBR 2K, árvores/vegetação 3D fotogramétricas reais, props/bosses detalhados em **Sculta** (`sculta.cmd` -> `assets/props/sculta/*.glb`, **5× menos tokens**!), Depth of Field e 3 camadas de profundidade.
   - **Proibido renderizar vídeo novo em Three.js/Remotion** (salvo pedido explícito). Three.js fica só para exportar `.glb` (`export_cast_glb.ts`); FFmpeg monta o clipe + render Blender + áudio estéreo.
   - **Economia de Cota Semanal & Zero Z-fighting:** sempre usar **Sculta primeiro** para props/bosses/máquinas, revisar **1 única prancha (contact sheet)** em vez de ler 8–12 PNGs soltos, usar re-renders cirúrgicos (`--only`/`--frames`), e sempre rodar `--mode board` antes do render 1080p.
   - **Biblioteca compartilhada permanente:** salvar sempre novos props em `assets/props/sculta/`, texturas/HDRIs via `download_polyhaven.py`, figurantes em `cast/extras/` e sets em `sets/` para beneficiar Gemini, Claude e GPT.
