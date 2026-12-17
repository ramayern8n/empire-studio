"""Empire Cinema 2.5 — PLAYER 2 Episode 1 (HALF 2: Blocks 5-9, Lines 79-162)
Downloads all 84 ElevenLabs voices + 2 new permanent music tracks (`p2_climax_divide_by_zero`, `p2_retro_player0`),
converts to 48kHz WAV, builds all 5 Cinema Stereo Mixes (`b5_mix.wav`..`b9_mix.wav`),
exports `lipsync_b5..b9.json` & `half2_timeline.json`!
"""
import json
import math
import subprocess
import urllib.request
import wave
from pathlib import Path
import numpy as np

ROOT = Path(r"c:\Users\Administrador\Desktop\Empire studio videos")
STUDIO_BLENDER = ROOT / "empire-studio-blender"
EP1_DIR = STUDIO_BLENDER / "projects" / "player2_ep1"
AUDIO_DIR = EP1_DIR / "audio"
LINES_DIR = AUDIO_DIR / "lines"
PROC_DIR = AUDIO_DIR / "_proc"
LINES_DIR.mkdir(parents=True, exist_ok=True)
PROC_DIR.mkdir(parents=True, exist_ok=True)
MUSIC_DIR = STUDIO_BLENDER / "sfx" / "music"
MUSIC_DIR.mkdir(parents=True, exist_ok=True)

STEPS_DIR = Path(r"C:\Users\Administrador\.gemini\antigravity\brain\69367186-34e2-4eb2-8cc9-e97a4eab84e5\.system_generated\steps")

import sys
sys.path.insert(0, str(EP1_DIR))
import build_half1_audio as h1

SR = h1.SR
FPS = h1.FPS

