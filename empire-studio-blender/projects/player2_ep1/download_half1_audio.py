"""Download all 70 Half 1 voice lines (v09..v78) + 2 permanent Cinema 2.5 music tracks from ElevenLabs step JSONs."""
import json
import subprocess
import urllib.request
import wave
from pathlib import Path

STEPS_DIR = Path(r"C:\Users\Administrador\.gemini\antigravity\brain\69367186-34e2-4eb2-8cc9-e97a4eab84e5\.system_generated\steps")
STUDIO_ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos\empire-studio-blender")
EP1_DIR = STUDIO_ROOT / "projects" / "player2_ep1"
LINES_DIR = EP1_DIR / "audio" / "lines"
MUSIC_DIR = STUDIO_ROOT / "sfx" / "music"
LINES_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_DIR.mkdir(parents=True, exist_ok=True)

# Ordered exact session_id -> (line_num, speaker, tag) mapping for lines 9..78!
ORDERED_LINES = [
    # Batch 1 (step 272: lines 9..28)
    ("YlYlTYtH59JmifgB5Xcu", 9, "kyle", "b1"),
    ("X5Jyfj4YCBr9RnI3f9wv", 10, "marcus", "b1"),
    ("JRWSftHT1WbNqt4RAfqx", 11, "brian", "b1"),
    ("7tTNv2AC6tjzzBIAKIOT", 12, "kyle", "b1"),
    ("0hRqk5ais02R0Om1er3d", 13, "josh", "b1"),
    ("OpyRQxRLOcSdxvvFJVqb", 14, "brian", "b1"),
    ("IhZYFzzc7Zco9BAkp6Hm", 15, "kyle", "b1"),
    ("VMEOc6WktdunjFKVgN8h", 16, "brian_vo", "b1"),
    ("3VdG7NW4QndGy6nakMDT", 17, "marcus", "b1"),
    ("DEdxCE6ojhkZ2YQ2SlK2", 18, "maya", "b1"),
    ("qpfHeUpv0gB0R5N8VBCE", 19, "brian", "b1"),
    ("lvcYT9HJ0FOEaUHACnJ5", 20, "josh", "b1"),
    ("QTe8w2uCVosB0IULq6Gg", 21, "nana", "b1"),
    ("wmpY7z9ePCKUQWNNCveE", 22, "brian", "b1"),
    ("4bjRGZYCE8V1vVua0EyV", 23, "nana", "b1"),
    ("R46aQqt8Q4zRRcdvKgi7", 24, "brian", "b1"),
    ("8L7Xk48PGsEkZsiNkxMw", 25, "nana", "b1"),
    ("6ysyBxeNEGkhWAxOow9o", 26, "thought", "b1"),
    ("GIq0nDH7q4xD6L47bB5A", 27, "system", "b1"),
    ("NU7pXuUnXlJVWlvBVuKo", 28, "brian", "b1"),
    # Batch 2 (step 273: lines 29..48)
    ("KMy6sYJS7UtsEpbKTL2Z", 29, "system", "b2"),
    ("ewKLu2E6FwAw5EzbxEpu", 30, "brian", "b2"),
    ("wifBXXlCFofOUl7rV6k5", 31, "system", "b2"),
    ("BOBNETx9EGcEixsbD0eq", 32, "brian", "b2"),
    ("cDvQZGSso7RlB7NTEROn", 33, "brian", "b2"),
    ("DGqNcaaET0LNNqgbMaby", 34, "system", "b2"),
    ("3hos2zZBY1NO1JvuWVJ5", 35, "brian", "b2"),
    ("84zhivBre6jAecjRJq7a", 36, "system", "b2"),
    ("5xBQSMhR1mA8z5Eyshn6", 37, "brian", "b2"),
    ("XJgyHMyfFAlf3iX4fFGu", 38, "system", "b2"),
    ("A94XgeJ25jvwgy58L2iF", 39, "brian", "b2"),
    ("q4hQsTqq0LigdvnAC6sx", 40, "josh", "b2"),
    ("eZE4hrEgZqNyWDyrEKL5", 41, "brian", "b2"),
    ("v0nb47RXUQAsiH81lZVy", 42, "josh", "b2"),
    ("zWNfqW6G3zPhGl27gWep", 43, "brian", "b2"),
    ("21Oupr4zqT3bvsttn9j8", 44, "josh", "b2"),
    ("YaSnaovCpU8EBlxMCxXm", 45, "brian", "b2"),
    ("NRGJ3GnRqjDn2B37iSI3", 46, "josh", "b2"),
    ("mNydMaRVyX0dODzqH3kj", 47, "brian", "b2"),
    ("KLOZBsKU2NHsqqJrTY4H", 48, "brian", "b2"),
    # Batch 3 (step 274: lines 49..68)
    ("ISukNacLWfgltX7TKQ1x", 49, "kyle", "b3"),
    ("70bJdHgdI0fePRCASYdT", 50, "brian", "b3"),
    ("Mzs7Ac73vP0VaHMBt1BS", 51, "kyle", "b3"),
    ("KHQFA62fGfYRWILQolyl", 52, "brian", "b3"),
    ("lsPDHu7iouMi9R0uriWI", 53, "kyle", "b3"),
    ("1vaWk2QfqpNbRsLfyG54", 54, "brian", "b3"),
    ("oLMl1v4cXdvvB0Zs9bnt", 55, "kyle", "b3"),
    ("ZJyz4q1PX2RnDeg2XXjm", 56, "system", "b3"),
    ("Rpevxy4QEQ2d9cFXPH3G", 57, "brian", "b3"),
    ("27d8dw5tFGpVmeTEQrGS", 58, "kyle", "b3"),
    ("aNxiijA438ru4jH5EFEJ", 59, "josh", "b3"),
    ("7SVBQoj3cKYfscvMNaf7", 60, "brian", "b3"),
    ("zVUs25vWPPGW6L56inbZ", 61, "thought", "b3"),
    ("qv4ssoHflNcSxX1R67s5", 62, "brian", "b3"),
    ("yN4A4I9x6qwNibqkWJve", 63, "kyle", "b3"),
    ("eFtaY539GXYz5GC9S5s9", 64, "system", "b3"),
    ("3XbJwaGeQmQK4Z69s12S", 65, "system", "b4"),
    ("WSmn0Qhn3X0lcmnBUIzo", 66, "brian", "b4"),
    ("O7ivIh0UptdSNucpVJBG", 67, "brian_vo", "b4"),
    ("GTfo1qBjUTNtIePeOYxp", 68, "josh", "b4"),
    # Batch 4 (step 275: lines 69..78)
    ("3FqSBwQWsRzqZRWSPG4B", 69, "brian", "b4"),
    ("Hocd1z3DCExGTGZuksGY", 70, "josh", "b4"),
    ("kNl4295bopBhZEME5H6C", 71, "nana", "b4"),
    ("ID6j1h0JZwlt8qifceW3", 72, "brian", "b4"),
    ("bgfAz3kXNYHzfAuQhMZa", 73, "nana", "b4"),
    ("IPXdMLzFy5FAIfCKjFgn", 74, "pa", "b4"),
    ("0Jxh4BEpanRuQ5f2U0UB", 75, "brian", "b4"),
    ("1dPCZE9pNHHQ8m0Yasiv", 76, "system", "b4"),
    ("I89lp6tSfHQO80fINVzc", 77, "system_flat", "b4"),
    ("xCgHyB3ynPxSw81FZNjk", 78, "brian", "b4"),
]

