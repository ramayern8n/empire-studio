"""Builds the studio's visual library: library/index.html, opened straight from disk (no server).
usage (from the studio folder): .venv/Scripts/python scripts/build_library.py [--html] [--force]
  --html   only rebuild the page from the pictures already rendered (also re-checks the code against references/catalogue.md)
  --force  render every picture again (needed after a change to the engine: only changed definitions are noticed)
Everything shown is generated from the studio's own files, so run it again after each video."""
import sys, os, json, glob, csv, re, html, hashlib, shutil, subprocess, time, wave
import cv2, imageio_ffmpeg

LIB, IMG, WORK = "library", "library/img", "library/_work"
HTML_ONLY, FORCE = "--html" in sys.argv, "--force" in sys.argv
os.makedirs(IMG, exist_ok=True); os.makedirs(WORK, exist_ok=True)
tmp = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "empire-render-tmp"); os.makedirs(tmp, exist_ok=True)
ENV = dict(os.environ, TMP=tmp, TEMP=tmp)
load = lambda p: json.load(open(p, encoding="utf-8"))
projects = sorted(d.replace("\\", "/") for d in glob.glob("projects/*") if os.path.isdir(d) and not os.path.basename(d).startswith("_"))

# ------------------------------------------------------------------ what exists
ids = json.loads(subprocess.run("npx tsx scripts/library-ids.ts", shell=True, capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1])
cast, origin = {}, {}
for source, path in [("elenco do estúdio", "data/cast.json")] + [(os.path.basename(p), p + "/cast.json") for p in projects]:
    if not os.path.exists(path): continue
    for k, v in load(path).items():
        if k in cast and cast[k] == v: continue
        if k in cast and cast[k].get("model") == "detailed" and v.get("model") != "detailed": continue  # older look kept by a finished video
        key = k if k not in cast else f"{k}_{re.sub(r'[^a-z0-9]', '', source.lower())}"
        cast[key] = v; origin[key] = source

FACES = {"neutralTalk": "narrando (padrão)", "laugh": "rindo", "bigHappy": "muito feliz", "angryTalk": "bravo falando", "angryFrown": "reprovando", "smug": "convencido",
         "hollowShock": "choque, má notícia", "deadpan": "sem reação (piada seca)", "blank": "atordoado", "worried": "preocupado", "disgust": "nojo", "scream": "grito de pânico",
         "nervous": "nervoso", "grittedAngry": "raiva, dentes cerrados", "happyArcs": "contente", "dotSmile": "sorriso gentil", "eyesClosedTalk": "falando de olhos fechados", "mouthSmall": "boca pequena (fala)", "confident": "confiante (a cara do Brian)",
         "surprised": "surpreso", "amazed": "encantado", "wink": "piscada", "playful": "brincalhão, língua de fora", "thinking": "pensativo", "suspicious": "desconfiado",
         "determined": "determinado", "sad": "triste", "crying": "chorando", "embarrassed": "sem graça", "cocky": "arrogante, sorriso de canto"}
CLIPS = {"shrugOut": "abre os braços", "wave": "acena", "handUpQuick": "levanta a mão de repente", "pointUp": "aponta para cima", "armsUp": "braços para cima", "castForward": "lança algo à frente",
         "castUpBoth": "ergue os dois braços", "reachForward": "estende o braço", "presentPlate": "apresenta algo", "cheerLoop": "comemora", "walk": "anda", "runLeaning": "corre",
         "explain": "explica com as duas mãos", "explainOne": "explica com uma mão", "fingerUp": "um detalhe importante", "thinking": "pensa, mão no queixo", "handsOnHips": "mãos na cintura",
         "pointSelf": "aponta para si", "thumbsUp": "joinha", "pointViewer": "aponta para quem assiste", "shrugBig": "sei lá", "facepalm": "mão no rosto", "whisper": "conta um segredo",
         "clap": "bate palmas", "waveHi": "dá tchau", "scared": "treme de medo", "laughBelly": "gargalhada", "sadSlump": "cabisbaixo", "startle": "leva um susto", "nod": "concorda", "headShake": "nega"}
# the face that goes with each gesture in its library loop
GFACE = {"explainOne": "smug", "fingerUp": "confident", "thinking": "thinking", "handsOnHips": "determined", "pointSelf": "wink", "thumbsUp": "wink", "pointViewer": "determined", "shrugBig": "suspicious",
         "facepalm": "embarrassed", "whisper": "suspicious", "clap": "amazed", "waveHi": "confident", "scared": "nervous", "laughBelly": "laugh", "sadSlump": "sad", "startle": "surprised", "nod": "happyArcs", "headShake": "angryFrown"}