# Exact ordered Half 2 lines (79..162) paired with session_ids
HALF2_LINES = [
    # Block 5 (79..91)
    (79,  "b5", "kyle",      "HHj8eWMBb17IWv7k8ZJV", "[sneering, smug] Careful, Rope Boy. Floor's still slippery."),
    (80,  "b5", "brian",     "ExJo7eBSRTrQ84jRqxFn", "[calm, confident] Not today."),
    (81,  "b5", "kyle",      "p2dlbrgFeVXjucsHTdax", "[furious, spluttering] ...That was luck!"),
    (82,  "b5", "marcus",    "PxIPwuYVlaAZlNSdeY9H", "[laughing] Dude, you've got spaghetti all over your jacket!"),
    (83,  "b5", "brian_vo",  "REl2Ww0LZ42WsN2oUjZC", "[confident, cool] Every joke he made about me, I paid back. With interest."),
    (84,  "b5", "kyle",      "ADa44Ptvla5tbpUYW35j", "[furious, shouting] Gate-to-gate race! Right now!"),
    (85,  "b5", "marcus",    "Fcgq1jLOnyTQVc8eNXfP", "[hyped, excited] Everybody, live! Rope Boy versus Kyle!"),
    (86,  "b5", "brian",     "1Wql18jTHbEreIyWh542", "[low, intense] Skill: Overclock."),
    (87,  "b5", "marcus",    "lhhanRRsNP55dDalY3IT", "[screaming, stunned] Wait—HE'S A BLUR! Brian takes the lead! Who IS this guy?!"),
    (88,  "b5", "kyle",      "alOh1BQg5IWyQVgNfV4y", "[gasping, panicked] No, no, no, no!"),
    (89,  "b5", "crowd",     "nYgDt8rjKJVsMsRq8W63", "[cheering, chanting loudly] Brian! Brian! Brian!"),
    (90,  "b5", "brian",     "m9FbmWITbnPDy5YhjdeF", "[smirking, cool] Nice jacket, Kyle. Looks great with spaghetti sauce."),
    (91,  "b5", "system",    "La76BMDmF1QZjrRMXJjN", "[cheerful, polite] Bonus Quest: post the clip! Reward: one thousand XP!"),
    # Block 6 (92..111)
    (92,  "b6", "brian_vo",  "6MNMDacq3UYKMrZRrRNs", "[quiet, reflective] I posted it. It felt incredible. For about twenty-four hours."),
    (93,  "b6", "marcus",    "8NeDGDnAC6eCv8hofoI5", "[thrilled, hyped] Forty thousand views! Sit with us, man—forget the nerd table!"),
    (94,  "b6", "josh",      "HH8OBTcADD61foQtIa53", "[quiet, hurt] Hey. You skipped practice again."),
    (95,  "b6", "brian",     "vTOC2W4MY7TfpHZvPEfG", "[cold, dismissive] I'm level thirty, Josh. I don't need practice anymore."),
    (96,  "b6", "maya",      "yNndXB0JukuwvEPLjcgg", "[quiet, disappointed] ...Honestly? I liked the guy with a meatball on his head better."),
    (97,  "b6", "nana_vm",   "SqvANjGqukgQFTG7DQXa", "[warm, gentle, slightly worried] Brian, honey? Your soup got cold. Call me when you can."),
    (98,  "b6", "system",    "aMtm1RnfynxF2CeipEqH", "[cheerful, chilling] Humanity: thirty-one percent! Great progress!"),
    (99,  "b6", "brian",     "9vTU5M5FzNknBbIPrL0O", "[confused, startled] ...Wait. \"Progress\"?!"),
    (100, "b6", "brian",     "vpx5t9gLOpjConEfulrq", "[whispering, cautious] Kyle?"),
    (101, "b6", "kyle",      "Sv0rWGNLJ19fLpby1hkB", "[tired, hollow] Come to gloat? Pull up a chair. There are nineteen empty ones."),
    (102, "b6", "brian",     "WtwO0MVdLnh4nticsjTr", "[quiet, gentle] Where are your parents?"),
    (103, "b6", "kyle",      "lIb0edlGK7xsDMTQAzUM", "[flat, sad] Milan. Or Singapore. My dad promised he'd make my birthday. He wired five hundred bucks instead."),
    (104, "b6", "brian",     "r1VnhRkmQEMlEQLtQnZp", "[softly] ...Kyle, why did you click Accept?"),
    (105, "b6", "kyle",      "NzjKguW9Isuw0o9r4KIt", "[quiet, bitter] Because I wanted somebody to look at me. And once I saw the penalty... I couldn't stop."),
    (106, "b6", "kyle",      "4HeyaTX2dnrHRxXLc3ty", "[serious, grim] Every Player gets a Target. Mine was \"humiliate the weakest kid in range—or get deleted.\" You."),
    (107, "b6", "brian",     "XK1VXdaNs1f3mp7ZUXZQ", "[slowly, horrified] And my target..."),
    (108, "b6", "kyle",      "ojy3RuduNtJ4AsCv8q6S", "[grim] Was me. Look at last year's photo. Nobody even remembers who stood next to the trophy."),
    (109, "b6", "kyle",      "8yWLi8vrl3CoO2OEob8K", "[low, heavy] When our levels match, the Final Quest locks in. Winner stays. Loser gets deleted."),
    (110, "b6", "brian",     "fzGix2NcgqzfHZasXon7", "[shocked, whispering] Deleted?!"),
    (111, "b6", "system",    "zSCWEZvV2dSqQ2g1h3lw", "[cheerful, crisp] Levels matched: thirty-eight to thirty-eight! Final Quest unlocked! Friday, three P.M., school gym!"),
    # Block 7 (112..120)
    (112, "b7", "josh",      "4NhLSzBBCcbrzr5RBRpj", "[pleading, worried] Brian, stop! You haven't slept in two days!"),
    (113, "b7", "brian",     "zLrsHoVPPBUvzh7nFRTf", "[ragged, terrified, frantic] If I lose tomorrow, I disappear, Josh! I don't need sleep!"),
    (114, "b7", "josh",      "pQuGoiL8m4NRBSXCvTv3", "[soft, heartfelt] You need us."),
    (115, "b7", "brian",     "p9xfQUS3BdtYpCTcQbsu", "[snapping, furious, shouting] I don't need ANYONE! Skill: Overclock!"),
    (116, "b7", "system",    "zxRm3O4OFdJOc22SKrR9", "[bright, chilling, polite] Humanity: zero percent. Congratulations! Cold Mode unlocked. All distractions removed."),
    (117, "b7", "josh",      "yFAdtawaWK72gXPF6NiF", "[quiet, heartbroken] ...I don't even know who you are anymore."),
    (118, "b7", "nana",      "bIBJlPaSKdtTsWyiBaML", "[softly, warm, hopeful] Brian? I made your favorite..."),
    (119, "b7", "brian",     "BfuTwelugyFgG7PrKW39", "[dead flat, cold, monotone] Busy, Nana."),
    (120, "b7", "brian_vo",  "3jcZvFSZRQ5t8yJuPUMq", "[flat, hollow, quiet] The worst thing about zero percent? You don't feel cold. You don't feel anything."),
    # Block 8 (121..145)
    (121, "b8", "system",    "hdsiQLjjKwS7eUh98w6P", "[calm, solemn] Final Quest. Nine seconds remaining."),
    (122, "b8", "kyle",      "4tnOtBQSqKcYpVsQcyvW", "[low, pained, regretful] Nothing personal, Brian."),
    (123, "b8", "thought",   "urvAM5iEs3vxjC3qTDoA", "[soft, emotional, surprised] ...Josh. You still came."),
    (124, "b8", "brian",     "woynPS2Bs4CHIiRMxxwV", "[sharp, grinning, confident] Wait. I finally read the fine print, Kyle."),
    (125, "b8", "kyle",      "6ne6o2EQc5GEeH4uK1AM", "[confused, urgent] What are you doing?! Five seconds!"),
    (126, "b8", "brian",     "tE4RtbvOZ1VkW0TMcT8u", "[steady, intense, smart] The rule says the loser gets deleted. It's math! If we're on the SAME team... there IS no loser."),
    (127, "b8", "brian",     "AP37vhcj5UL3bhAetu8r", "[clear, heroic] Invite to Party: Kyle!"),
    (128, "b8", "system",    "xlCCt13Rwa1S6ITpjUxZ", "[alarmed, glitching, urgent] Error! Invite rejected! Players must remain enemies!"),
    (129, "b8", "kyle",      "NmqnrpGvcqnjF9BdSWj8", "[shaking, emotional] If this fails, we BOTH get deleted! Why would you risk that for me?!"),
    (130, "b8", "brian",     "NHZ9mBvQ4gxc10J0FAGo", "[quiet, honest, warm] Because nobody ever teamed up with you."),
    (131, "b8", "kyle",      "RO6BkHsB4k9brh9QksF5", "[whispering, emotional] ...Accept."),
    (132, "b8", "system",    "iPuUerq2nMWYdYCA2cYa", "[glitching wildly, alarmed] Critical error! No loser detected! Divide by zero! Stealth mode offline! Spawning Antivirus: The Trial!"),
    (133, "b8", "marcus",    "Er6nZ1G2zrKqM5yvmG4l", "[screaming, stunned] WAIT—ARE THOSE GIANT FLOATING WINDOWS?!"),
    (134, "b8", "kyle",      "F45LWsvuRA6K7F1ezMdO", "[fierce, shouting] Eat Level Thirty-Eight!"),
    (135, "b8", "kyle",      "UzyUKoDG9K9jFAdr1hKD", "[panicking, shocked] Zero damage?!"),
    (136, "b8", "brian",     "rbts5Wo5ySzFL2aW4vqN", "[excited, urgent, brilliant] It's a computer! It predicts normal attacks! Everybody—do something SO STUPID it can't calculate it!"),
    (137, "b8", "erik",      "twLPJ2oACWjKalp0QBf2", "[timid, yelling heroically] I'M THROWING MY TUNA SANDWICH!"),
    (138, "b8", "system",    "CN0OaLlepy84MVmDHyo0", "[short-circuiting, confused] Tuna... sandwich?! Cannot calculate! Critical hit!"),
    (139, "b8", "maya",      "u50x61ciDtmp9BpHhTZ8", "[grinning, playful, shouting] Backwards blind shot—try calculating THAT!"),
    (140, "b8", "josh",      "hl4SXkgbUSNuOHM9B57J", "[shouting, hyped] Brian! Kyle! NOW!"),
    (141, "b8", "system",    "7GdDUVHFG9eeJZYGi07Y", "[cheerful, grand, glitching] Unauthorized Co-op Skill unlocked: BEST FRIENDS!"),
    (142, "b8", "kyle",      "RhvFqV3KPfsxorD3qN3z", "[mortified, shouting] I am NOT calling it that!"),
    (143, "b8", "brian",     "OuuP3MliAMbvkXXyYfYP", "[grinning, laughing] Too late, it's locked in!"),
    (144, "b8", "kyle",      "9Du4O458KVjbqOnU6FtM", "[groaning, then fierce shouting] ...We're renaming it later. FIRE!"),
    (145, "b8", "system",    "Txv4Ffv5VtRtzXvI9z4y", "[fading, soft, gentle] Quest... complete."),
    # Block 9 (146..162)
    (146, "b9", "system",    "DgyoOKsbavD9YkE6iyw6", "[strangely warm, gentle] Humanity: one percent. And rising."),
    (147, "b9", "kyle",      "ZaxtxVmMJmSZhGE6HpP9", "[quiet, sincere, apologetic] ...I'm sorry. For the rope. For all of it."),
    (148, "b9", "brian",     "Y68YtV8VaJsPq15gm2p5", "[gentle, smiling] Tell Josh."),
    (149, "b9", "kyle",      "98QrPiInvIRCZ8NiDTKb", "[awkward, sincere] Josh. Sorry about the locker."),
    (150, "b9", "josh",      "rSHcbYVfgzlaac80MZu9", "[grinning, playful] You owe me a pie."),
    (151, "b9", "brian",     "4rVyf8cw9wmXINVKjg5z", "[quiet, sincere] And Josh... I'm sorry I pushed you."),
    (152, "b9", "josh",      "z0Wjhk2BVh3jiQXETzY8", "[laughing, warm] Are you kidding? You launched me fifteen feet. Best ride of my life."),
    (153, "b9", "brian_vo",  "X8eAlTrNCCAqkJXWbuxA", "[warm, smiling, playful] Next day, Kyle sat at our table and ate his pie. He still refuses to say \"Best Friends.\" He calls it \"The Skill.\""),
    (154, "b9", "maya",      "fZn9zSSu6jnFKbEWQrOL", "[warm, smiling, teasing] Hey, Rope Boy. Mind if I sit here?"),
    (155, "b9", "brian",     "exznjYuBHwLFg8QK7D7P", "[flustered, happy, blushing] Uh—yes! I mean, yeah, totally cool!"),
    (156, "b9", "brian_vo",  "wUfkHbdcxlMEv0Yoqhe3", "[curious, engaging] So tell me in the comments: if a System offered you power, would you hit Accept? Or would you read the fine print?"),
    (157, "b9", "brian",     "VhdvfP0zT00ZPzzh5rGq", "[relaxed, gentle] Nana, I think I'm done with games for a while."),
    (158, "b9", "nana",      "qJbp3oGSbzulaVag3BwW", "[warm, amused] Good. Nothing beats the old arcade anyway. Did you eat your soup?"),
    (159, "b9", "brian",     "TSliynTBFGVID2nMfwM3", "[smiling, cheerful] Yes, Nana."),
    (160, "b9", "nana",      "Psc1JGZbCZ8BT50KqAr9", "[warm, chuckling] Liar."),
    (161, "b9", "system_8b", "doscT3xtBcgnkxTQDfxL", "[soft, polite, mysterious] Player Zero detected. Welcome back."),
    (162, "b9", "nana",      "WfvgoOig9zu02wATuCWR", "[calm, cool, badass smirk] ...Guess I'm coming out of retirement."),
]

