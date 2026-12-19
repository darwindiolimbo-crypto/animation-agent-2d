# Animation Agent 2D

A starter project for producing original, funny 2D pixel/cartoon story episodes with auditable production outputs.

## Current repository status
This is an initial scaffold, not a complete autonomous production agent. The source animation kit from the supplied ZIP has **not yet been copied into this GitHub repository**. The CLI and config are starter scaffolding only; they do not generate a finished episode.

## Requirements
- Python 3.10+
- Pillow and NumPy
- FFmpeg and FFprobe

## Setup
```bash
python -m pip install -e .
python -m animation_agent doctor
python -m animation_agent new episode-001
```

## Production evidence rules
Never claim an episode was rendered, reviewed, or published without checking the actual artifact or platform receipt. Publishing requires owner approval and a visibility read-back. See [AGENT.md](AGENT.md).

## Next implementation stage
Import and test the original `kit/` renderer/audio/timing files, then implement the orchestration, provider adapter, asset generation, scene pipeline, QA, and publishing integrations. Do not treat scripts, prompts, placeholders, or still frames as completed video.