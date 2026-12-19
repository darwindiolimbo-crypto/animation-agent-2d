#!/usr/bin/env python3
"""timing.py voice.mp3 script.txt [--out work] [--fps 30]
Splits the script into phrases, finds speech/silence in the voiceover, and writes work/phrases.json:
{N, duration, phrases:[{text, start, end, f0, f1}]}. Phrase boundaries snap to real pauses.
Claude cannot hear audio, so the script text is required."""
import argparse, json, os, re, subprocess

def sh(*a): return subprocess.run(a, capture_output=True, text=True)
def duration(path): return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path).stdout.strip())

def speech_segments(path, total, noise="-35dB", d=0.2):
    err = sh("ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-").stderr
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", err)]
    sil = []
    for i, s in enumerate(starts): sil.append((max(0, s), ends[i] if i < len(ends) else total))
    seg, cur = [], 0.0
    for s, e in sil:
        if s - cur > 0.08: seg.append((cur, s))
        cur = e
    if total - cur > 0.08: seg.append((cur, total))
    return seg or [(0, total)], sil

def phrases_of(text):
    parts = [p.strip() for p in re.split(r"(?<=[.!?;:,—…])\s+", re.sub(r"\s+", " ", text).strip()) if p.strip()]
    out = []
    for p in parts:                                     # merge very short phrases into the next one
        if out and len(out[-1].split()) < 3: out[-1] += " " + p
        else: out.append(p)
    if len(out) > 1 and len(out[-1].split()) < 3: out[-2] += " " + out.pop()
    return out

def syl(t): return sum(max(1, len(re.findall(r"[aeiouyAEIOUY]+", w))) for w in t.split())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("voice"); ap.add_argument("script")
    ap.add_argument("--out", default="work"); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args()
    total = duration(a.voice); seg, sil = speech_segments(a.voice, total)
    ph = phrases_of(open(a.script, encoding="utf-8").read()); sy = [syl(p) for p in ph]; tot = sum(sy)
    speech = sum(e - s for s, e in seg)
    def to_real(t):                                     # speech-time -> real time
        for s, e in seg:
            if t <= e - s: return s + t
            t -= e - s
        return seg[-1][1]
    cum, bounds = 0, [0.0]
    for x in sy: cum += x; bounds.append(to_real(speech * cum / tot))
    # Anchor sentence ends to the longest real pauses (speakers pause longest between sentences);
    # comma boundaries are interpolated between anchors and snapped to a nearby pause.
    K = len(ph); sent = [i for i in range(1, K) if re.search(r"[.!?…]$", ph[i - 1])]
    pauses = sorted((e - s) * 0 + (s + e) / 2 for s, e in sil if e - s >= .25 and s > .05 and e < total - .05)
    longest = sorted(((e - s, (s + e) / 2) for s, e in sil if e - s >= .25 and s > .05 and e < total - .05), reverse=True)
    if sent and len(longest) >= len(sent):
        anchors = sorted(m for _, m in longest[:len(sent)])
        for i, m in zip(sent, anchors): bounds[i] = m
        marks = [0] + sent + [K]; times = [0.0] + anchors + [total]
        for lo, hi, ta, tb in zip(marks, marks[1:], times, times[1:]):
            for i in range(lo + 1, hi):
                w = sum(sy[lo:i]) / max(1, sum(sy[lo:hi])); bounds[i] = ta + (tb - ta) * w
    gaps = [(s + e) / 2 for s, e in sil if e - s >= 0.2]
    for i in range(1, K):                               # snap the rest to the nearest pause
        if i in sent and len(longest) >= len(sent): continue
        near = min(gaps, key=lambda g: abs(g - bounds[i]), default=None)
        if near is not None and abs(near - bounds[i]) < 0.45 and bounds[i - 1] < near: bounds[i] = near
    bounds[-1] = total
    N = round(total * a.fps); out = []
    for i, t in enumerate(ph):
        f0 = 0 if i == 0 else round(bounds[i] * a.fps)
        f1 = N if i == len(ph) - 1 else round(bounds[i + 1] * a.fps)
        out.append(dict(text=t, start=round(bounds[i], 3), end=round(bounds[i + 1], 3), f0=f0, f1=f1))
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(N=N, duration=total, fps=a.fps, phrases=out), open(f"{a.out}/phrases.json", "w"), indent=1, ensure_ascii=False)
    print(f"{total:.2f}s -> {N} frames, {len(out)} phrases (check pauses fall at sentence ends)")
    for i, p in enumerate(out): print(f" {i}: f{p['f0']:>4}-{p['f1']:<4} {p['text'][:70]}")

if __name__ == "__main__": main()
