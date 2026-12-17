"""Copy an approved video to the shared "Videos finais" folder, keep the posting texts and update Google Drive.
usage: python scripts/save_final.py <video.mp4> "File name" --social texts.json [--folder Shorts|Historinhas|"Videos longos"] [--by Claude]
       python scripts/save_final.py --sync     (rewrite the text file and send to Drive whatever is missing there)
texts.json (UTF-8), everything in English, is required for a video that is not listed yet:
  {"youtube_title": "...", "youtube_description": "text\\n#tags", "tiktok": "caption #tags",
   "instagram": "caption #tags", "snapchat": "caption #tags"}
Videos are organized into 3 folders, each with its own independent sequential numbering starting at 001:
  - Shorts: vertical videos up to 60 s (001 - ..., 002 - ...)
  - Historinhas: vertical story videos over 60 s (001 - ..., 002 - ...)
  - Videos longos: horizontal videos (001 - ..., 002 - ...)
The folder sits beside the studio folder (override with the EMPIRE_FINAIS variable). The source file is not moved.
Saving again under the same name in the same category keeps its existing number and replaces the older version.
The texts are kept in posts.json; one ordered text file per category is written from it automatically:
  - titulos - Shorts.txt
  - titulos - Historinhas.txt
  - titulos - Videos longos.txt
Do not edit those .txt files by hand.
Every run mirrors the listed videos and all 3 title files to "Videos finais" on Google Drive (override with EMPIRE_DRIVE).
A run that could not reach Drive is made up by the next one.
Nothing is ever deleted on Drive, and files that are not listed are not sent."""
import argparse, json, os, re, shutil, subprocess, sys

FIELDS = ("youtube_title", "youtube_description", "tiktok", "instagram", "snapchat")
FOLDERS = ("Shorts", "Historinhas", "Videos longos")
FOLDER_RANK = {name: i for i, name in enumerate(FOLDERS)}
FOLDER_TITLES = {
    "Shorts": "SHORTS (curtos verticais até 60 s)",
    "Historinhas": "HISTORINHAS (verticais de 2 a 3 min)",
    "Videos longos": "VIDEOS LONGOS (horizontais 16:9)",
}
FOLDER_LISTING_FILES = {
    "Shorts": "titulos - Shorts.txt",
    "Historinhas": "titulos - Historinhas.txt",
    "Videos longos": "titulos - Videos longos.txt",
}
NUM_PREFIX_RE = re.compile(r"^\s*(\d+)\s*[-–—.]\s*(.+)$")


def make_header(folder, count):
    return f"""TEXTOS PRONTOS PARA POSTAR — {FOLDER_TITLES[folder]}
Pasta no Drive: Videos finais/{folder}  |  Total listado: {count} vídeo(s)

Como usar:
- Todos os vídeos desta lista estão em ordem numérica (001, 002, 003...) batendo exatamente com os arquivos dentro da pasta "{folder}".
- YouTube: o Título vai no campo de título; a Descrição (com as hashtags/tags) vai na descrição.
- TikTok, Instagram e Snapchat: cole o texto inteiro (já com as hashtags/tags) na legenda.
- No Instagram use no máximo 5 hashtags.
- O YouTube pergunta se o vídeo é "feito para crianças". Responda com verdade: se for, os comentários ficam desligados.
  Como o YouTube decide: https://support.google.com/youtube/answer/9528076
"""

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video", nargs="?"); ap.add_argument("name", nargs="?")
ap.add_argument("--social"); ap.add_argument("--by", default="Claude"); ap.add_argument("--sync", action="store_true")
ap.add_argument("--folder", choices=FOLDERS, help="Override automatic folder classification")
ap.add_argument("--post", help=argparse.SUPPRESS)  # old option, the titles now come from --social
a = ap.parse_args()
if not a.sync and not (a.video and a.name): ap.error("give the video and its name, or --sync")
studio = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
finais = os.environ.get("EMPIRE_FINAIS") or os.path.join(os.path.dirname(studio), "Videos finais")
database = os.path.join(finais, "posts.json")
posts = json.load(open(database, encoding="utf-8")) if os.path.isfile(database) else {}