MUSIC_URLS = {
    "p2_system_theme.mp3": "https://elevenlabsusercontent.com/database/workspace/119897a5a32e42ed915f1983d7dc1c1f/content_generation/Iw2Vy0v4h9ximu65c58V/C9h0NJZ9SZePIigE6Rgc/content.mp3?response-content-disposition=attachment%3B%20filename%3D%22ElevenLabs_audio_elevenlabs-music-v2-5_Instrumental%20an_2026-12-16T16%3A20%3A34.mp3%22%3B%20filename%2A%3DUTF-8%27%27ElevenLabs_audio_elevenlabs-music-v2-5_Instrumental%2520an_2026-12-16T16%253A20%253A34.mp3&Expires=1797447600&KeyName=assets-cdn-key-1&Signature=78EdGyNHxpB4AMv_UhO5ed1ceZg=",
    "p2_action_overclock.mp3": "https://elevenlabsusercontent.com/database/workspace/119897a5a32e42ed915f1983d7dc1c1f/content_generation/UxdRYR9IWg7TYIxMEngB/wPD3tw63Eb6p0CRvFLc5/content.mp3?response-content-disposition=attachment%3B%20filename%3D%22ElevenLabs_audio_elevenlabs-music-v2-5_High-energy%20ins_2026-12-16T16%3A20%3A27.mp3%22%3B%20filename%2A%3DUTF-8%27%27ElevenLabs_audio_elevenlabs-music-v2-5_High-energy%2520ins_2026-12-16T16%253A20%253A27.mp3&Expires=1797447600&KeyName=assets-cdn-key-1&Signature=hgKCiPQ87R8RalBaxO4_mVQcgQo=",
}

