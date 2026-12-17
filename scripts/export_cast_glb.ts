// Node runner: bundles export_cast_browser.ts with esbuild, launches headless Edge/Chrome,
// and saves every canonical Empire Studios character (.glb) and expression (.png) into empire-studio-blender/cast/.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { spawn } from "node:child_process";
import { build } from "esbuild";

const STUDIO_DIR = path.resolve(__dirname, "..");
const OUT_CAST = path.resolve(STUDIO_DIR, "..", "empire-studio-blender", "cast", "glb");
const OUT_EXTRAS = path.resolve(STUDIO_DIR, "..", "empire-studio-blender", "cast", "extras");
const OUT_VIRAL = path.resolve(STUDIO_DIR, "..", "empire-studio-blender", "cast", "viral");
const OUT_FACES = path.resolve(STUDIO_DIR, "..", "empire-studio-blender", "cast", "faces_canonical");
fs.mkdirSync(OUT_CAST, { recursive: true });
fs.mkdirSync(OUT_EXTRAS, { recursive: true });
fs.mkdirSync(OUT_VIRAL, { recursive: true });
fs.mkdirSync(OUT_FACES, { recursive: true });

async function main() {
  const bundled = await build({
    entryPoints: [path.join(__dirname, "export_cast_browser.ts")],
    bundle: true,
    write: false,
    format: "iife",
    platform: "browser",
    target: "es2022",
  });
  const jsCode = bundled.outputFiles[0].text;
  const html = `<!doctype html><html><body><div id="status">init</div><script>${jsCode}</script></body></html>`;

  let resolveDone!: () => void;
  let rejectDone!: (e: Error) => void;
  const donePromise = new Promise<void>((res, rej) => {
    resolveDone = res;
    rejectDone = rej;
  });

  const saved: string[] = [];
  const server = http.createServer((req, res) => {
    const url = new URL(req.url || "/", "http://127.0.0.1");
    if (req.method === "GET" && url.pathname === "/") {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.end(html);
      return;
    }
    if (req.method === "POST" && url.pathname === "/save") {
      const kind = url.searchParams.get("kind");
      const name = path.basename(url.searchParams.get("name") || "out.bin");
      const chunks: Buffer[] = [];
      req.on("data", (c) => chunks.push(c));
      req.on("end", () => {
        const buf = Buffer.concat(chunks);
        const dir = kind === "face" ? OUT_FACES : kind === "extra" ? OUT_EXTRAS : kind === "viral" ? OUT_VIRAL : OUT_CAST;
        const target = path.join(dir, name);
        fs.writeFileSync(target, buf);
        saved.push(`${kind}/${name} (${Math.round(buf.length / 1024)} KB)`);
        console.log("  [exported]", saved[saved.length - 1]);
        res.writeHead(200);
        res.end("ok");
      });
      return;
    }
    if (req.method === "POST" && url.pathname === "/done") {
      res.writeHead(200);
      res.end("bye");
      resolveDone();
      return;
    }
    if (req.method === "POST" && url.pathname === "/error") {
      const chunks: Buffer[] = [];
      req.on("data", (c) => chunks.push(c));
      req.on("end", () => {
        res.writeHead(200);
        res.end("err");
        rejectDone(new Error(Buffer.concat(chunks).toString("utf8")));
      });
      return;
    }
    res.writeHead(404);
    res.end();
  });

  await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
  const addr = server.address() as { port: number };
  const onlyFace = process.argv.find((a) => a.startsWith("--only-face="))?.split("=")[1] || "";
  const onlyViral = process.argv.find((a) => a.startsWith("--only-viral="))?.split("=")[1] || "";
  const qs = new URLSearchParams();
  if (onlyFace) qs.set("onlyFace", onlyFace);
  if (onlyViral) qs.set("onlyViral", onlyViral);
  const url = `http://127.0.0.1:${addr.port}/${qs.toString() ? `?${qs.toString()}` : ""}`;

  const browserCandidates = [
    "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe",
    "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
  ];
  const browserExe = browserCandidates.find((p) => fs.existsSync(p));
  if (!browserExe) throw new Error("No Chromium/Edge executable found");

  console.log("Launching headless browser for exact canonical GLB export...");
  const child = spawn(
    browserExe,
    ["--headless=new", "--disable-gpu", "--no-sandbox", "--autoplay-policy=no-user-gesture-required", url],
    { stdio: "ignore" }
  );

  try {
    await Promise.race([
      donePromise,
      new Promise<void>((_, rej) => setTimeout(() => rej(new Error("Export timed out after 90s")), 90000)),
    ]);
    console.log(`SUCCESS! Exported ${saved.length} canonical files.`);
  } finally {
    child.kill();
    server.close();
  }
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
