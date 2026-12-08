# Empire Studios: estúdio de vídeos em código

Pasta de trabalho da Empire Studios: um motor em código (Three.js + Remotion) que renderiza vídeos no estilo Roblox, o elenco (Brian, Nana, Josh, Kyle...), cenários e efeitos, a pasta de cada vídeo, as lições aprendidas e as **duas skills do Claude** que conduzem o trabalho.
*(English summary at the bottom.)*

## Status das skills

| Skill | Para quê | Status |
|---|---|---|
| `empire-studios-funny-remix` | Short vertical de 13 a 20 s: clipe real viral + a mesma cena recriada no mundo Roblox com UMA escalada absurda e close final do Brian | **PRONTA PARA USO.** Validada de ponta a ponta no piloto "FIYAA" (fogo no restaurante hibachi). Dá para usar em vários clipes. Ponto fraco conhecido: o efeito de fogo |
| `empire-studios-story-video` | Short de história narrada, com legendas, estrelando o Brian | **EM CONSTRUÇÃO. Ainda não 100 % testada.** Foi atualizada com o ciclo de refinamento, o elenco completo e o catálogo novo, mas nenhuma história foi produzida com o elenco novo, cabelos e torsos novos. A próxima história real é o teste. Use sabendo que podem aparecer falhas, e registre-as em `lab/lessons.md` |

## Estrutura
- `src/` motor · `data/` elenco e dados · `sfx/` sons · `scripts/` ferramentas · `projects/` uma pasta por vídeo · `lab/` lições e relatórios · `docs/` catálogo, registro, custos · `library/` biblioteca visual (página `library/index.html`).
- `skills/` as duas skills. A pasta `template/` da skill de histórias não fica aqui: este repositório já é o motor.

## Como baixar e usar (passo a passo, Windows)

### 1. Acesso
O repositório é **privado**. Quem for usar precisa de uma conta no GitHub e de um convite do dono (Settings → Collaborators → Add people). Aceite o convite que chega por e-mail.

### 2. Instale os programas (uma vez)
- **Git**: https://git-scm.com/download/win
- **Node.js** (versão LTS): https://nodejs.org
- **Python 3.11 ou mais novo**: https://www.python.org/downloads (marque "Add python.exe to PATH")
- **ffmpeg** (precisa estar no PATH): no PowerShell, `winget install Gyan.FFmpeg`; feche e abra o terminal depois
- **Claude Code** (app desktop ou CLI) com a sua conta

### 3. Baixe o estúdio
Use esta estrutura de pastas, igual à do dono (o Claude Code é aberto na pasta de fora):
```powershell
mkdir "$HOME\Documents\Empire Studio"
cd "$HOME\Documents\Empire Studio"
git clone https://github.com/ramayern8n/empire-studio.git
cd empire-studio
```
O Git abre uma janela para entrar no GitHub: entre na **sua** conta e autorize.

### 4. Prepare o motor (uma vez, 5 a 10 minutos)
```powershell
npm install
npm install-scripts approve esbuild
npm rebuild esbuild
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```
O primeiro render baixa um navegador interno (cerca de 130 MB) e deixa tudo pronto. Se algum comando acusar erro, veja `skills/empire-studios-story-video/references/troubleshooting.md`.

### 5. Instale as skills
```powershell
python scripts/sync_skills.py from-repo
```
Isso copia as skills para `Documents\Empire Studio\.claude\skills`. Depois **abra o Claude Code na pasta `Empire Studio`** (a de fora, não a `empire-studio`). Para usá-las de qualquer pasta, rode `python scripts/sync_skills.py from-repo --user`.

### 6. Use
No Claude Code, escreva em português, por exemplo:
- "Faz um funny remix deste clipe" e anexe o vídeo (a skill de remix dispara sozinha);
- "Faz um vídeo de história" (skill de histórias, em construção).

A skill pergunta, mostra o roteiro e as folhas de refinamento e espera a sua aprovação em cada etapa.

### 7. Trabalhar em dupla sem se atrapalhar
- Antes de começar: `git pull`. Ao terminar: `git add -A`, `git commit -m "o que mudou"`, `git push`.
- Os renders ficam no PC de quem renderizou (`out/` não vai para o GitHub); passe o vídeo pronto por fora.
- Mudou uma skill? Rode `python scripts/sync_skills.py to-repo` antes do commit. Baixou uma skill nova? Rode `from-repo` de novo.
- Combinem quem mexe em quê para evitar conflito nos mesmos arquivos.
- A placa de vídeo faz diferença: no PC do dono (placa de 1 GB) os renders com fogo usam `--concurrency 1`; num PC melhor dá para usar mais.

---

## English summary
Code-driven video studio (Three.js + Remotion) with two Claude skills in `skills/`. **`empire-studios-funny-remix`: ready to use** (proven on the FIYAA pilot; known weak point: the fire effect). **`empire-studios-story-video`: under construction, not yet fully tested** with the new cast, hair, torsos and the refinement loop. Setup: install Git, Node.js, Python 3.11+, ffmpeg and Claude Code; `git clone` the repository (private, needs an invitation) next to an outer folder; `npm install`, create the Python venv; `python scripts/sync_skills.py from-repo` to install the skills; open Claude Code in the outer folder.
