# Animation Agent 2D

A Python starter for original, funny, character-led 2D cartoon shorts. The repository includes a deterministic Pillow-based preview renderer that produces a real silent MP4. This is a technical preview, not a finished AI-produced episode.

## Quick start

Requirements: Python 3.10+, Pillow, FFmpeg (and FFprobe for media inspection).

```bash
python -m pip install -e .
animation-agent doctor
animation-agent new episode-001
animation-agent prompts list
animation-agent prompts show voiceover_audio_director
animation-agent render-preview --output out/preview.mp4
```

The preview defaults to four 7-second story beats (28 seconds), 480×854 at 12fps. For the intended delivery specification, the production target remains 1080×1920 at 30fps; that full-resolution final pipeline is not implemented yet.

## Professional V2 prompt system

The repository now includes 12 role-specific professional department prompts in [agent/data/production_prompts.json](agent/data/production_prompts.json). The CLI can list departments and print an individual prompt. The system includes:

- Executive creative direction, professional screenwriting, storyboard/DP, character art direction and production design.
- A **separate voice-over and audio production department** with a voice bible, recording direction, real audio-stem requirements, dialogue alignment and audio QC.
- Lead animation, compositing/VFX, sound design/music, senior editing/finishing, independent technical and child-safety QA, and executive production/evidence management.
- Shared character and episode continuity bibles, timestamped production control, asset versioning, independent quality gates and voice identity consistency.
- Explicit artifact, provenance, evidence and truthful-status requirements.

## What works now

- Environment preflight for Python, Pillow, NumPy, FFmpeg and FFprobe.
- Episode workspace creation with a truthful manifest.
- Deterministic four-beat 2D preview rendered to H.264 MP4.
- Versioned department prompt library, loader and CLI inspection commands.
- CI tests for the project contract and MP4 smoke render.

## Still not implemented

The V2 prompts define department responsibilities and required handoffs; they do **not** by themselves create autonomous workers or connect external generation tools. The following remain unimplemented until separately built and tested:

- Gemini story-generation/API adapter and orchestration.
- Voice-over recording/generation tool integration, phrase alignment and final audio mix.
- Production-quality character, background and animation asset generation.
- Full 1080×1920, 30fps, 28-second final episode production pipeline.
- Executable independent child-safety review workflow.
- YouTube upload, receipts and public-visibility read-back.

Gemini is the intended reasoning provider, but its API adapter is **not implemented or connected** in this version. No provider fallback or paid billing is enabled. Publishing, automatic upload and automatic scheduling remain disabled. Approval of the prompt system is not publishing approval. Never label a preview as a completed episode, or claim publishing without platform evidence. See [AGENT.md](AGENT.md).