def split_key(key, entry=None):
    """Return (folder, filename) from a posts.json key."""
    if "/" in key:
        folder, fname = key.split("/", 1)
        if folder in FOLDER_RANK:
            return folder, fname
    folder = entry.get("folder") if isinstance(entry, dict) else None
    return (folder if folder in FOLDER_RANK else "Shorts"), os.path.basename(key)


def strip_num(title):
    m = NUM_PREFIX_RE.match(title)
    return m.group(2).strip() if m else title.strip()


def extract_num(key, entry=None):
    if isinstance(entry, dict) and isinstance(entry.get("num"), int):
        return entry["num"]
    _, fname = split_key(key, entry)
    stem = fname[:-4] if fname.lower().endswith(".mp4") else fname
    m = NUM_PREFIX_RE.match(stem)
    return int(m.group(1)) if m else None


def format_label(fname, num):
    stem = fname[:-4] if fname.lower().endswith(".mp4") else fname
    if NUM_PREFIX_RE.match(stem):
        return stem
    return f"{num:03d} - {stem}" if num is not None else stem


def sort_key(item):
    k, p = item
    folder, fname = split_key(k, p)
    n = extract_num(k, p)
    return (FOLDER_RANK.get(folder, 99), n if n is not None else 999999, fname.lower())


def read_social(path):
    texts = json.load(open(path, encoding="utf-8-sig"))
    empty = [k for k in FIELDS if not str(texts.get(k, "")).strip()]
    if empty: sys.exit(f"missing in {path}: {', '.join(empty)}")
    if len(texts["youtube_title"]) > 100: sys.exit("youtube_title is over 100 characters")
    crowded = [k for k in ("youtube_description", "tiktok", "instagram") if len(re.findall(r"#\w+", texts[k])) > 5]
    if crowded: sys.exit(f"more than 5 hashtags in: {', '.join(crowded)}")
    return {k: texts[k].strip() for k in FIELDS}


def classify_video(path):
    """Horizontal -> Videos longos; vertical > 60 s -> Historinhas; vertical <= 60 s -> Shorts."""
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height:format=duration", "-of", "json", path],
            capture_output=True, text=True, check=True).stdout
        info = json.loads(out)
        streams = info.get("streams") or []
        width = int(streams[0].get("width", 0)) if streams else 0
        height = int(streams[0].get("height", 0)) if streams else 0
        duration = float((info.get("format") or {}).get("duration", 0) or 0)
        if width > height and width > 0:
            return "Videos longos"
        return "Historinhas" if duration > 60 else "Shorts"
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError, json.JSONDecodeError):
        return "Historinhas" if os.path.getsize(path) > 60_000_000 else "Shorts"


def local_path_for(key, entry=None):
    folder, fname = split_key(key, entry)
    sub = os.path.join(finais, folder, fname)
    if os.path.isfile(sub):
        return sub
    flat = os.path.join(finais, fname)
    return flat if os.path.isfile(flat) else sub


def write_listings():
    """Write one strictly ordered .txt file per folder (Shorts, Historinhas, Videos longos). Returns written paths."""
    grouped = {folder: [] for folder in FOLDERS}
    for k, p in sorted(posts.items(), key=sort_key):
        if "same_as" in p:
            continue
        folder, fname = split_key(k, p)
        grouped.setdefault(folder, []).append((k, fname, p))

    written = []
    for folder in FOLDERS:
        entries = grouped.get(folder) or []
        out_path = os.path.join(finais, FOLDER_LISTING_FILES[folder])
        index_lines = [f"ÍNDICE EM ORDEM NUMÉRICA — {FOLDER_TITLES[folder]}"]
        blocks = []
        if not entries:
            index_lines.append("(nenhum vídeo salvo nesta categoria ainda)")
        for pos, (k, fname, p) in enumerate(entries, 1):
            num = extract_num(k, p) or pos
            label = format_label(fname, num)
            aliases = [split_key(ak, av)[1] for ak, av in posts.items() if av.get("same_as") == k]
            files = [fname] + sorted(aliases)
            index_lines.append(label)
            blocks.append("\n".join([
                "=" * 60,
                label.upper(),
                f"Número: {num:03d}  |  Pasta: {folder}  |  Arquivo: " + "  |  ".join(files),
                f"Feito por: {p.get('by', 'Empire Studios')}",
                "",
                "YOUTUBE",
                f"Título: {p['youtube_title']}",
                "Descrição e Tags:",
                p["youtube_description"],
                "",
                "TIKTOK",
                p["tiktok"],
                "",
                "INSTAGRAM",
                p["instagram"],
                "",
                "SNAPCHAT",
                p["snapchat"],
            ]))

        out = [make_header(folder, len(entries)), "\n".join(index_lines), *blocks]
        with open(out_path, "w", encoding="utf-8-sig", newline="\r\n") as fh:
            fh.write("\n\n".join(out) + "\n")
        written.append(out_path)
    return written


