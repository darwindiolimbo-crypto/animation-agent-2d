#!/usr/bin/env python3
"""mix.py voice.mp3 music.wav sfx.wav [out.wav]
Voice is untouched. Music is set to exactly 50% of the voice's gated RMS (-6.0 dB). SFX are also 50% of the
voice RMS with peaks capped at 0.7x the voice peak. One peak limiter on the whole mix, no ducking/compression."""
import subprocess, sys
import numpy as np
SR = 44100

def load(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).copy()
def gated_rms(x, blk=int(.4 * SR)):
    n = len(x) // blk
    if n == 0: return float(np.sqrt(np.mean(x ** 2)) + 1e-12)
    r = np.sqrt(np.mean(x[:n * blk].reshape(n, blk) ** 2, axis=1)); keep = r > .1 * r.max()
    return float(np.sqrt(np.mean(r[keep] ** 2)) + 1e-12)
def db(v): return 20 * np.log10(max(v, 1e-12))

voice, music, sfx = load(sys.argv[1]), load(sys.argv[2]), load(sys.argv[3]); out = sys.argv[4] if len(sys.argv) > 4 else "work/mix.wav"
n = len(voice); pad = lambda x: np.pad(x, (0, max(0, n - len(x))))[:n]; music, sfx = pad(music), pad(sfx)
vr, vp = gated_rms(voice), float(np.abs(voice).max())
music *= (.5 * vr) / gated_rms(music)
if np.abs(sfx).max() > 1e-6:
    sfx *= (.5 * vr) / gated_rms(sfx)
    if np.abs(sfx).max() > .7 * vp: sfx *= (.7 * vp) / np.abs(sfx).max()
mix = voice + music + sfx; pk = float(np.abs(mix).max())
if pk > .95: mix *= .95 / pk          # one linear gain keeps the voice:music ratio intact
import wave
with wave.open(out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
g = .95 / pk if pk > .95 else 1.0
print(f"voice {db(vr*g):.1f} dBFS | music {db(gated_rms(music)*g):.1f} ({db(gated_rms(music))-db(vr):+.1f} dB vs voice) | "
      f"sfx rms {db(gated_rms(sfx)*g):.1f} ({db(gated_rms(sfx))-db(vr):+.1f} dB) | sfx peak {np.abs(sfx).max()/vp:.2f}x voice peak -> {out}")
