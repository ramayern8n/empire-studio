# Empire Studios studio

The working folder of Empire Studios: a code engine (Three.js + Remotion) that renders blocky Roblox-style videos, the cast, sets and effects, every video's project, the lessons learned, and the two Claude skills that drive it.

- `src/` engine, `data/` cast and registry data, `sfx/` sounds, `scripts/` tools, `projects/` one folder per video, `lab/` lessons and reports, `docs/` catalogue, registry and cost log.
- `skills/` the skills `empire-studios-story-video` (narrated story Shorts) and `empire-studios-funny-remix` (real clip + our Roblox version). The story skill's `template/` is not stored here: this repository is the engine.

## On a new PC
1. `git clone https://github.com/ramayern8n/empire-studio.git` (private: log in to GitHub when asked), open the folder.
2. First-time setup: `npm install`, Python venv with `requirements.txt` (see `skills/empire-studios-story-video/references/troubleshooting.md`).
3. Install the skills where Claude Code reads them: `python scripts/sync_skills.py from-repo` (copies `skills/` to `../.claude/skills/`).
4. After changing a skill: `python scripts/sync_skills.py to-repo`, then commit and push.
