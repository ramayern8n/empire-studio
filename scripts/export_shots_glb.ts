// usage: npx tsx scripts/export_shots_glb.ts <project dir> <out dir> <tag> <frame,frame,...>
// Bundles export_shots_browser.ts, serves final.json and public/, opens headless Edge and writes one .glb + .json per frame.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { build } from "esbuild";

const [projDir, outDir, tag, frames] = process.argv.slice(2);
if (!frames) { console.error("usage: export_shots_glb.ts <project> <outdir> <tag> <frames>"); process.exit(1); }
const STUDIO = path.resolve(__dirname, ".."); const OUT = path.resolve(outDir); fs.mkdirSync(OUT, { recursive: true });
const MIME: Record<string, string> = { ".json": "application/json", ".glb": "model/gltf-binary", ".png": "image/png", ".jpg": "image/jpeg", ".exr": "application/octet-stream", ".js": "text/javascript", ".html": "text/html" };

async function main() {
  const b = await build({ entryPoints: [path.join(__dirname, "export_shots_browser.ts")], bundle: true, write: false, format: "iife", platform: "browser", target: "es2022", loader: { ".json": "json" } });
  const html = `<!doctype html><html><head><meta charset="utf-8"></head><body><script>${b.outputFiles[0].text}</script></body></html>`;
  let done!: () => void, fail!: (e: Error) => void;
  const finished = new Promise<void>((res, rej) => { done = res; fail = rej; });
  const server = http.createServer((req, res) => {
    const url = new URL(req.url || "/", "http://127.0.0.1");
    if (req.method === "GET" && url.pathname === "/") { res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }); res.end(html); return; }
    if (req.method === "GET" && url.pathname === "/final.json") { res.writeHead(200, { "Content-Type": "application/json" }); res.end(fs.readFileSync(path.join(path.resolve(projDir), "final.json"))); return; }
    if (req.method === "GET" && url.pathname.startsWith("/public/")) {
      const f = path.join(STUDIO, "public", decodeURIComponent(url.pathname.slice(8)));
      if (fs.existsSync(f) && fs.statSync(f).isFile()) { res.writeHead(200, { "Content-Type": MIME[path.extname(f)] || "application/octet-stream" }); res.end(fs.readFileSync(f)); return; }
      res.writeHead(404); res.end(); return;
    }
    if (req.method === "POST") {
      const chunks: Buffer[] = []; req.on("data", (c) => chunks.push(c));
      req.on("end", () => {
        const body = Buffer.concat(chunks);
        if (url.pathname === "/save") { const n = path.basename(url.searchParams.get("name") || "out.bin"); fs.writeFileSync(path.join(OUT, n), body); console.log("  [exported]", n, Math.round(body.length / 1024), "KB"); res.writeHead(200); res.end("ok"); }
        else if (url.pathname === "/log") { console.log("  [page]", body.toString("utf8")); res.writeHead(200); res.end("ok"); }
        else if (url.pathname === "/done") { res.writeHead(200); res.end("bye"); done(); }
        else if (url.pathname === "/error") { res.writeHead(200); res.end("err"); fail(new Error(body.toString("utf8"))); }
        else { res.writeHead(404); res.end(); }
      });
      return;
    }
    res.writeHead(404); res.end();
  });
  await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
  const port = (server.address() as { port: number }).port;
  const exe = ["C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"].find((p) => fs.existsSync(p));
  if (!exe) throw new Error("no Edge/Chrome");
  const child = spawn(exe, ["--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox", "--enable-logging=stderr", "--v=0", `http://127.0.0.1:${port}/?tag=${tag}&frames=${frames}`], { stdio: ["ignore", "inherit", "inherit"] });
  try { await Promise.race([finished, new Promise<void>((_, rej) => setTimeout(() => rej(new Error("timeout 240s")), 240000))]); console.log("done"); }
  finally { child.kill(); server.close(); }
}
main().catch((e) => { console.error(e); process.exit(1); });