if not a.sync:
    raw = re.sub(r'[<>:"/\\|?*]', "", a.name).strip().rstrip(".")
    if raw.lower().endswith(".mp4"):
        raw = raw[:-4].strip()
    base_name = strip_num(raw)
    if not base_name: sys.exit("empty file name")
    if not os.path.isfile(a.video): sys.exit(f"no such video: {a.video}")

    folder = a.folder or classify_video(a.video)
    # Keep existing number and filename when replacing an already-listed video in the same folder
    existing = next(
        (k for k, v in posts.items()
         if split_key(k, v)[0] == folder and strip_num(split_key(k, v)[1][:-4]).lower() == base_name.lower()),
        None)
    if existing:
        key = existing
        _, fname = split_key(existing, posts[existing])
        num = extract_num(existing, posts[existing])
        if num is None:
            num = max((extract_num(k, v) or 0 for k, v in posts.items() if split_key(k, v)[0] == folder), default=0) + 1
    else:
        num = max((extract_num(k, v) or 0 for k, v in posts.items() if split_key(k, v)[0] == folder), default=0) + 1
        fname = f"{num:03d} - {base_name}.mp4"
        key = f"{folder}/{fname}"

    if a.social:
        entry = {"folder": folder, "num": num, "by": a.by, **read_social(a.social)}
    elif key in posts:
        entry = {"folder": folder, "num": num, **posts[key]}
    else:
        sys.exit("NOT SAVED: a new video needs --social texts.json with " + ", ".join(FIELDS))

    dest_dir = os.path.join(finais, folder)
    os.makedirs(dest_dir, exist_ok=True)
    shutil.copy2(a.video, os.path.join(dest_dir, fname))
    posts[key] = entry
    ordered_posts = dict(sorted(posts.items(), key=sort_key))
    with open(database, "w", encoding="utf-8") as fh:
        json.dump(ordered_posts, fh, ensure_ascii=False, indent=1)
    posts = ordered_posts
    print(f"saved {folder}/{fname} in {finais} ({len(posts)} videos listed)")

written_listings = write_listings() if posts else []

drive = os.environ.get("EMPIRE_DRIVE") or next((p for letter in "DEFGHIJKLMNOPQRSTUVWXYZ" for root in ("Meu Drive", "My Drive")
                                                if os.path.isdir(p := f"{letter}:\\{root}\\Videos finais")), None)
if not drive:
    sys.exit("WARNING: Google Drive folder 'Videos finais' not found (is Google Drive running?). Saved on this PC only.")
try:
    sent = 0
    for key, entry in sorted(posts.items(), key=sort_key):
        folder, fname = split_key(key, entry)
        src = local_path_for(key, entry)
        if not os.path.isfile(src): continue
        dst_dir = os.path.join(drive, folder)
        dst = os.path.join(dst_dir, fname)
        if os.path.isfile(dst):
            s, d = os.stat(src), os.stat(dst)
            if s.st_size == d.st_size and abs(s.st_mtime - d.st_mtime) < 2: continue
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copy2(src, dst)
        sent += 1
        print(f"sent to Drive: {folder}/{fname}")
    for lp in written_listings:
        if os.path.isfile(lp):
            shutil.copy2(lp, os.path.join(drive, os.path.basename(lp)))
    print(f"Drive ok: {drive} ({sent} video(s) sent, {len(written_listings)} title file(s) updated)")
except OSError as e:
    sys.exit(f"WARNING: could not copy to Google Drive ({e}). Saved on this PC only.")
