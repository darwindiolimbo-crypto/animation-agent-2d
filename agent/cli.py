"""Starter CLI. It never reports a render as complete without artifacts."""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def doctor():
    checks = {"python": sys.version.split()[0], "pillow": bool(importlib.util.find_spec("PIL")), "numpy": bool(importlib.util.find_spec("numpy")), "ffmpeg": shutil.which("ffmpeg"), "ffprobe": shutil.which("ffprobe")}
    checks["ready_for_render"] = all([checks["pillow"], checks["numpy"], checks["ffmpeg"], checks["ffprobe"]])
    print(json.dumps(checks, indent=2))
    return 0 if checks["ready_for_render"] else 2

def new_project(slug):
    if not slug or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in slug):
        print("Invalid project slug", file=sys.stderr); return 2
    dest = Path.home() / "animation-projects" / slug
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("work", "frames", "stills", "out"): (dest / name).mkdir(exist_ok=True)
    print(f"Project folders initialized: {dest}")
    print("No episode has been rendered; add a script, assets, and verified audio before rendering.")
    return 0

def main():
    p = argparse.ArgumentParser(prog="animation-agent"); s = p.add_subparsers(dest="command", required=True)
    s.add_parser("doctor", help="Check render dependencies")
    n = s.add_parser("new", help="Create an episode project folder"); n.add_argument("slug")
    a = p.parse_args(); return doctor() if a.command == "doctor" else new_project(a.slug)

if __name__ == "__main__": raise SystemExit(main())