def get_ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"

def dl_file(url: str, dest: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=45) as r:
        dest.write_bytes(r.read())

def to_wav_and_dur(mp3: Path, wav: Path, channels: int = 1) -> float:
    subprocess.run(
        [get_ffmpeg(), "-y", "-i", str(mp3), "-ac", str(channels), "-ar", "48000", "-sample_fmt", "s16", str(wav)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    with wave.open(str(wav), "rb") as wf:
        return round(wf.getnframes() / float(wf.getframerate()), 3)

# 1. Download permanent music tracks
for mname, murl in MUSIC_URLS.items():
    mp = MUSIC_DIR / mname
    if not mp.exists() or mp.stat().st_size < 10000:
        dl_file(murl, mp)
    dur = to_wav_and_dur(mp, mp.with_suffix(".wav"), channels=2)
    print(f"[MUSIC SAVED] {mp.name} ({dur}s)")

# 2. Extract session_id -> url from steps 272..275
url_by_session = {}
for step_num in (272, 273, 274, 275):
    data = json.loads((STEPS_DIR / str(step_num) / "output.txt").read_text(encoding="utf8"))
    for gen in data.get("generations", []):
        cu = gen.get("content_url") or gen.get("thumbnail_url")
        if cu:
            for sid in data.get("session_ids", []):
                if f"/{sid}/" in cu:
                    url_by_session[sid] = (cu, gen.get("prompt", ""))
    for gl in data.get("generation_links", []):
        du = gl.get("download_url")
        if du:
            for sid in data.get("session_ids", []):
                if f"/{sid}/" in du and sid not in url_by_session:
                    url_by_session[sid] = (du, "")

manifest = []
missing = []
for sid, num, spk, blk in ORDERED_LINES:
    if sid not in url_by_session:
        missing.append((num, sid))
        continue
    url, pr = url_by_session[sid]
    mp3 = LINES_DIR / f"v{num:02d}_{spk}.mp3"
    wav = LINES_DIR / f"v{num:02d}_{spk}.wav"
    if not mp3.exists() or mp3.stat().st_size < 2000:
        dl_file(url, mp3)
    dur = to_wav_and_dur(mp3, wav, channels=1)
    manifest.append({"line": num, "block": blk, "speaker": spk, "file": wav.name, "dur": dur, "prompt": pr})

out_m = EP1_DIR / "audio" / "half1_voice_manifest.json"
out_m.write_text(json.dumps(manifest, indent=2), encoding="utf8")
print(f"[VOICES SAVED] {len(manifest)}/70 downloaded & converted to 48kHz WAV! Missing: {len(missing)}")
if missing:
    print("MISSING:", missing)
for blk in ("b1", "b2", "b3", "b4"):
    bl = [m for m in manifest if m["block"] == blk]
    print(f"  {blk}: {len(bl)} lines, speech_sum={sum(m['dur'] for m in bl):.1f}s")