# ------------------------------------------------------------------ rendering
def render(name, comp, props, n):
    """renders an n-frame sequence once; returns the frame files in order"""
    data = json.dumps(props, sort_keys=True); mark = f"{WORK}/{name}.hash"; out = f"{WORK}/{name}_frames"
    digest = hashlib.sha1(data.encode()).hexdigest()
    def found(): return sorted(glob.glob(out + "/*.jpeg"), key=lambda p: int(re.findall(r"(\d+)\.jpeg$", p)[0]))
    if not FORCE and os.path.exists(mark) and open(mark).read() == digest and len(found()) == n: return found()
    if HTML_ONLY: return found()
    shutil.rmtree(out, ignore_errors=True)
    open(f"{WORK}/{name}.json", "w", encoding="utf-8").write(data)
    t = time.time(); print(f"rendering {name}: {n} pictures, started {time.strftime('%H:%M')}", flush=True)
    cmd = f"npx remotion render src/index.ts {comp} {out} --props={WORK}/{name}.json --sequence --image-format=jpeg --jpeg-quality=88 --gl=angle --concurrency=1 --timeout=180000"
    # the graphics card sometimes gives up and a picture comes out blank without an error:
    # render each blank one again on its own, which needs the least graphics memory
    def run(target, extra=""):
        shutil.rmtree(target, ignore_errors=True)
        with open(f"{WORK}/{name}.log", "w", encoding="utf-8") as log:
            return subprocess.run(cmd.replace(out, target, 1) + extra, shell=True, stdout=log, stderr=subprocess.STDOUT, env=ENV).returncode
    if run(out) or len(found()) != n: sys.exit(f"{name} failed ({len(found())}/{n} pictures); see {WORK}/{name}.log")
    for i, path in enumerate(found()):
        if cv2.imread(path).std() >= 4: continue
        print(f"  {name}: picture {i} blank, rendering it alone", flush=True)
        for attempt in range(4):
            ok = not run(out + "_one", f" --frames={i}-{i}") and (g := glob.glob(out + "_one/*.jpeg")) and cv2.imread(g[0]).std() >= 4
            if ok: shutil.copy(g[0], path); break
        else: sys.exit(f"{name}: picture {i} still blank; see {WORK}/{name}.log")
        shutil.rmtree(out + "_one", ignore_errors=True)
    open(mark, "w").write(digest); print(f"  {name} done in {(time.time() - t) / 60:.1f} min", flush=True)
    return found()

