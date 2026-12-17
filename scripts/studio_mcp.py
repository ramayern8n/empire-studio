"""Cliente MCP minimo (stdio) para o StudioMCP do Roblox. Reserva para quando o MCP nao esta registrado no agente. Uso:
  python studio_mcp.py list                      -> tools/list (names + short desc)
  python studio_mcp.py schema <tool>              -> schema da tool
  python studio_mcp.py call <tool> '<json args>' -> tools/call
"""
import json, os, subprocess, sys, threading, queue

if sys.platform == "darwin":
    CMD = ["/Applications/RobloxStudio.app/Contents/MacOS/StudioMCP"]
else:
    CMD = ["cmd.exe", "/c", os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")]


class Client:
    def __init__(self):
        self.p = subprocess.Popen(CMD, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1, encoding="utf-8", errors="replace")
        self.q = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()
        self.n = 0
        r = self.req("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                    "clientInfo": {"name": "studio-cli", "version": "1"}})
        self.send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.info = r

    def _read(self):
        for line in self.p.stdout:
            line = line.strip()
            if line.startswith("{"):
                try:
                    self.q.put(json.loads(line))
                except Exception:
                    pass

    def send(self, o):
        self.p.stdin.write(json.dumps(o) + "\n")
        self.p.stdin.flush()

    def req(self, method, params, timeout=120):
        self.n += 1
        i = self.n
        self.send({"jsonrpc": "2.0", "id": i, "method": method, "params": params})
        while True:
            m = self.q.get(timeout=timeout)
            if m.get("id") == i:
                return m

    def close(self):
        try:
            self.p.stdin.close()
            self.p.terminate()
        except Exception:
            pass


if __name__ == "__main__":
    c = Client()
    try:
        if sys.argv[1] == "schema":
            r = c.req("tools/list", {})
            for t in r["result"]["tools"]:
                if t["name"] == sys.argv[2]:
                    print(json.dumps(t, indent=1)[:3500])
        elif sys.argv[1] == "list":
            r = c.req("tools/list", {})
            for t in r["result"]["tools"]:
                print(t["name"], "-", (t.get("description") or "")[:110].replace("\n", " "))
        else:
            args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
            r = c.req("tools/call", {"name": sys.argv[2], "arguments": args}, timeout=300)
            res = r.get("result") or r.get("error")
            for part in (res.get("content") or []) if isinstance(res, dict) else []:
                if part.get("type") == "text":
                    print(part["text"])
                elif part.get("type") == "image":
                    import base64, time
                    fn = "cap_%d.png" % int(time.time()*1000)
                    open(fn, "wb").write(base64.b64decode(part["data"]))
                    print("IMAGE saved:", fn)
                else:
                    print("[%s content omitted]" % part.get("type"))
            if not isinstance(res, dict) or "content" not in res:
                print(json.dumps(res)[:3000])
    finally:
        c.close()
