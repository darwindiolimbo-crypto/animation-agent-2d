# Animation Agent 2D

A Python starter for original, funny, character-led 2D cartoon shorts. The repository includes a deterministic Pillow-based preview renderer that produces a real silent MP4. This is a technical preview, not a finished AI-produced episode.

## Quick start

Requirements: Python 3.10+, Pillow, FFmpeg (and FFprobe for media inspection).

```bash
python -m pip install -e .
animation-agent doctor
animation-agent new episode-001
animation-agent render-preview --output out/preview.mp4
```

The preview defaults to four 7-second story beats (28 seconds), 480×854 at 12fps. For the intended delivery specification, the production target remains 1080×1920 at 30fps; that full-resolution final pipeline is not implemented yet.


## Optional DebGPT terminal setup

To install DebGPT as an optional developer-side LLM terminal client in a project-local virtual environment, see [docs/DEBGPT_SETUP.md](docs/DEBGPT_SETUP.md). This does not yet connect DebGPT to the animation production pipeline or enable model calls.

## What works now

- Environment preflight for Python, Pillow, NumPy, FFmpeg and FFprobe.
- Episode workspace creation with a truthful manifest.
- Deterministic four-beat 2D preview rendered to H.264 MP4.
- CI tests for the project contract and MP4 smoke render.

## Not implemented yet

- Gemini story-generation/API adapter and orchestration.
- Voiceover recording/upload, phrase alignment and final audio mix.
- Production-quality character reference/asset generation and editable scene authoring.
- Full 1080×1920, 30fps, 28-second final episode production pipeline.
- Child-safety review workflow, YouTube upload, receipts and visibility read-back.

Gemini is the intended reasoning provider, but its API adapter is **not implemented or connected** in this version. No provider fallback or paid billing is enabled. Never label a preview as a completed episode, or claim publishing without platform evidence. See [AGENT.md](AGENT.md).