# characters, faces and gestures: one program, one render
STAR = "brian" if "brian" in cast else next(iter(cast))
clip_ids = [c for c in ids["clips"] if c != "rest"]
items = [{"kind": "turn", "id": k, "night": night} for k in cast for night in (False, True)]
items += [{"kind": "face", "id": STAR, "name": e} for e in ids["expressions"]]
# a looping gesture is shown for a whole number of its periods, so the video loops without a jump
length = {c: (p * -(-36 // p) if (p := ids["periods"].get(c)) else 45) for c in clip_ids}
items += [{"kind": "clip", "id": STAR, "clip": c, "f": f, "face": GFACE.get(c, "neutralTalk")} for c in clip_ids for f in range(length[c])]
frames = render("avatars", "LibrarySheet", {"program": "sheet.library", "props": {"cast": cast, "items": items}}, len(items))
if len(frames) == len(items):
    clips_frames = {}
    for it, path in zip(items, frames):
        im = cv2.imread(path); W = im.shape[1]
        if it["kind"] == "turn": cv2.imwrite(f"{IMG}/char_{it['id']}_{'night' if it['night'] else 'day'}.jpg", im)
        elif it["kind"] == "face": cv2.imwrite(f"{IMG}/face_{it['name']}.jpg", im[:, W // 2 - 210:W // 2 + 210])
        else: clips_frames.setdefault(it["clip"], []).append(im[:, W // 2 - 180:W // 2 + 180])
    for c, ims in clips_frames.items():
        p = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "360x420", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", "-movflags", "+faststart", f"{IMG}/clip_{c}.mp4"], stdin=subprocess.PIPE)
        p.communicate(b"".join(i.tobytes() for i in ims)); cv2.imwrite(f"{IMG}/clip_{c}.jpg", ims[12])

# ------------------------------------------------------------------ parts: every option a character is made of, on a plain mannequin, in both models
HAIRPT = {"sidePart": "repartido de lado", "bob": "chanel", "long": "comprido em camadas", "ponytail": "rabo de cavalo", "tufts": "tufos", "bun": "coque", "curly": "cacheado", "spikyTop": "espetado em cima",
          "bald": "careca", "beanie": "gorro", "rainHat": "chapéu de chuva", "messy": "bagunçado com franja de lado (Josh)", "bakerHat": "chapéu alto de padeiro (cor do chapéu em color, cabelo embaixo em hat)", "backwardsCap": "boné virado para trás (o do Brian)"}
TORSOPT = {"plain": "liso", "varsity": "jaqueta de time", "stripes": "listrado", "plaid": "xadrez", "coat": "casaco abotoado com cinto", "bomber": "jaqueta bicolor aberta sobre camiseta (Kyle)", "baker": "jaqueta branca de padeiro com avental (baker)", "overshirt": "camisa aberta de manga curta sobre camiseta (Josh)"}
MAN = {"skin": "#e0a878", "hair": {"style": "sidePart", "color": "#5a3a22"}, "outfit": {"torso": {"kind": "plain", "color": "#7d8fa6"}, "legs": {"color": "#3a4152", "shoes": "#f1ece3"}}}
TORSO_EX = {"plain": {"kind": "plain", "color": "#7d8fa6"}, "varsity": {"kind": "varsity", "color": "#2f6b8f", "strip": "#f4eee4", "trim": "#f4eee4", "buttons": "#e2b13c", "ribbing": True},
            "stripes": {"kind": "stripes", "color": "#c9473a", "color2": "#f4eee4", "bands": 5}, "plaid": {"kind": "plaid", "color": "#2f6b4a", "color2": "#1f3d2c"}, "coat": {"kind": "coat", "color": "#6b4a2f", "trim": "#e2b13c"}, "bomber": {"kind": "bomber", "color": "#c4232b", "color2": "#151517", "strip": "#f6f6f4", "trim": "#c9ced6"}, "baker": {"kind": "baker", "color": "#f6f4ee", "apron": "#b98a55"}, "overshirt": {"kind": "overshirt", "color": "#1d6e8c", "strip": "#f3f3f1", "trim": "#cfd6da"}}
def mannequin(**over):
    d = json.loads(json.dumps(MAN))
    for k, v in over.items():
        if k == "hair": d["hair"] = {**d["hair"], **v}
        elif k == "torso": d["outfit"]["torso"] = v
        elif k == "sleeves": d["outfit"]["sleeves"] = v
        elif k == "acc": d["accessories"] = v
        else: d["outfit"]["legs"] = {**d["outfit"]["legs"], **v}
    return d
PARTS = []  # (id, group, title, note, definition, view)
for h in ids["hair"]:
    PARTS.append((f"hair_{h}", "cabelo", h, HAIRPT.get(h, "⚠ sem descrição"), mannequin(hair={"style": h, "color": "#3f6f8f" if h in ("beanie", "rainHat", "backwardsCap") else "#fbfaf6" if h == "bakerHat" else "#5a3a22", **({"hat": "#3f6f8f"} if h == "backwardsCap" else {"hat": "#6b4a2f"} if h == "bakerHat" else {})}), "head"))
for t in ids["torso"]:
    PARTS.append((f"torso_{t}", "torso", t, TORSOPT.get(t, "⚠ sem descrição"), mannequin(torso=TORSO_EX.get(t, TORSO_EX["plain"])), "body"))
PARTS += [("acc_pendant", "acessórios", "pingente no pescoço", "accessories.pendant: a cor da pedra (só no modelo detalhado)", mannequin(acc={"pendant": "#3fb2ff"}), "body"),
          ("legs_cargo", "pernas", "calça cargo", "legs.cargo: bolso lateral de fole e bolsos de aba atrás (só no modelo detalhado)", mannequin(legs={"color": "#a98d68", "cargo": True}), "body"),
          ("acc_headphones", "acessórios", "fone de ouvido no pescoço", "accessories.headphones: a cor do fone (só no modelo detalhado)", mannequin(acc={"headphones": "#171719"}), "body"),
          ("sleeves_long", "mangas", "mangas compridas", "o padrão: a manga cobre o braço todo", mannequin(), "body"),
          ("sleeves_short", "mangas", "mangas curtas", "length 0.4: o resto do braço fica de pele", mannequin(sleeves={"color": "#7d8fa6", "length": 0.4}), "body"),
          ("sleeves_cuff", "mangas", "manga com punho", "cuff: faixa de outra cor na ponta", mannequin(sleeves={"color": "#7d8fa6", "cuff": "#e2b13c"}), "body"),
          ("legs_long", "pernas", "calça", "o padrão", mannequin(), "body"),
          ("legs_shorts", "pernas", "bermuda", "length 0.5: o resto da perna fica de pele", mannequin(legs={"color": "#3a4152", "length": 0.5}), "body"),
          ("shoes_plain", "sapatos", "sapato liso", "o padrão", mannequin(), "body"),
          ("shoes_stripes", "sapatos", "sapato com listras", "shoeStripes: até 3 cores", mannequin(legs={"color": "#3a4152", "shoes": "#f1ece3", "shoeStripes": ["#c9473a", "#e2b13c"]}), "body")]
warnings_parts = []
for what, code, labels in (("Cabelo", ids["hair"], HAIRPT), ("Torso", ids["torso"], TORSOPT)):
    warnings_parts += [f"{what} «{x}» existe no código, mas falta a descrição em português (HAIRPT/TORSOPT em scripts/build_library.py)" for x in code if x not in labels]
    warnings_parts += [f"{what} «{x}» consta nas descrições, mas não existe no código" for x in labels if x not in code]
part_items = [{"kind": "part", "id": f"{p[0]}_{m}", "def": {**p[4], "model": m}, "view": p[5]} for p in PARTS for m in ("classic", "detailed")]
part_frames = render("parts", "LibrarySheet", {"program": "sheet.library", "props": {"cast": {}, "items": part_items}}, len(part_items))
for it, path in zip(part_items, part_frames):
    im = cv2.imread(path); cv2.imwrite(f"{IMG}/part_{it['id']}.jpg", im if it["view"] == "body" else im[:, 60:-60])

# ------------------------------------------------------------------ sets, looks, effects: one-frame shots
def cam(pos, target, fov=47): return {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": target}]}
def who(pos=(0, -6), yaw=15, face="dotSmile", **kw): return {"character": STAR, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}], **kw}
def shot(i, set_, look, camera, actors=(), at=0, shadow=((0, 0, -8), 44), **kw):
    return {"id": i, "frames": 1, "startAt": at, "motionBlur": "off", "set": set_, "look": look, "actors": list(actors), "camera": camera,
            "shadow": {"focus": list(shadow[0]), "extent": shadow[1]}, **kw}
HAZE = {"fog": {"color": "#c4d2ec", "density": 0.0028}}
INDOOR = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.9}, "key": {"color": "#fff0dc", "intensity": 1.8, "from": [0.5, 0.8, 0.7], "shadow": True}}}
STREET = {"bowls": None, "houses": {"lit": 0.4}}
street = lambda i, look, **kw: shot(i, "fireStreet", look, cam([4, 7, 14], [-3, 3.5, -20]), [who((-2, -6))], **kw)
HIBACHI_LOOK = {"lights": {"hemi": {"sky": "#c4aedc", "ground": "#40303a", "intensity": 1.25}, "key": {"color": "#ffd9a8", "intensity": 1.5, "from": [0.5, 0.9, 0.4], "shadow": True}}, "fog": {"color": "#2a1e30", "density": 0.0006}}
SETS = [  # (id, title, note, shot)
    ("set_plaza", "tabletPlaza", "pátio com muro, cidade ao fundo · DAY_COOL", shot("a", "tabletPlaza", "DAY_COOL", cam([4, 6, 17], [0, 3.8, -6]), [who((0, 0))])),
    ("set_street", "fireStreet", "rua de pedra com casas de telhado vermelho · DAY_SUN", street("b", "DAY_SUN", lookOverrides=HAZE)),
    ("set_street_dusk", "fireStreet (entardecer)", "DUSK_MAGENTA", street("c", "DUSK_MAGENTA")),
    ("set_street_night", "fireStreet (noite)", "NIGHT_EMBER", street("d", "NIGHT_EMBER")),
    ("set_waterstreet", "waterStreet", "a cidade rival, reboco claro · DAY_SUN", shot("e", "waterStreet", "DAY_SUN", cam([4, 7, 14], [-3, 3.5, -20]), [who((-2, -6))], lookOverrides=HAZE)),
    ("set_kitchen", "kitchen", "cozinha e cenas de família · INTERIOR_NEUTRAL clareado", shot("f", "kitchen", "INTERIOR_NEUTRAL", cam([9, 6, 7], [-3, 3.5, -6]), [who((-4, -3), 45)], setParams={"chairs": []}, lookOverrides=INDOOR, shadow=((-2, 3, -5), 28))),
    ("set_nightfield", "nightField", "campo à noite · NIGHT_EMBER", shot("g", "nightField", "NIGHT_EMBER", cam([0, 8, 22], [0, 4, -20]), [who((0, 0), 0)])),
    ("set_aerial", "aerialKingdoms", "mapa visto de cima · DAY_SUN", shot("h", "aerialKingdoms", "DAY_SUN", cam([0, 180, 40], [0, 0, -250]), shadow=((0, 0, -600), 700))),
    ("set_firecourt", "fireCourtyard", "pátio do castelo · FIRE_WARM", shot("i", "fireCourtyard", "FIRE_WARM", cam([6, 8, 18], [0, 5, -14]), [who((0, 0), 10)], shadow=((0, 0, -8), 50))),
    ("set_watercourt", "waterCourtyard", "pátio da cidade rival · PEACH_HIGHKEY", shot("j", "waterCourtyard", "PEACH_HIGHKEY", cam([6, 8, 18], [0, 5, -14]), [who((0, 0), 10)], shadow=((0, 0, -8), 50))),
    ("set_volcano", "volcano (dia)", "DAY_SUN", shot("k", "volcano", "DAY_SUN", cam([0, 8, 20], [0, 55, -240]), [who((0, -22), 180)], shadow=((0, 0, -200), 260))),
    ("set_volcano_night", "volcano (noite)", "NIGHT_EMBER, brilho de lava 3", shot("l", "volcano", "NIGHT_EMBER", cam([0, 8, 20], [0, 55, -240]), [who((0, -22), 180)], setParams={"lavaGlow": 3}, shadow=((0, 0, -200), 260))),
    ("set_hibachi", "hibachi", "restaurante japonês: chapa de aço, coifa, mesa de granito, cadeiras, clientes ao fundo; o teto pode abrir · INTERIOR_NEUTRAL com luz quente", shot("hib", "hibachi", "INTERIOR_NEUTRAL", cam([14.6, 4.0, 2.0], [2.5, 4.3, 3.4]), [{"character": STAR, "pos": [8.5, -5.8], "y": -0.8, "yaw": 0, "faces": [{"f": 0, "v": "amazed"}]}], lookOverrides=HIBACHI_LOOK, shadow=((0, 3, 0), 30))),
]
LOOKS = [(f"look_{n}", n, "mesma rua, mesma câmera", shot(f"m{k}", "fireStreet", n, cam([2.5, 4.8, 6.5], [0, 3.8, -6]), [who()], setParams=STREET))
         for k, n in enumerate(["DAY_COOL", "DAY_SUN", "DUSK_MAGENTA", "NIGHT_EMBER", "RAIN_OVERCAST", "FIRE_WARM", "PEACH_HIGHKEY", "INTERIOR_NEUTRAL"])]
def fx(i, vfx, look="NIGHT_EMBER", at=30, camera=None, actors=None, **kw):
    return shot(i, "fireStreet", look, camera or cam([3, 6.5, 13], [0, 4, -10]), [who((-2.5, -7))] if actors is None else actors, at=at, setParams=STREET, vfx=vfx, **kw)
notes = lambda color: [{"shape": s, "pos": [x + dx, y + dy, -8], "size": size, "color": color, "glow": 0.55, **extra}
                       for x, y in ((-1, 6.8), (2.2, 7.6), (4.4, 5.8)) for s, dx, dy, size, extra in
                       (("cyl", 0, 0, [0.34, 0.2], {"rotX": 90}), ("box", 0.27, 0.62, [0.13, 1.3, 0.13], {}), ("box", 0.55, 1.15, [0.55, 0.2, 0.13], {"rotZ": -25}))]
CROWD = lambda palette, **kw: shot("cr_" + palette, "fireStreet", "DAY_SUN", cam([3, 9, 15], [0, 2.5, -12]), setParams=STREET, lookOverrides=HAZE, at=12,
                                   crowds=[{"palette": palette, "count": 45, "area": [-6, -20, 7, -4], "facing": 0, "seed": 3, **kw}])
EFFECTS = [
    ("fx_embers", "embers", "brasas / faíscas subindo", fx("n", [{"type": "embers", "count": 300, "box": [30, 18, 20], "centre": [0, 7, -12], "size": 0.2}])),
    ("fx_flame", "flame", "fogo (tocha, braseiro)", fx("o", [{"type": "flame", "pos": [1.8, 2.6, -8], "size": 2, "light": 9}])),
    ("fx_jet", "jet", "lança-chamas da mão", fx("p", [{"type": "jet", "from": [-1, 4, -7], "dir": [1, 0.15, 0], "length": 8, "start": 0}], at=24)),
    ("fx_fireballs", "fireballs", "bolas de fogo no céu", fx("q", [{"type": "fireballs", "count": 6, "from": [-30, 22, -70], "velocity": [0.9, 0.2, 0.2], "spread": [20, 8, 10], "size": 3.2, "every": 5}], at=34, camera=cam([3, 6, 13], [0, 12, -30]))),
    ("fx_firecolumn", "fireColumn", "coluna de fogo que cresce (bola de fogo até o teto)", fx("fc", [{"type": "fireColumn", "pos": [0, 0.5, -8], "radius": 1.8, "light": 30, "heightKeys": [{"f": 0, "h": 3}, {"f": 30, "h": 9}]}])),
    ("fx_ceilingburst", "ceilingBurst", "o fogo fura o teto: telhas e coifa voam, entra o céu (set hibachi)", shot("cb", "hibachi", "INTERIOR_NEUTRAL", cam([17.0, 2.8, 5.5], [3.6, 12.0, 2.2], 56), [], at=40, lookOverrides=HIBACHI_LOOK, setParams={"hole": [3.6, 1.8, 4.5], "hood": False}, shadow=((0, 3, 0), 30), vfx=[{"type": "ceilingBurst", "pos": [3.6, 1.8], "y": 14, "half": 4.5, "t0": 22, "hood": {"y": 11, "size": [8.5, 2.6, 6.5], "pos": [3.6, 1.8]}}, {"type": "fireColumn", "pos": [3.6, 3.12, 1.7], "radius": 1.5, "puffs": 70, "gain": 0.42, "coreFrac": 0.12, "light": 45, "reach": 45, "heightKeys": [{"f": 0, "h": 11.5}, {"f": 22, "h": 12}, {"f": 34, "h": 40}, {"f": 74, "h": 60}]}])),
    ("fx_rain", "rain", "chuva", fx("r", [{"type": "rain", "count": 900, "box": [30, 22, 10], "centre": [0, 8, -10]}], look="RAIN_OVERCAST")),
    ("fx_cloud", "cloud", "nuvem pessoal com chuva", fx("s", [{"type": "cloud", "pos": [0, 7.4, -7], "size": 3, "dark": 0.5, "rain": 1.0, "appear": -60}], look="DAY_SUN", actors=[who((0, -7), 5, "deadpan")], camera=cam([0, 5, 5.5], [0, 4.4, -7]))),
    ("fx_steam", "steam", "vapor / fumaça", fx("t", [{"type": "steam", "pos": [1.5, 1, -9], "count": 18, "spread": 3, "rise": 8, "size": 3.2, "color": "#e8e4e0", "opacity": 0.6}], look="DAY_COOL", at=40)),
    ("fx_water", "water", "superfície de água", fx("u", [{"type": "water", "pos": [4, 0.15, -14], "size": [14, 30]}], look="DAY_SUN", camera=cam([6, 9, 12], [2, 1.5, -12]))),
    ("fx_notes", "props: notas musicais", "feitas de blocos que brilham", fx("v", [{"type": "props", "items": notes("#fff2b0")}], actors=[who((-2.5, -8), 10, "bigHappy", clips=[{"clip": "castUpBoth", "at": -20}])])),
    ("fx_frogs", "critters: sapos", "até milhares", fx("w", [{"type": "critters", "kind": "frog", "count": 90, "area": [-5, -22, 7, -4], "appear": -2000, "size": 1.1, "toward": [0, 6], "stop": 9, "ring": 6, "glow": 0.25}], look="DAY_SUN", camera=cam([3, 7, 10], [0, 2, -10]))),
    ("fx_dogs", "critters: cachorros", "correm em grupo", fx("x", [{"type": "critters", "kind": "dog", "count": 8, "area": [-7, -22, 7, -14], "appear": 0, "size": 1.3, "toward": [2, 4], "stop": 6}], look="DAY_SUN", at=14, camera=cam([3, 6, 10], [0, 1.8, -11]))),
    ("fx_rocks", "rocks", "pedras rolando", fx("y", [{"type": "rocks", "count": 12, "from": [-2, 26, -50], "spread": [18, 6, 8], "velocity": [0, 0.1, 0.55], "size": [1.4, 3], "start": -45, "every": 4, "glow": 0.15}], at=20, camera=cam([3, 8, 12], [0, 5, -30]))),
    ("fx_mound", "mound", "morro de pedra com caminho", fx("z", [{"type": "mound", "pos": [0, -22], "top": [11, 7], "height": 6, "slope": 0.8, "ramps": [{"from": [6, 0, -6], "to": [2, 6, -19], "width": 4}]}], look="DAY_SUN", actors=[who((-1, -21), 5, y=6)], camera=cam([8, 11, 8], [0, 5, -20]))),
    ("crowd_fire", "multidão: fire", "vermelhos, amarelos e pretos", CROWD("fire")),
    ("crowd_water", "multidão: water, comemorando", "azuis e brancos", CROWD("water", mood="cheer", cheer=0.8)),
    ("crowd_choir", "multidão: choir, assustada", "coral de roupa verde", CROWD("choir", mood="panic")),
]

def render_shots(name, entries, shot_cast):
    # full shots fill a 1 GB graphics card when many are built in one page: keep the batches small
    for b in range(0, len(entries), 3):
        part = entries[b:b + 3]
        files = render(f"{name}_{b // 3:02d}", "Final", {"shots": {"fps": 30, "width": 720, "height": 960, "cast": shot_cast, "shots": [dict(e[3], id=e[0]) for e in part]}, "captions": [{"w": " ", "f": 0}]}, len(part))
        for e, f in zip(part, files): cv2.imwrite(f"{IMG}/{e[0]}.jpg", cv2.resize(cv2.imread(f), (480, 640), interpolation=cv2.INTER_AREA))
render_shots("sets", SETS + LOOKS, cast)
render_shots("effects", EFFECTS, cast)

# favourite moments of finished videos: real shots, without captions
MOMENTS = {"mountain-lullaby": [(4, "padaria"), (5, "barbearia"), (8, "bebês"), (11, "subindo o morro"), (16, "canto perfeito"), (43, "coral marchando"), (46, "partituras em chamas"), (48, "o rei"),
                                (50, "erupção"), (51, "pedras descendo"), (61, "nota quebrada"), (72, "rachaduras no chão"), (80, "o pior canto"), (84, "cachorros indo embora"), (85, "milhares de sapos"), (89, "relógio"), (90, "vulcão dormindo"), (92, "praça lotada")]}
moments = []
for project, picks in MOMENTS.items():
    path = f"projects/{project}/final.json"
    if not os.path.exists(path): continue
    fin = load(path)["shots"]
    entries = []
    for i, title in picks:
        s = dict(fin["shots"][i]); n = s["frames"]; s.update(frames=1, startAt=n // 2, motionBlur="off")
        entries.append((f"mom_{project}_{i:02d}", title, f"{project} · plano {i + 1}", s))
    render_shots("moments_" + project[:8], entries, fin.get("cast") or cast); moments += entries

# ------------------------------------------------------------------ sounds, videos, lessons
rows = {}
if os.path.exists("sfx/usage.md"):
    for m in re.finditer(r"^\| `(\w+)` \|([^|]*)\|([^|]*)\|([^|]*)\|", open("sfx/usage.md", encoding="utf-8").read(), re.M): rows[m[1]] = m[4].strip()
PACK = "pop_soft_in pop_soft pop_b pop_c bell_pop click whoosh_air whoosh_quick whoosh_short riser riser_burst riser_fear transition camera_shutter clock_tick loading_soft loading_anim money".split()
sounds = []
for p in sorted(glob.glob("sfx/*.wav")):
    n = os.path.splitext(os.path.basename(p))[0]
    with wave.open(p) as w: secs = w.getnframes() / w.getframerate()
    sounds.append({"id": "som:" + n, "title": n, "note": f"{secs:.1f} s · {'pacote do usuário' if n in PACK else 'som do mundo'} · {rows.get(n, '')}", "audio": "../sfx/" + os.path.basename(p)})
videos = []
if os.path.exists("lab/scores.csv"):
    for r in csv.DictReader(open("lab/scores.csv", encoding="utf-8")):
        name = r["video"]; report = f"lab/reports/{name}.md"
        videos.append({"id": "video:" + name, "title": name, "note": f"{r['date']} · nota {r['final']} (medida {r['measured']}, visual {r['visual']})",
                       "video": f"../out/{name}.mp4" if os.path.exists(f"out/{name}.mp4") else "", "text": open(report, encoding="utf-8").read() if os.path.exists(report) else ""})
lessons = open("lab/lessons.md", encoding="utf-8").read().split("## Built in")[0] if os.path.exists("lab/lessons.md") else ""

# ------------------------------------------------------------------ consistency: the code is the source, everything else is checked against it
# Ids of faces, gestures, sets, looks and effects come from the engine (scripts/library-ids.ts). The lists in this file only add
# pictures and Portuguese notes, and every difference with the code or with references/catalogue.md becomes a warning on the page.
used_sets, used_looks = {e[3]["set"] for e in SETS}, {e[1] for e in LOOKS}
used_vfx = {v["type"] for e in EFFECTS for v in e[3].get("vfx", [])}
warnings = []
def diff(what, code, listed, no_listing, stale_listing):
    warnings.extend(f"{what} «{x}» existe no código, mas {no_listing}" for x in code if x not in listed)
    warnings.extend(f"{what} «{x}» {stale_listing}, mas não existe no código" for x in listed if x not in code)
diff("Rosto", ids["expressions"], FACES, "falta a descrição em português (FACES em scripts/build_library.py)", "consta em FACES")
diff("Gesto", clip_ids, [k for k in CLIPS if k != "rest"], "falta a descrição em português (CLIPS em scripts/build_library.py)", "consta em CLIPS")
diff("Cenário", ids["sets"], used_sets, "a biblioteca ainda não tem imagem dele (lista SETS)", "é usado na lista SETS")
diff("Iluminação", ids["looks"], used_looks, "a biblioteca ainda não tem imagem dela (lista LOOKS)", "é usada na lista LOOKS")
diff("Efeito", ids["vfx"], used_vfx, "a biblioteca ainda não tem exemplo dele (lista EFFECTS)", "é usado na lista EFFECTS")
warnings.extend(f"Gesto «{k}» (GFACE) não existe no código" for k in GFACE if k not in ids["clips"])
warnings.extend(f"Rosto «{v}» (GFACE, gesto «{k}») não existe no código" for k, v in GFACE.items() if v not in ids["expressions"])
CAT = next((p for p in ("references/catalogue.md", "../.claude/skills/empire-studios-story-video/references/catalogue.md", "../references/catalogue.md") if os.path.exists(p)), None)
if not CAT: warnings.append("catalogue.md não foi encontrado: a comparação com o catálogo foi pulada")
else:
    cat, part = {}, None
    for line in open(CAT, encoding="utf-8").read().splitlines():
        h = re.match(r"^## ([0-9]+)[.] ", line)
        if h: part = int(h[1]); continue
        cell = line.split("|")[1].strip() if line.startswith("|") and line.count("|") > 2 else ""
        if part and cell.startswith("`"): cat.setdefault(part, []).extend(re.findall(r"`([^`]+)`", cell))
    for num, what, code in ((2, "Rosto", ids["expressions"]), (3, "Gesto", ids["clips"]), (4, "Cenário", ids["sets"]), (5, "Iluminação", ids["looks"]), (6, "Efeito", ids["vfx"])):
        diff(what, code, cat.get(num, []), "não está no catalogue.md", "está no catalogue.md")
warnings.extend(warnings_parts)
if CAT:
    sec1 = open(CAT, encoding="utf-8").read().split("## 2.")[0]
    warnings.extend(f"{what} «{x}» existe no código, mas não está no catalogue.md (seção 1)" for what, xs in (("Cabelo", ids["hair"]), ("Torso", ids["torso"])) for x in xs if f"`{x}`" not in sec1)
for w in warnings: print("  AVISO:", w, flush=True)

def card(i, title, note, img="", **kw):
    if img and not os.path.exists(f"{LIB}/{img}"): img = ""
    return {"id": i, "title": title, "note": note, "img": img, **kw}
sections = [
    ("personagens", "Personagens", "wide", [card("personagem:" + k, k, origin[k], f"img/char_{k}_day.jpg", night=f"img/char_{k}_night.jpg") for k in cast]),
    ("expressoes", "Expressões", "small", [card("expressao:" + e, e, FACES.get(e, "⚠ sem descrição"), f"img/face_{e}.jpg") for e in ids["expressions"]]),
    ("gestos", "Gestos", "small", [card("gesto:" + c, c, CLIPS.get(c, "⚠ sem descrição"), f"img/clip_{c}.jpg", loop=f"img/clip_{c}.mp4") for c in clip_ids]),
    ("cenarios", "Cenários", "tall", [card("cenario:" + t, t, n, f"img/{i}.jpg") for i, t, n, _ in SETS] + [card("cenario:" + x, x, "⚠ novo no código: ainda sem imagem") for x in ids["sets"] if x not in used_sets]),
    ("luzes", "Iluminações", "tall", [card("luz:" + t, t, n, f"img/{i}.jpg") for i, t, n, _ in LOOKS] + [card("luz:" + x, x, "⚠ nova no código: ainda sem imagem") for x in ids["looks"] if x not in used_looks]),
    ("efeitos", "Efeitos e multidões", "tall", [card("efeito:" + t, t, n, f"img/{i}.jpg") for i, t, n, _ in EFFECTS] + [card("efeito:" + x, x, "⚠ novo no código: ainda sem exemplo") for x in ids["vfx"] if x not in used_vfx]),
    ("momentos", "Momentos dos vídeos", "tall", [card("momento:" + i[4:], t, n, f"img/{i}.jpg") for i, t, n, _ in moments]),
    ("pecas", "Peças", "wide", [card("peca:" + p[0], f"{p[1]}: {p[2]}", p[3], f"img/part_{p[0]}_detailed.jpg", night=f"img/part_{p[0]}_classic.jpg", toggle="detalhado (atual) / clássico (antigo)") for p in PARTS]),
    ("sons", "Sons", "small", sounds),
    ("videos", "Vídeos e lições", "wide", videos + [{"id": "licoes", "title": "Lições abertas", "note": "o que mudar nos próximos", "text": lessons}]),
]
pages = [{"key": k, "title": t, "shape": sh, "cards": c} for k, t, sh, c in sections]
pages.append({"key": "avisos", "title": f"⚠ Avisos ({len(warnings)})" if warnings else "✔ Tudo em dia", "shape": "wide", "plain": True, "cards": [{"id": "avisos", "title": "Consistência com o código e o catalogue.md",
    "note": "a biblioteca lê os rostos, gestos, cenários, luzes e efeitos do código e confere com references/catalogue.md",
    "text": chr(10).join("⚠ " + w for w in warnings) if warnings else "Nada fora do lugar: tudo o que existe no código está na biblioteca e no catalogue.md, e vice-versa."}]})
DATA = json.dumps(pages, ensure_ascii=False).replace("</", "<\\/")

PAGE = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Biblioteca Empire Studios</title>
<style>
:root{--bg:#17111f;--card:#231a30;--line:#3a2c50;--ink:#f3eefa;--dim:#b3a5c9;--gold:#e2b13c;--purple:#6c3fa8;--good:#4fae6a;--fix:#e07a3f}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 system-ui,Segoe UI,sans-serif}
header{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:12px 20px}
h1{margin:0 0 8px;font-size:20px;color:var(--gold);letter-spacing:.02em}
nav,.tools{display:flex;flex-wrap:wrap;gap:6px}.tools{margin-top:8px}
button{font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 12px;cursor:pointer}
button:hover{border-color:var(--gold)}button.on{background:var(--purple);border-color:var(--purple)}
button.good.on{background:var(--good);border-color:var(--good);color:#08140b}button.fix.on{background:var(--fix);border-color:var(--fix);color:#1d0d03}
main{padding:20px;display:grid;gap:14px}
main.small{grid-template-columns:repeat(auto-fill,minmax(230px,1fr))}main.tall{grid-template-columns:repeat(auto-fill,minmax(260px,1fr))}main.wide{grid-template-columns:repeat(auto-fill,minmax(460px,1fr))}
@media(max-width:520px){main.wide{grid-template-columns:1fr}}
article{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column}
article.bom{border-color:var(--good)}article.melhorar{border-color:var(--fix)}
img,video{width:100%;display:block;background:#0d0912}.wide img{cursor:pointer}
.body{padding:10px 12px;display:grid;gap:8px}h2{margin:0;font-size:15px;overflow-wrap:anywhere}p{margin:0;color:var(--dim);font-size:13px}
.row{display:flex;gap:6px;flex-wrap:wrap}.row button{padding:4px 10px;font-size:13px}
input,textarea{width:100%;font:inherit;font-size:13px;color:var(--ink);background:#120d19;border:1px solid var(--line);border-radius:8px;padding:6px 8px}
audio{width:100%}pre{margin:0;max-height:340px;overflow:auto;white-space:pre-wrap;font-size:12px;background:#120d19;padding:10px;border-radius:8px}
.warn{display:none;margin-top:8px;padding:6px 10px;border:1px solid var(--fix);border-radius:8px;color:var(--fix);cursor:pointer}
#out{display:none;margin:0 20px 20px}#out textarea{height:180px}.empty{color:var(--dim)}
</style></head><body>
<header><h1>♛ Biblioteca Empire Studios</h1><nav id="nav"></nav>
<div id="warn" class="warn"></div><div class="tools"><button id="only">Só os marcados</button><button id="copy">Copiar minhas marcações</button><span class="empty" id="count"></span></div></header>
<div id="out"><p>Copie o texto abaixo e cole na conversa com o Claude.</p><textarea id="text" readonly></textarea></div>
<main id="grid"></main>
<script>
const DATA=__DATA__, KEY="es-lib-marks";
let marks={}; try{marks=JSON.parse(localStorage.getItem(KEY)||"{}")}catch(e){}
let tab=location.hash.slice(1)||DATA[0].key, only=false;
const $=(t,a={},...k)=>{const e=document.createElement(t);for(const[n,v]of Object.entries(a)){if(n.startsWith("on"))e[n]=v;else if(v!==undefined&&v!=="")e.setAttribute(n,v)}e.append(...k);return e};
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(marks))}catch(e){}count()};
const count=()=>{const m=Object.values(marks).filter(x=>x.v||x.n);document.getElementById("count").textContent=m.length?m.length+" marcado(s)":""};
function card(c){
  const m=marks[c.id]||{v:"",n:""}, el=$("article",{class:m.v});
  if(c.loop){const v=$("video",{src:c.loop,poster:c.img,loop:"",autoplay:"",playsinline:""});v.muted=true;el.append(v)}
  else if(c.img){const i=$("img",{src:c.img,alt:c.title,loading:"lazy"});if(c.night){let n=false;i.onclick=()=>{n=!n;i.src=n?c.night:c.img};i.title="clique para ver de noite"}el.append(i)}
  const body=$("div",{class:"body"},$("div",{},$("h2",{},c.title),$("p",{},c.note+(c.night?" · clique na imagem: "+(c.toggle||"dia / noite"):""))));
  if(c.audio)body.append($("audio",{src:c.audio,controls:"",preload:"none"}));
  if(c.video)body.append($("video",{src:c.video,controls:"",preload:"metadata",style:"max-height:520px"}));
  if(c.text)body.append($("pre",{},c.text));
  const set=v=>{m.v=m.v===v?"":v;marks[c.id]=m;el.className=m.v;g.classList.toggle("on",m.v==="bom");f.classList.toggle("on",m.v==="melhorar");save()};
  const g=$("button",{class:"good"+(m.v==="bom"?" on":""),onclick:()=>set("bom")},c.audio?"Aprovado":"Gostei"), f=$("button",{class:"fix"+(m.v==="melhorar"?" on":""),onclick:()=>set("melhorar")},c.audio?"Ruim":"Melhorar");
  const note=$("input",{placeholder:"anotação",value:m.n,oninput:e=>{m.n=e.target.value;marks[c.id]=m;save()}});
  body.append($("div",{class:"row"},g,f),note);el.append(body);return el}
function draw(){
  const s=DATA.find(d=>d.key===tab)||DATA[0], grid=document.getElementById("grid");
  document.getElementById("nav").replaceChildren(...DATA.map(d=>$("button",{class:d.key===s.key?"on":"",onclick:()=>{tab=d.key;location.hash=tab;draw()}},d.title+(d.plain?"":" ("+d.cards.length+")"))));
  const list=s.cards.filter(c=>!only||(marks[c.id]&&(marks[c.id].v||marks[c.id].n)));
  grid.className=s.shape;grid.replaceChildren(...(list.length?list.map(card):[$("p",{class:"empty"},"Nada marcado nesta seção.")]));count()}
document.getElementById("only").onclick=e=>{only=!only;e.target.classList.toggle("on",only);draw()};
document.getElementById("copy").onclick=()=>{
  const lines=DATA.flatMap(d=>d.cards).filter(c=>marks[c.id]&&(marks[c.id].v||marks[c.id].n)).map(c=>"- "+c.id+": "+(marks[c.id].v||"anotação")+(marks[c.id].n?" — "+marks[c.id].n:""));
  const t=document.getElementById("text");t.value=lines.length?"Marcações da biblioteca:\n"+lines.join("\n"):"Nada marcado ainda.";
  document.getElementById("out").style.display="block";t.select();if(navigator.clipboard)navigator.clipboard.writeText(t.value).catch(()=>{});window.scrollTo(0,0)};
const bad=DATA.find(d=>d.key==="avisos"&&d.plain&&d.title.startsWith("⚠"));
if(bad){const w=document.getElementById("warn");w.textContent=bad.title+" — a biblioteca e o código ou o catálogo não batem. Clique para ver.";w.style.display="block";w.onclick=()=>{tab="avisos";location.hash=tab;draw()}}
draw();
</script></body></html>
"""
open(f"{LIB}/index.html", "w", encoding="utf-8").write(PAGE.replace("__DATA__", DATA))
missing = [c["id"] for _, _, _, cs in sections for c in cs if "img" in c and not c["img"]]
print(f"{LIB}/index.html: " + ", ".join(f"{t} {len(c)}" for _, t, _, c in sections) + (f"; {len(missing)} without a picture" if missing else ""))
