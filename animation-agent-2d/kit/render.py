#!/usr/bin/env python3
"""render.py <out_dir> "<frames>" [--story story.py] [--jobs N] [--ss 2]
frames: "0-599" or "5,40,90". Skips frames that exist when RESUME=1. Use --ss 1 for fast previews."""
import argparse, importlib.util, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.getcwd())

def parse(s):
    out = []
    for part in s.split(","):
        if "-" in part: a, b = part.split("-"); out += range(int(a), int(b) + 1)
        elif part.strip(): out.append(int(part))
    return out

def work(args):
    f, d, path, ss = args
    import engine2d
    if not hasattr(work, "st"):
        spec = importlib.util.spec_from_file_location("story", path); work.st = importlib.util.module_from_spec(spec); spec.loader.exec_module(work.st)
    fp = f"{d}/f{f:04d}.jpg"
    if os.environ.get("RESUME") == "1" and os.path.exists(fp): return f
    engine2d.render_frame(work.st, f, ss).save(fp, quality=95); return f

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("frames"); ap.add_argument("--story", default="story.py")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1)); ap.add_argument("--ss", type=int, default=2); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True); fr = parse(a.frames); done = 0
    with Pool(a.jobs) as pool:
        for _ in pool.imap_unordered(work, [(f, a.out, a.story, a.ss) for f in fr], chunksize=4):
            done += 1
            if done % 25 == 0 or done == len(fr): print(f"rendered {done}/{len(fr)}", flush=True)
