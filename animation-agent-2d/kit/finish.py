#!/usr/bin/env python3
"""finish.py "Title" [--frames frames] [--audio work/mix.wav] [--out out/short.mp4]
One LINEAR gain to about -14 LUFS (keeps the voice:music ratio), -1 dBFS peak limiter, H.264 CRF 17 + AAC,
then freeze/black QA and a QA contact sheet."""
import argparse, json, os, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("title", nargs="?", default="short"); ap.add_argument("--frames", default="frames")
ap.add_argument("--audio", default="work/mix.wav"); ap.add_argument("--out", default="out/short.mp4"); a = ap.parse_args()
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
ln = "loudnorm=I=-14:TP=-1:LRA=11"
p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.audio, "-af", ln + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1, re.S).group(0))
af = (f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
      f":offset={m['target_offset']}:linear=true,alimiter=limit=0.89")
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "30", "-i", f"{a.frames}/f%04d.jpg", "-i", a.audio, "-af", af, "-c:v", "libx264",
                    "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    "-metadata", f"title={a.title}", a.out], capture_output=True, text=True)
if r.returncode: sys.exit(r.stderr)
qa = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.out, "-vf", "freezedetect=n=-60dB:d=0.4,blackdetect=d=0.1:pix_th=0.05", "-an", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
fz, bk = re.findall(r"freeze_start: ([\d.]+)", qa), re.findall(r"black_start:([\d.]+)", qa)
print(f"wrote {a.out}\nQA: frozen spans >=0.4s: {fz or 'none'} | black frames: {bk or 'none'}")
os.makedirs("out/qa", exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.out, "-vf", "fps=1/2,scale=270:-1", "out/qa/q%03d.jpg"])
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sheet.py"), "out/qa", "out/qa_sheet.jpg", "6"])
