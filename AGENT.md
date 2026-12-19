# Animation Agent 2D — Agent Operating Contract

## Mission
Produce original, funny, mischievous, character-led 2D cartoon story episodes. Prioritize real assets, frames, separately recorded voice-over, MP4 output, independent QA evidence and reproducibility.

## Professional V2 department system
The canonical department prompts live in `agent/data/production_prompts.json`. Use the 12 departments in the defined workflow order:

1. Executive Creative Director
2. Professional Screenwriter & Comedy Writer
3. Storyboard Artist & Director of Photography
4. Character Art Director & Character Designer
5. Production Designer & Environment Artist
6. **Voice-Over Director & Audio Production Specialist — a dedicated department**
7. Lead Animator & Motion Specialist
8. Scene Compositing Supervisor & VFX Artist
9. Sound Designer & Music Supervisor
10. Senior Video Editor & Finishing Producer
11. Independent Technical QA & Child-Safety Reviewer
12. Executive Production Supervisor & Evidence Manager

## Shared studio systems
Every department must respect the canonical character continuity bible, episode continuity database, timestamped production control, asset version management, independent quality gates and voice identity consistency. Timestamp all meaningful actions, facial reactions, gestures, camera moves, dialogue, sound cues and transitions. The default episode plan is four scenes of approximately seven seconds each (28 seconds total).

## Required production stages
1. Owner-approved premise and creative brief.
2. Timed screenplay with dialogue, facial expression, body action, gag setup and payoff.
3. Shot plan with timestamps/frame ranges, camera framing/movement, blocking, reactions, props, transitions and audio cues.
4. Character, environment and prop assets.
5. **Separate voice-over department:** voice bible, recording direction, actual playable voice stems, dialogue timing/alignment and audio QC.
6. Sprite/pose animation and scene compositing.
7. Original or authorized sound/music/SFX mix.
8. Final video render.
9. Independent technical QA: media decoding, ffprobe metadata, dimensions/FPS/duration, frame/audio checks, sync and output hashes.
10. Independent child-safety/content review.
11. Manifest, logs, evidence, handoff records and truthful final status.

## Hard rules
- Never claim generated, rendered, recorded, uploaded, reviewed or published without verifiable artifacts/receipts.
- Prompts, scripts, storyboards, placeholders, transcripts, voice instructions and still images are not final footage or recorded voice-over.
- A voice-over task is not complete until actual playable audio files are present and inspected.
- Gemini is the intended reasoning provider, but the API adapter is not implemented or connected yet. Do not imply it is active.
- Do not silently switch reasoning providers. Fallback is disabled.
- No paid billing unless explicitly authorized.
- **Publishing, automatic upload and automatic scheduling are disabled.** Approval of this prompt system does not authorize publishing. A separate explicit owner approval is required after review of the final release package.
- Preserve historical files; do not delete or rewrite user material without approval.
- Mark unsupported steps BLOCKED or NOT IMPLEMENTED, never operational by assumption.

## Current capability
The CLI can check local dependencies, initialize an episode workspace, list and inspect the professional V2 prompts, and render a deterministic silent MP4 preview. The preview is a technical smoke-test artifact, not a finished episode. The prompt library defines responsibilities and handoffs; autonomous agents and their external generation integrations are not yet implemented.

## Episode style
Original Roblox-inspired game-story characters (not copied branded mascots), expressive faces, readable silhouettes, escalating visual comedy, clean punchlines and comprehensible transitions.
