#!/usr/bin/env python3
"""Build Lappu Episode 5 from 5 Flow clips in clips/<name>.mp4 (adapted from lappu_ep4_build.py; per-segment crop)."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent
W = ROOT / "work"
C = lambda i: ROOT / "clips" / f"{i}.mp4"
EP, NEXT = 5, "Part 6\nFriday 7 baje"
QTEXT = "Kya Charger ne hi VIRUS diya?"
# (clip, video_start, video_end, audio pieces [(clip, a_start, a_end)] or None = same as video, caption)
SEGS = [
    ("lappu", 0.32, 2.4, [("lappu", 0.0, 2.08)], "Ab main LAPPU nahi..."),
    ("lappu", 2.8, 4.0, None, "VIRUS hoon!"),
    ("charger", 0.0, 0.95, None, "Lappu!"),
    ("charger", 2.4, 3.55, None, "Mujhe pehchano..."),
    ("charger", 4.35, 6.15, None, "Main tumhari\nCHARGER hoon!"),
    ("dada", 0.0, 1.8, None, "Isse abhi\nUNPLUG karo!"),
    ("dada", 2.05, 4.0, None, "Warna poori\ndukaan GAYI!"),
    ("mouse", 2.0, 3.5, None, "RUKO!", "crop=400:711:160:540"),
    ("mouse", 4.1, 7.05, None, "Main hoon...\nANTIVIRUS MOUSE!", "crop=486:864:117:416"),
    ("gamer", 0.0, 0.85, None, "Mouse?"),
    ("gamer", 1.15, 2.5, None, "Hahaha..."),
    ("gamer", 4.4, 7.45, None, "Asli VIRUS toh\nCHARGER mein hai!"),
    ("charger", 7.0, 7.9, [], ""),
]
FREEZE, END_DUR = 4.3, 1.0
CROP = "crop=616:1095:52:185"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit(1)
    return r


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout)


VFT = ("scale=720:1280,delogo=x=588:y=1150:w=70:h=78,delogo=x=640:y=1222:w=76:h=54,{crop},"
      "scale=1080:1920,fps=30,zoompan=z='min(1+0.003*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p")


def main():
    parts = []
    for k, seg in enumerate(SEGS):
        ci, s, e, aud = seg[:4]
        VF = VFT.format(crop=seg[5] if len(seg) > 5 else CROP)
        out = W / f"p{k}.mp4"
        d = e - s
        if aud is None:
            run(["ffmpeg", "-y", "-ss", f"{s}", "-t", f"{d}", "-i", str(C(ci)), "-vf", VF,
                 "-af", "aresample=48000,aformat=channel_layouts=stereo", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(out)])
        else:
            # custom audio: concat pieces of the same clip's audio (or silence), padded/trimmed to d
            ins, fl = ["-ss", f"{s}", "-t", f"{d}", "-i", str(C(ci))], []
            for j, (ac, a, b) in enumerate(aud):
                ins += ["-ss", f"{a}", "-t", f"{b-a}", "-i", str(C(ac))]
                fl.append(f"[{j+1}:a]aresample=48000,aformat=channel_layouts=stereo[a{j}]")
            if aud:
                fl.append("".join(f"[a{j}]" for j in range(len(aud))) + f"concat=n={len(aud)}:v=0:a=1,apad,atrim=0:{d}[a]")
            else:
                ins += ["-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={d}"]
                fl.append("[1:a]anull[a]")
            fl.append(f"[0:v]{VF}[v]")
            run(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fl), "-map", "[v]", "-map", "[a]", "-t", f"{d}",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(out)])
        parts.append((out, dur(out)))

    # cliffhanger freeze: last frame of the final segment, glitch-tinted
    last = parts[-1][0]
    run(["ffmpeg", "-y", "-sseof", "-0.4", "-i", str(last), "-update", "1", str(W / "last.png")])
    fz = W / "freeze.mp4"
    run(["ffmpeg", "-y", "-loop", "1", "-i", str(W / "last.png"), "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={FREEZE}",
         "-vf", f"eq=saturation=0.6:brightness=-0.1,rgbashift=rh=-8:bh=8,fps=30,format=yuv420p", "-t", f"{FREEZE}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-shortest", str(fz)])
    parts.append((fz, FREEZE))

    end = W / "end.mp4"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=0x0b0b12:s=1080x1920:d={END_DUR}:r=30",
         "-i", str(W / "logo.png"), "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={END_DUR}",
         "-filter_complex", "[1:v]scale=980:-1[l];[0:v][l]overlay=(W-w)/2:(H-h)/2-80,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-t", f"{END_DUR}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
         "-c:a", "aac", str(end)])
    parts.append((end, END_DUR))

    lst = W / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p, _ in parts))
    cat = W / "cat.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "18", "-c:a", "aac", "-ar", "48000", str(cat)])

    starts, t = [], 0.0
    for _, d in parts:
        starts.append(t); t += d
    total = t
    n = len(SEGS)
    fz0, e0 = starts[n], starts[n + 1]

    def ts(x):
        return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

    ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
           "Style: Cap,Poppins,108,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,50,50,520,1",
           "Style: Hook,Poppins,150,&H0000E5FF,&H0000E5FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,9,4,5,40,40,0,1",
           "Style: Tag,Poppins,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H960000C8,1,0,0,0,100,100,2,0,3,10,0,8,60,60,90,1",
           "Style: Cliff,Poppins,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,9,4,5,50,50,0,1",
           "Style: Q,Poppins,64,&H0000E5FF,&H0000E5FF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,6,2,2,50,50,420,1",
           "Style: Addr,Poppins,46,&H00DDDDDD,&H00DDDDDD,&H00000000,&H00000000,1,0,0,0,100,100,1,0,1,0,0,2,60,60,560,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    pop = r"{\fscx70\fscy70\t(0,120,\fscx108\fscy108)\t(120,220,\fscx100\fscy100)}"
    for i, seg in enumerate(SEGS):
        if not seg[4]:
            continue
        text = seg[4].replace("\n", r"\N")
        style = "Hook" if i == 0 else "Cap"
        ass.append(f"Dialogue: 2,{ts(starts[i])},{ts(starts[i+1])},{style},,0,0,0,,{'' if i == 0 else pop}{text}")
    ass.append(f"Dialogue: 0,{ts(0)},{ts(fz0)},Tag,,0,0,0,,LAPPU  ·  EPISODE {EP}")
    ass.append(f"Dialogue: 3,{ts(fz0)},{ts(e0)},Cliff,,0,0,0,,{pop}{NEXT.replace(chr(10), r'\N')}")
    ass.append(f"Dialogue: 3,{ts(fz0)},{ts(e0)},Q,,0,0,0,,{QTEXT}")
    ass.append(f"Dialogue: 3,{ts(e0)},{ts(total)},Addr,,0,0,0,,Karan Solutions · Tilak Road, Pune")
    (W / "caps.ass").write_text("\n".join(ass), encoding="utf-8")

    sfx = [("boom.mp3", 0.0, 0.9), ("glitch.mp3", starts[1], 0.6), ("whoosh.mp3", starts[2] - 0.12, 0.5),
           ("heart.mp3", starts[4], 0.6), ("subhit.mp3", starts[5], 0.7), ("pop.mp3", starts[7], 0.6),
           ("whoosh.mp3", starts[8] - 0.12, 0.5), ("boom.mp3", starts[9], 0.6), ("riser.mp3", starts[11], 0.45),
           ("boom.mp3", starts[12], 0.9), ("glitch.mp3", fz0, 1.0), ("kspl_sting.m4a", fz0, 1.0)]
    inputs = ["-i", str(cat)]
    flt = ["[0:a]volume=1.0[a0]"]
    labels = ["[a0]"]
    for k, (f, at, vol) in enumerate(sfx, start=1):
        inputs += ["-i", str(W / f)]
        ms = int(max(at, 0) * 1000)
        flt.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{k}]")
        labels.append(f"[s{k}]")
    total_audio = max(total, fz0 + 4.6)
    flt.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5,aresample=48000[a]")
    flt.append(f"[0:v]ass={W/'caps.ass'}:fontsdir={W},tpad=stop_mode=clone:stop_duration={total_audio-total:.2f}[v]")
    out = ROOT / f"Lappu_Ep{EP}.mp4"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(flt), "-map", "[v]", "-map", "[a]",
         "-t", f"{total_audio:.2f}", "-c:v", "libx264", "-preset", "medium", "-b:v", "3500k", "-maxrate", "4000k",
         "-bufsize", "8000k", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", str(out)])
    print("done", out, round(total_audio, 2), "s", out.stat().st_size // 1024, "KB")
    json.dump({"starts": starts, "total": total_audio}, open(W / "timing.json", "w"))


if __name__ == "__main__":
    main()
