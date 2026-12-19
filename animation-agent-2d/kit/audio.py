#!/usr/bin/env python3
"""audio.py [story.py]  ->  work/music.wav + work/sfx.wav (stems only; mix.py sets the levels).
Reads story.N, story.CUES = dict(music_off_s=<seconds or None>, sfx=[(frame, 'name'), ...]).
SFX names: whoosh thunk ting sting pop crash splash boing creak"""
import importlib.util, os, sys, wave
import numpy as np
SR = 44100; rng = np.random.default_rng(7)

def t(d): return np.arange(int(SR * d)) / SR
def dec(d, k=6): return np.exp(-k * t(d) / d)
def lp(x, n): return np.convolve(x, np.ones(n) / n, mode="same")

def whoosh(d=.55): x = lp(rng.standard_normal(int(SR * d)), 24) * np.sin(np.pi * t(d) / d) ** 1.5; return x * 2.2
def thunk(d=.3): f = 130 * np.exp(-6 * t(d)) + 45; return np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(d, 7)
def ting(d=.8): x = t(d); return (np.sin(2 * np.pi * 1318 * x) + .5 * np.sin(2 * np.pi * 1975 * x)) * dec(d, 6) * .6
def sting(d=1.1): x = t(d); w = sum(np.sign(np.sin(2 * np.pi * f * x)) for f in (110, 110.7, 164.8)) * .25; return (w + lp(rng.standard_normal(len(x)), 6) * .6) * dec(d, 4)
def pop(d=.14): f = 650 * np.exp(-18 * t(d)) + 180; return np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(d, 8)
def crash(d=1.4): return lp(rng.standard_normal(int(SR * d)), 60) * dec(d, 3.5) * 3
def splash(d=.7): n = rng.standard_normal(int(SR * d)); return (n - lp(n, 12)) * dec(d, 5) * .8
def boing(d=.5): f = 260 + 120 * np.sin(2 * np.pi * 9 * t(d)) * dec(d, 3); return np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(d, 5)
def creak(d=.7): f = 90 + 60 * np.sin(2 * np.pi * 2.3 * t(d)); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 8) * np.sin(np.pi * t(d) / d) * .5
SFX = dict(whoosh=whoosh, thunk=thunk, ting=ting, sting=sting, pop=pop, crash=crash, splash=splash, boing=boing, creak=creak)

def music(total, off=None, bpm=104):
    beat = 60 / bpm; out = np.zeros(int(SR * total) + SR)
    def put(x, at):
        i = int(at * SR); out[i:i + len(x)] += x[:len(out) - i]
    stop = off if off is not None else total
    for b in range(int(stop / beat) + 1):
        at = b * beat
        if at >= stop: break
        if b % 2 == 0: put(thunk(.22) * 1.2, at)                                            # kick
        else: put(lp(rng.standard_normal(int(SR * .12)), 3) * dec(.12, 9) * 1.4, at)       # snare
        f = (110, 82.4, 110, 98)[b % 4]; x = t(beat * .9)
        put((np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x)) * dec(beat * .9, 5) * .8, at)   # plucked bass
        if b % 4 == 0:                                                                       # brass-ish pad
            x = t(beat * 4); put(sum(np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x) for f in (220, 277.2, 329.6)) * .12 * np.sin(np.pi * x / (beat * 4)) ** .5, at)
    n = int(stop * SR); out[max(0, n - int(.15 * SR)):n] *= np.linspace(1, 0, min(int(.15 * SR), n))[:len(out[max(0, n - int(.15 * SR)):n])]
    out[n:] = 0
    if off is not None:                                                                       # low drone after the twist
        x = t(total - off + .5); out[n:n + len(x)] += np.sin(2 * np.pi * 55 * x) * .35 * np.minimum(1, x * 2)
    return out[:int(SR * total)]

def write(path, x):
    x = np.clip(x / max(1e-9, np.abs(x).max()) * .9, -1, 1)
    with wave.open(path, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    sys.path.insert(0, os.getcwd()); path = sys.argv[1] if len(sys.argv) > 1 else "story.py"
    spec = importlib.util.spec_from_file_location("story", path); st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
    total = st.N / 30; cues = st.CUES; sfx = np.zeros(int(SR * total) + 2 * SR)
    for f, name in cues["sfx"]:
        x = SFX[name](); i = int(f / 30 * SR); sfx[i:i + len(x)] += x[:len(sfx) - i]
    os.makedirs("work", exist_ok=True)
    write("work/music.wav", music(total, cues.get("music_off_s"))); write("work/sfx.wav", sfx[:int(SR * total)])
    print(f"wrote work/music.wav work/sfx.wav ({total:.1f}s, {len(cues['sfx'])} sfx)")
