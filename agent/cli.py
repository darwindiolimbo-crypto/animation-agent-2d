"""Command line entry point for Animation Agent 2D."""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path


def doctor():
    checks = {
        "python": sys.version.split()[0],
        "pillow": bool(importlib.util.find_spec("PIL")),
        "numpy": bool(importlib.util.find_spec("numpy")),
        "ffmpeg": shutil.which("ffmpeg"),
        "ffprobe": shutil.which("ffprobe"),
    }
    checks["preview_ready"] = bool(checks["pillow"] and checks["ffmpeg"])
    checks["full_audio_pipeline_ready"] = bool(checks["numpy"] and checks["ffmpeg"] and checks["ffprobe"])
    print(json.dumps(checks, indent=2))
    return 0 if checks["preview_ready"] else 2


def new_project(slug):
    if not slug or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_" for c in slug):
        print("Invalid project slug", file=sys.stderr)
        return 2
    dest = Path.home() / "animation-projects" / slug
    for name in ("work", "assets", "frames", "audio", "out", "evidence"):
        (dest / name).mkdir(parents=True, exist_ok=True)
    manifest = {"slug": slug, "status": "PLANNED", "rendered": False, "published": False}
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Project initialized: {dest}")
    return 0


def show_prompts(args):
    from .prompts import get_department_prompt, load_prompt_system

    data = load_prompt_system()
    if args.action == "list":
        for department in data["departments"]:
            print(f"{department['order']:02d}. {department['id']} — {department['name']}")
        print("\nShared studio systems:")
        for key in data["shared_studio_systems"]:
            print(f"- {key}")
        print("\nPublishing enabled: false")
        return 0
    try:
        department = get_department_prompt(args.department_id)
    except KeyError:
        print(f"Unknown department ID: {args.department_id}", file=sys.stderr)
        return 2
    print(json.dumps(department, indent=2, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser(prog="animation-agent")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor", help="Check preview and audio dependencies")
    n = sub.add_parser("new", help="Create an episode workspace")
    n.add_argument("slug")
    r = sub.add_parser("render-preview", help="Render an original silent MP4 preview")
    r.add_argument("--output", default="out/preview.mp4")
    r.add_argument("--seconds", type=float, default=28)
    r.add_argument("--width", type=int, default=480)
    r.add_argument("--height", type=int, default=854)
    r.add_argument("--fps", type=int, default=12)
    p = sub.add_parser("prompts", help="List or inspect the professional V2 production prompts")
    p.add_argument("action", choices=("list", "show"))
    p.add_argument("department_id", nargs="?")
    args = parser.parse_args()
    if args.command == "doctor":
        return doctor()
    if args.command == "new":
        return new_project(args.slug)
    if args.command == "render-preview":
        from .renderer import render_preview
        path = render_preview(args.output, args.seconds, args.width, args.height, args.fps)
        print(f"PREVIEW_RENDERED: {path}")
        print("This is a silent technical preview, not a completed episode or a published video.")
        return 0
    if args.command == "prompts":
        if args.action == "show" and not args.department_id:
            parser.error("prompts show requires a department_id")
        if args.action == "list" and args.department_id:
            parser.error("prompts list does not accept a department_id")
        return show_prompts(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
