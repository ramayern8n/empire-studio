"""Montagem de ESTUDO do Ep.1 inteiro: pranchas de cada bloco no tempo real do mix + áudio. Só para avaliar ritmo/cenas (não é render final)."""
import json, re, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]            # projects/player2_ep1
OUT = Path(__file__).resolve().parent
ASTRA = Path(r"C:/Users/Administrador/Documents/Empire Studio Astra/out/astra/player2-open/Player-2-40s-abertura.mp4")
TL = json.load(open(P/'audio'/'full_ep1_timeline.json'))
NAMES = {'b1':'B1 Rope Boy','b2':'B2 Player One','b3':'B3 33 Levels Behind','b4':'B4 Byte','b5':'B5 Payback',
         'b6':'B6 Nineteen Empty Chairs','b7':'B7 Zero Percent','b8':'B8 Divide by Zero','b9':'B9 Player Zero'}
FONT = "C\\:/Windows/Fonts/arialbd.ttf"
parts = []
if ASTRA.exists():
    parts.append(ASTRA)
for b, info in TL.items():
    dur = info['dur_s']; fps = 30
    shots = sorted((int(re.search(r'_f(\d+)', p.stem).group(1)), p) for p in (P/f'{b}_board').glob('*.png'))
    lines = []
    for i, (f, p) in enumerate(shots):
        start = 0 if i == 0 else f/fps
        end = dur if i == len(shots)-1 else shots[i+1][0]/fps
        lines += [f"file '{p.as_posix()}'", f"duration {end-start:.3f}"]
    lines.append(f"file '{shots[-1][1].as_posix()}'")
    lst = OUT/f'{b}.txt'; lst.write_text('\n'.join(lines), encoding='utf-8')
    vf = (f"scale=1280:720:flags=lanczos,fps=30,"
          f"drawtext=fontfile='{FONT}':text='{NAMES[b]}  %{{pts\\:hms}}':x=24:y=h-52:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=8,"
          f"drawtext=fontfile='{FONT}':text='STUDY CUT - stills only':x=w-tw-24:y=24:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.55:boxborderw=6")
    out = OUT/f'{b}_estudo.mp4'
    if out.exists() and out.stat().st_size>100000:
        parts.append(out); print('skip',out.name); continue
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','1','-f','concat','-safe','0','-i',str(lst),
        '-i',info['audio_wav'],'-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t',f'{dur:.3f}','-shortest',str(out)],check=True)
    parts.append(out); print('ok',out.name)
cl = OUT/'all.txt'; cl.write_text('\n'.join(f"file '{p.as_posix()}'" for p in parts), encoding='utf-8')
final = OUT/'Player2-Ep1-estudo-completo.mp4'
subprocess.run(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(cl),
    '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',str(final)],check=True)
print(final)