MUSIC_URLS = {
    "p2_climax_divide_by_zero": "https://elevenlabsusercontent.com/database/workspace/119897a5a32e42ed915f1983d7dc1c1f/content_generation/9CWBNQPh2uPE1rU64ig4/l8lHvHaQMk3AxFc23C9m/content.mp3?Expires=1797451200&KeyName=assets-cdn-key-1&Signature=fvZ1TnpCspEMptVUoI-tB78eWEo=",
    "p2_retro_player0": "https://elevenlabsusercontent.com/database/workspace/119897a5a32e42ed915f1983d7dc1c1f/content_generation/OfccYUEYnsic1zxLhXNT/iGbFasFjd3uRsRKuF6Rt/content.mp3?Expires=1797451200&KeyName=assets-cdn-key-1&Signature=hmD90QBHhbdakV803q2iysCiYn4=",
}


def download_url(url: str, dest: Path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        dest.write_bytes(resp.read())


def extract_session_urls() -> dict:
    url_map = {}
    for st in (577, 578, 579, 580, 581):
        fp = STEPS_DIR / str(st) / "output.txt"
        if not fp.exists():
            continue
        data = json.loads(fp.read_text(encoding="utf8"))
        # Build generation_id -> download_url
        links = {g["generation_id"]: g.get("download_url") or g.get("fallback_download_url") for g in data.get("generation_links", [])}
        for s_item in data.get("sessions", []):
            sid = s_item.get("session_id")
            for g in s_item.get("generations", []):
                gid = g.get("id")
                u = links.get(gid) or g.get("content_url")
                if sid and u:
                    url_map[sid] = u
        # Fallback: scan media/generations directly if flat
        for g in data.get("generations", []):
            gid = g.get("id")
            u = links.get(gid) or g.get("content_url")
            if u:
                # extract session_id from url path /content_generation/<sid>/
                parts = u.split("/content_generation/")
                if len(parts) > 1:
                    sid = parts[1].split("/")[0]
                    url_map[sid] = u
    return url_map


def download_all():
    ff = h1.get_ffmpeg()
    for name, url in MUSIC_URLS.items():
        mp3 = MUSIC_DIR / f"{name}.mp3"
        wav = MUSIC_DIR / f"{name}.wav"
        if not mp3.exists() or mp3.stat().st_size < 10000:
            download_url(url, mp3)
        if not wav.exists() or wav.stat().st_size < 10000:
            subprocess.run([ff, "-y", "-i", str(mp3), "-ac", "2", "-ar", str(SR), "-sample_fmt", "s16", str(wav)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[MUSIC OK] {name}.wav ({wav.stat().st_size // 1024} KB)")

    url_map = extract_session_urls()
    print(f"[URLS EXTRACTED] {len(url_map)}/84 sessions mapped")
    manifest = []
    missing = 0
    for ln, blk, spk, sid, prompt in HALF2_LINES:
        stem = f"v{ln:03d}_{spk}"
        mp3 = LINES_DIR / f"{stem}.mp3"
        wav = LINES_DIR / f"{stem}.wav"
        if not wav.exists() or wav.stat().st_size < 2000:
            u = url_map.get(sid)
            if not u:
                print(f"[MISSING URL] line {ln} sid={sid}")
                missing += 1
                continue
            download_url(u, mp3)
            subprocess.run([ff, "-y", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(wav)],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with wave.open(str(wav), "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
        manifest.append({"line": ln, "block": blk, "speaker": spk, "file": wav.name, "dur": round(dur, 3), "prompt": prompt})

    (AUDIO_DIR / "half2_voice_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf8")
    print(f"[HALF2 DOWNLOADED] {len(manifest)}/84 lines ready! Missing: {missing}")
    return manifest


PRE_GAPS_H2 = {
    # B5: Cafeteria payback (79-83) -> Gate race (84-90) -> Bonus Quest cliff (91)
    79: 0.45, 80: 0.20, 81: 0.65, 82: 0.25, 83: 0.55,
    84: 0.75, 85: 0.25, 86: 0.35, 87: 0.35, 88: 0.20, 89: 0.25, 90: 0.50, 91: 0.65,
    # B6: Popular table (92-96) -> Voicemail & 31% (97-99) -> Kyle Mansion (100-111)
    92: 0.45, 93: 0.35, 94: 0.55, 95: 0.25, 96: 0.40,
    97: 0.85, 98: 0.55, 99: 0.35,
    100: 1.15, 101: 0.45, 102: 0.50, 103: 0.30, 104: 0.55, 105: 0.35, 106: 0.40, 107: 0.35, 108: 0.25, 109: 0.45, 110: 0.25, 111: 0.55,
    # B7: 3AM Gym Overclock push (112-115) -> 4s SILENCE -> Cold Mode (116-117) -> Gate Nana & Glass (118-120)
    112: 0.55, 113: 0.22, 114: 0.35, 115: 0.22,
    116: 1.60, 117: 4.10,  # 4 FULL SECONDS OF CHILLING SILENCE!!
    118: 0.95, 119: 0.25, 120: 0.65,
    # B8: Final Quest 0:09 -> Josh -> Divide by Zero -> Accept -> THE TRIAL -> Tuna Sandwich -> BEST FRIENDS!
    121: 0.55, 122: 0.35, 123: 0.65, 124: 0.55, 125: 0.22, 126: 0.28, 127: 0.30, 128: 0.25, 129: 0.35, 130: 0.45, 131: 0.80,
    132: 0.75, 133: 0.30, 134: 0.35, 135: 0.55, 136: 0.25, 137: 0.35, 138: 0.35, 139: 0.25, 140: 0.30, 141: 0.35, 142: 0.20, 143: 0.20, 144: 0.25, 145: 1.55,
    # B9: Gym apologies (146-152) -> Cafeteria pie & Maya (153-156) -> Night Porch Player Zero (157-162)
    146: 0.55, 147: 0.45, 148: 0.28, 149: 0.25, 150: 0.22, 151: 0.45, 152: 0.22,
    153: 0.90, 154: 0.40, 155: 0.20, 156: 0.50,
    157: 1.05, 158: 0.25, 159: 0.20, 160: 0.22, 161: 1.15, 162: 0.45,
}
TAIL_H2 = {"b5": 1.15, "b6": 1.35, "b7": 1.40, "b8": 1.50, "b9": 2.20}
ON_CAM_H2 = {"brian", "kyle", "josh", "nana", "maya", "marcus", "erik"}


def process_h2_voice(entry: dict):
    src = LINES_DIR / entry["file"]
    spk = entry["speaker"]
    stem = src.stem
    if spk == "thought":
        st, dry = h1.make_cinema_thought_stereo(src, stem)
        return st, len(dry) / SR, dry
    if spk == "system":
        af = "highpass=f=150,equalizer=f=3300:t=q:w=1.3:g=3.5,aecho=0.88:0.88:16|34:0.20|0.09"
    elif spk == "system_8b":
        af = "highpass=f=280,lowpass=f=4600,equalizer=f=2400:t=q:w=1.4:g=4.0,aecho=0.85:0.85:22|48:0.22|0.10"
    elif spk == "nana_vm":
        # Cozy telephone voicemail filter!
        af = "highpass=f=380,lowpass=f=2800,equalizer=f=1400:t=q:w=1.2:g=3.0"
    else:
        af = "highpass=f=85,equalizer=f=2800:t=q:w=1.2:g=1.8"
    clip = h1.load_audio(src, channels=1, af=af, cache_name=f"_proc_{stem}.wav")
    clip = h1.normalize_rms(h1.trim_edges(clip, thresh=0.011, pad_s=0.045), target_rms=0.150, peak_cap=0.88)
    return clip, len(clip) / SR, clip


def mix_block_h2(bid: str, entries: list[dict]) -> dict:
    processed = []
    cur_t = 0.0
    for e in entries:
        ln = e["line"]
        clip, dur_s, mono_ref = process_h2_voice(e)
        cur_t += PRE_GAPS_H2.get(ln, 0.30)
        t0, t1 = cur_t, cur_t + dur_s
        processed.append({
            "line": ln, "speaker": e["speaker"], "prompt": e["prompt"],
            "t0": round(t0, 3), "t1": round(t1, 3), "dur": round(dur_s, 3),
            "f0": int(round(t0 * FPS)) + 1, "f1": int(round(t1 * FPS)) + 1,
            "clip": clip, "mono_ref": mono_ref,
        })
        cur_t = t1

    total_dur = math.ceil((cur_t + TAIL_H2[bid]) * FPS) / FPS
    total_frames = int(round(total_dur * FPS))
    n_samples = int(round(total_dur * SR))
    by_line = {p["line"]: p for p in processed}
    bed_st = np.zeros((n_samples, 2), dtype=np.float32)
    voices_st = np.zeros((n_samples, 2), dtype=np.float32)
    duck_env = np.ones(n_samples, dtype=np.float32)
    muffle_ranges = []

    def add_sfx(name: str, t: float, gain: float = 0.65, pan: float = 0.0):
        p = h1.find_sfx(name)
        if not p:
            return
        arr = h1.normalize_rms(h1.load_audio(p, channels=1, cache_name=f"_sfx_{p.stem}.wav"), target_rms=0.14, peak_cap=0.88)
        h1.add_at_stereo(bed_st, arr, t, gain=gain, pan=pan)

    if bid == "b5":
        t_race = by_line[84]["t0"] - 0.55
        t_kyle_sad = by_line[90]["t1"] + 0.05
        h1.add_music_segment(bed_st, "action.mp3", 0.0, t_race + 0.2, gain=0.26, fade_in=0.25, fade_out=0.45)
        h1.add_music_segment(bed_st, "p2_action_overclock.wav", t_race, t_kyle_sad, gain=0.36, fade_in=0.25, fade_out=0.35)
        h1.add_music_segment(bed_st, "p2_system_theme.wav", by_line[91]["t0"] - 0.25, total_dur, gain=0.26, fade_in=0.25, fade_out=0.35)
        add_sfx("whoosh_quick.wav", by_line[80]["t0"] - 0.05, 0.72)  # vault!
        add_sfx("gen_flipflop_smack.wav", by_line[81]["t0"] - 0.35, 0.80)  # Kyle face in spaghetti!
        add_sfx("whoosh_air.wav", by_line[86]["t1"] + 0.05, 0.92)  # Overclock blur launch!
        add_sfx("crowd_cheer.wav", by_line[89]["t0"] - 0.20, 0.72)
        add_sfx("bell_pop.wav", by_line[91]["t0"] - 0.15, 0.78)
        add_sfx("camera_shutter.wav", by_line[91]["t1"] + 0.15, 0.58)

    elif bid == "b6":
        t_mansion = by_line[100]["t0"] - 0.80
        t_cliff = by_line[111]["t0"] - 0.25
        h1.add_music_segment(bed_st, "piano.mp3", 0.0, t_mansion + 0.3, gain=0.24, fade_in=0.35, fade_out=0.70)
        h1.add_music_segment(bed_st, "p2_system_theme.wav", t_mansion, t_cliff, gain=0.20, fade_in=0.60, fade_out=0.30)
        add_sfx("pop_b.wav", by_line[93]["t0"] - 0.15, 0.62)  # 40k views
        add_sfx("riser_fear.wav", by_line[98]["t0"] - 0.20, 0.72)  # 31% progress
        add_sfx("transition.wav", t_mansion, 0.45)
        add_sfx("gen_shock_sting.wav", t_cliff, 0.95)
        h1.add_at_stereo(bed_st, h1.synth_sub_drop(1.4, amp=0.52), t_cliff + 0.05, 1.0)
        h1.add_at_stereo(bed_st, h1.synth_eerie_drone(total_dur - t_cliff, amp=0.085), t_cliff, 1.0)

    elif bid == "b7":
        t_blast = by_line[115]["t1"] - 0.15
        t_silence_end = by_line[117]["t0"] - 0.15
        h1.add_music_segment(bed_st, "suspense.mp3", 0.0, t_blast, gain=0.28, fade_in=0.35, fade_out=0.12)
        add_sfx("whoosh_air.wav", t_blast, 0.92)
        add_sfx("explosion.wav", t_blast + 0.25, 0.60)  # Josh slams mats
        add_sfx("glass_rattle.wav", t_blast + 0.55, 0.68)  # Humanity cracks to 0%
        # 4 FULL SECONDS OF CHILLING SILENCE between L116 and L117!
        h1.add_at_stereo(bed_st, h1.synth_eerie_drone(total_dur - t_silence_end, amp=0.065), t_silence_end, 1.0)
        add_sfx("bell_pop.wav", total_dur - 1.15, 0.45)  # golden BOND: JOSH (ONLINE) ping!
        add_sfx("click.wav", total_dur - 0.45, 0.65)  # Brian swipes it closed!

    elif bid == "b8":
        t_th0, t_th1 = by_line[123]["t0"], by_line[123]["t1"]
        t_accept = by_line[131]["t1"] + 0.10
        t_fire = by_line[144]["t1"] + 0.05
        t_boom = by_line[145]["t0"] - 0.35
        h1.add_music_segment(bed_st, "suspense.mp3", 0.0, t_accept, gain=0.26, fade_in=0.25, fade_out=0.30)
        # EPIC HOLLYWOOD ORCHESTRAL CHOIR EXPLODES ON KYLE'S "...Accept." -> CUTS TO 1s SILENCE BEFORE FINAL BOOM!
        h1.add_music_segment(bed_st, "p2_climax_divide_by_zero.wav", t_accept, t_fire, gain=0.40, fade_in=0.18, fade_out=0.12)
        add_sfx("clock_tick.wav", by_line[121]["t0"] - 0.10, 0.72)
        h1.add_at_stereo(bed_st, h1.synth_thought_whoosh(0.45, rising=True), t_th0 - 0.22, 1.0)
        h1.add_at_stereo(bed_st, h1.synth_thought_whoosh(0.40, rising=False), t_th1 + 0.02, 0.95)
        muffle_ranges.append((t_th0 - 0.10, t_th1 + 0.10))
        add_sfx("bell_pop.wav", by_line[127]["t0"] - 0.10, 0.80)  # Invite to Party!
        add_sfx("gen_shock_sting.wav", t_accept, 0.95)  # Golden Party Merge + Antivirus Spawn!
        add_sfx("rumble.wav", by_line[132]["t0"] + 0.40, 0.65)
        add_sfx("whoosh_air.wav", by_line[134]["t1"] - 0.15, 0.88)  # Level 38 throw!
        add_sfx("click.wav", by_line[135]["t0"] - 0.20, 0.75)  # 0 DMG finger catch!
        add_sfx("whoosh_quick.wav", by_line[137]["t1"] - 0.10, 0.82)  # Tuna Sandwich!
        add_sfx("gen_flipflop_smack.wav", by_line[138]["t0"] - 0.15, 0.85)  # CRIT HIT splat!
        add_sfx("meme_wow.wav", by_line[139]["t1"] - 0.10, 0.55)
        add_sfx("bell_pop.wav", by_line[141]["t0"] - 0.12, 0.92)  # BEST FRIENDS unlocked!
        add_sfx("riser_burst.wav", by_line[144]["t0"] - 0.20, 0.88)
        # 1 SECOND ABSOLUTE SILENCE -> MASSIVE TRIUMPHANT CONFETTI EXPLOSION!
        add_sfx("explosion.wav", t_boom, 0.88)
        h1.add_at_stereo(bed_st, h1.synth_sub_drop(1.5, amp=0.52), t_boom, 1.0)
        add_sfx("crowd_cheer.wav", t_boom + 0.35, 0.65)

    elif bid == "b9":
        t_porch = by_line[157]["t0"] - 0.75
        t_retro = by_line[161]["t0"] - 0.55
        h1.add_music_segment(bed_st, "happy.mp3", 0.0, t_porch + 0.25, gain=0.22, fade_in=0.45, fade_out=0.80)
        h1.add_music_segment(bed_st, "p2_retro_player0.wav", t_retro, total_dur, gain=0.34, fade_in=0.25, fade_out=0.60)
        add_sfx("bell_pop.wav", by_line[146]["t0"] - 0.10, 0.55)  # Humanity 1% rising
        add_sfx("transition.wav", by_line[153]["t0"] - 0.55, 0.45)
        add_sfx("pop_soft.wav", by_line[155]["t0"] - 0.10, 0.55)  # Brian drops spoon blushing!
        add_sfx("transition.wav", t_porch, 0.45)
        add_sfx("click.wav", t_retro - 0.20, 0.65)  # Nana double-taps 1985 trophy
        add_sfx("click.wav", t_retro - 0.02, 0.65)
        add_sfx("bell_pop.wav", by_line[161]["t0"] - 0.18, 0.82)

    lipsync = {spk: [0] * (total_frames + 3) for spk in sorted(ON_CAM_H2)}
    for p in processed:
        spk = p["speaker"]
        t0, dur_s = p["t0"], p["dur"]
        gain = 1.12 if spk == "thought" else (0.98 if spk in ("system", "system_8b") else 1.02)
        if spk == "crowd":
            # Layer crowd chant in wide stereo!
            h1.add_at_stereo(voices_st, p["clip"], t0, gain=0.95, pan=-0.35)
            h1.add_at_stereo(voices_st, p["clip"], t0 + 0.045, gain=0.82, pan=0.40)
        else:
            h1.add_at_stereo(voices_st, p["clip"], t0, gain=gain)

        i0 = max(0, int((t0 - 0.12) * SR))
        i1 = min(n_samples, int((t0 + dur_s + 0.16) * SR))
        target_duck = 0.14 if spk == "thought" else 0.42
        if i1 > i0:
            duck_env[i0:i1] = np.minimum(duck_env[i0:i1], target_duck)

        if spk in ON_CAM_H2:
            ref = p["mono_ref"]
            f_start = max(1, int(t0 * FPS))
            f_end = min(total_frames, int((t0 + dur_s) * FPS) + 1)
            raw_rms = []
            for fr in range(f_start, f_end + 1):
                s0 = max(0, int((fr / FPS - t0) * SR))
                s1 = min(len(ref), s0 + int(SR / FPS))
                val = float(np.sqrt(np.mean(ref[s0:s1] ** 2))) if s1 > s0 else 0.0
                raw_rms.append((fr, val))
            vals = [v for _, v in raw_rms]
            for idx, (fr, _) in enumerate(raw_rms):
                lo, hi = max(0, idx - 1), min(len(vals), idx + 2)
                sm = sum(vals[lo:hi]) / (hi - lo)
                lipsync[spk][fr] = 2 if sm > 0.105 else (1 if sm > 0.032 else 0)

    for mt0, mt1 in muffle_ranges:
        ti0, ti1 = max(0, int(mt0 * SR)), min(n_samples, int(mt1 * SR))
        if ti1 - ti0 > int(0.5 * SR):
            seg_m = bed_st[ti0:ti1].copy()
            km = 38
            for ch in (0, 1):
                cs = np.cumsum(np.pad(seg_m[:, ch], (km, 0), mode="edge"))
                seg_m[:, ch] = (cs[km:] - cs[:-km]) / km
            xf = min(int(0.20 * SR), (ti1 - ti0) // 3)
            w_in = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
            bed_st[ti0:ti0 + xf] = bed_st[ti0:ti0 + xf] * (1.0 - w_in) + seg_m[:xf] * w_in
            bed_st[ti0 + xf:ti1 - xf] = seg_m[xf:-xf]
            bed_st[ti1 - xf:ti1] = seg_m[-xf:] * (1.0 - w_in) + bed_st[ti1 - xf:ti1] * w_in

    win = int(0.16 * SR)
    cs = np.cumsum(np.pad(duck_env, (win, 0), mode="edge"))
    smooth_duck = ((cs[win:] - cs[:-win]) / win)[:, None]
    mix_st = bed_st * smooth_duck + voices_st
    peak = float(np.max(np.abs(mix_st))) + 1e-6
    if peak > 0.90:
        mix_st = mix_st * (0.90 / peak)

    out_wav = AUDIO_DIR / f"{bid}_mix.wav"
    pcm = np.clip(mix_st * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())

    ls_path = AUDIO_DIR / f"lipsync_{bid}.json"
    ls_path.write_text(json.dumps(lipsync), encoding="utf8")
    lines_meta = [{k: v for k, v in p.items() if k not in ("clip", "mono_ref")} for p in processed]
    print(f"[{bid}] saved STEREO {out_wav.name} | dur={total_dur:.2f}s ({total_frames} frames) | lines={len(lines_meta)} | peak={float(np.max(np.abs(mix_st))):.3f}")
    return {"block": bid, "dur_s": round(total_dur, 3), "total_frames": total_frames, "audio_wav": str(out_wav), "lipsync_json": str(ls_path), "lines": lines_meta}


def main():
    manifest = download_all()
    by_block = {"b5": [], "b6": [], "b7": [], "b8": [], "b9": []}
    for e in manifest:
        by_block[e["block"]].append(e)
    tl2 = {}
    h2_frames = 0
    for bid in ("b5", "b6", "b7", "b8", "b9"):
        info = mix_block_h2(bid, by_block[bid])
        tl2[bid] = info
        h2_frames += info["total_frames"]
    (AUDIO_DIR / "half2_timeline.json").write_text(json.dumps(tl2, indent=2), encoding="utf8")
    # Merge into full Episode 1 master timeline!
    tl1 = json.loads((AUDIO_DIR / "half1_timeline.json").read_text(encoding="utf8"))
    full = {**tl1, **tl2}
    (AUDIO_DIR / "full_ep1_timeline.json").write_text(json.dumps(full, indent=2), encoding="utf8")
    tot = 1200 + sum(v["total_frames"] for v in full.values())
    print(f"\n[FULL EPISODE 1 AUDIO COMPLETE!] Half 2={h2_frames} frames ({h2_frames/FPS:.1f}s) | GRAND TOTAL EP1 = {tot} frames ({tot/FPS:.1f}s = {tot/FPS/60:.2f} min!)")


if __name__ == "__main__":
    main()
