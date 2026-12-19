# Animation Agent 2D

A Python starter for original, funny, character-led 2D cartoon shorts. The repository now includes a deterministic Pillow-based animation preview renderer that produces a real silent MP4; it is a technical preview, not a finished AI-produced episode.

## Quick start

Requirements: Python 3.10+, Pillow, FFmpeg (and FFprobe for media inspection).

```bash
python -m pip install -e .
python -m animation_agent doctor
python -m animation_agent new episode-001
python -m animation_agent render-preview --output out/preview.mp4 --seconds 8
```

## What works now

- Environment preflight for Python, Pillow, NumPy, FFmpeg and FFprobe.
- Episode workspace creation with a truthful manifest.
- Deterministic 2D scene preview rendered to H.264 MP4.
- CI tests for the project contract and MP4 smoke render.

## Not implemented yet

- Gemini story-generation/API adapter and orchestration.
- Voiceover recording/upload, phrase alignment and final audio mix.
- Full 1080×1920, 30fps, 28-second episode production pipeline.
- Character reference/asset generation and production-grade scene authoring.
- Child-safety review workflow, YouTube upload, receipts and visibility read-back.

No provider fallback or paid billing is enabled. The agent must never label a preview as a completed episode, or claim publishing without platform evidence. See [AGENT.md](AGENT.md).
