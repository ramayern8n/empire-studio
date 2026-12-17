"""Empurra arquivos Luau para o Roblox Studio pelo MCP (fonte de verdade = arquivos em disco).

  python studio_push.py script <ReplicatedStorage|StarterPlayer.StarterPlayerScripts|...> <Class> <Name> <file.lua>
        cria/atualiza um Script/LocalScript/ModuleScript com o codigo do arquivo
  python studio_push.py run <file.lua> [Edit|Client|Server]
        executa o arquivo no Studio (Edit altera o lugar de verdade)
  python studio_push.py eval "<luau>" [Edit|Client|Server]

Escolhe o studio com a variavel STUDIO_ID (senao usa o primeiro de list_roblox_studios).
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio_mcp import Client


def _studio_id(c):
    sid = os.environ.get("STUDIO_ID")
    if sid:
        return sid
    r = c.req("tools/call", {"name": "list_roblox_studios", "arguments": {}})
    return json.loads(r["result"]["content"][0]["text"])["studios"][0]["id"]


def _long_bracket(src):
    n = 0
    while ("]" + "=" * n + "]") in src:
        n += 1
    return "[" + "=" * n + "[", "]" + "=" * n + "]"


def run_code(c, sid, code, dm="Edit", timeout=600):
    r = c.req("tools/call", {"name": "execute_luau", "arguments": {
        "studio_id": sid, "datamodel_type": dm, "code": code}}, timeout=timeout)
    res = r.get("result") or r.get("error")
    out = []
    for part in (res.get("content") or []) if isinstance(res, dict) else []:
        if part.get("type") == "text":
            out.append(part["text"])
    return "\n".join(out) if out else json.dumps(res)[:2000]


def put_script(c, sid, parent_path, cls, name, src):
    o, cl = _long_bracket(src)
    code = f"""
local parent = game
for part in string.gmatch("{parent_path}", "[^%.]+") do parent = parent:FindFirstChild(part) or parent:GetService(part) end
local s = parent:FindFirstChild("{name}")
if s and s.ClassName ~= "{cls}" then s:Destroy() s = nil end
if not s then s = Instance.new("{cls}") s.Name = "{name}" s.Parent = parent end
s.Source = {o}{src}{cl}
return "ok {name} "..#s.Source
"""
    return run_code(c, sid, code)


if __name__ == "__main__":
    c = Client()
    try:
        sid = _studio_id(c)
        cmd = sys.argv[1]
        if cmd == "script":
            _, _, parent, cls, name, f = sys.argv[:6]
            print(put_script(c, sid, parent, cls, name, open(f, encoding="utf-8").read()))
        elif cmd == "run":
            dm = sys.argv[3] if len(sys.argv) > 3 else "Edit"
            print(run_code(c, sid, open(sys.argv[2], encoding="utf-8").read(), dm))
        elif cmd == "eval":
            dm = sys.argv[3] if len(sys.argv) > 3 else "Edit"
            print(run_code(c, sid, sys.argv[2], dm))
    finally:
        c.close()
