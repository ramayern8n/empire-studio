"""Keeps the Empire Studios skills in step with this repository.
The skills are used from  <parent of the studio>/.claude/skills/  (where Claude Code reads them); the repository keeps a copy in skills/.
The story skill's template/ (a copy of the engine) is NOT stored in the repository: the repository IS the engine.
usage (from the studio folder):
  python scripts/sync_skills.py to-repo     # after changing a skill: copy .claude/skills/* into skills/  (then commit)
  python scripts/sync_skills.py from-repo   # on a new PC after git clone: install skills/* into ../.claude/skills/ (open Claude Code in the PARENT of the studio folder)
  python scripts/sync_skills.py from-repo --user   # or install them for the user (~/.claude/skills), so they work from any folder"""
import os, sys, shutil
here = os.path.dirname(os.path.abspath(__file__)); studio = os.path.dirname(here)
repo_skills = os.path.join(studio, "skills"); live = os.path.join(os.path.dirname(studio), ".claude", "skills")
if "--user" in sys.argv: live = os.path.join(os.path.expanduser("~"), ".claude", "skills"); sys.argv.remove("--user")
SKIP = {"empire-studios-story-video": {"template"}}
def copy(src, dst, skill):
    for name in os.listdir(src):
        if not os.path.isdir(os.path.join(src, name)) or not name.startswith("empire-studios-"): continue
        out = os.path.join(dst, name)
        if os.path.isdir(out):
            for sub in os.listdir(out):   # replace everything except the folders this skill keeps out of the repository
                if sub in SKIP.get(name, set()): continue
                p = os.path.join(out, sub); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
        shutil.copytree(os.path.join(src, name), out, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", *SKIP.get(name, ())) if skill else shutil.ignore_patterns("__pycache__"))
        print("copied", name, "->", dst)
if len(sys.argv) != 2 or sys.argv[1] not in ("to-repo", "from-repo"): sys.exit(__doc__)
if sys.argv[1] == "to-repo": os.makedirs(repo_skills, exist_ok=True); copy(live, repo_skills, True)
else: os.makedirs(live, exist_ok=True); copy(repo_skills, live, False)
