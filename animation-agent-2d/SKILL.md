---
name: 2d-animation-short
description: Make a vertical 2D animated cartoon short. Offers 10 ideas, writes the script, then turns the user's voiceover into a finished 1080x1920 MP4 with synthesized music and SFX at half the voice level. Use for any cartoon short, 2D animation, animated story or explainer video request.
---

# 2D animation short: idea → script → voiceover → finished MP4

The look: flat 2D bean-head characters with plum outlines, painted-flat parallax backgrounds (sky, mountains, hills, ground), simple props, squash/spring animation and gliding cameras. Output is 1080x1920, 30 fps, exactly as long as the voiceover. The user's voice is never altered. Music and SFX are synthesized and sit at **50 % of the voice level**. Pure Python (Pillow + numpy) and ffmpeg: no 3D, no browser, no network.

## Rules
- Stories, characters and shots are original. Never recreate another creator's video shot for shot.
- No real, named living people as characters. No brand mascots or logos.
- Fiction is labeled fiction. Anything presented as true must be verified with a web search first; mark disputed accounts "legend says". Do not glorify crime, invent evidence, or present allegations as fact.
- No captions unless asked. In-world text (a sign) is fine.
- Never edit or re-time the voice. The picture is timed to it, and each visual reaction lands 0-3 frames before its word.
- Claude cannot hear audio. Timing needs the script text, so always get it with the voiceover.
- Audio levels come only from `mix.py` (music at -6.0 dB vs voice, SFX at or below). No hand mixing, ducking or compression.
- Keep the user informed with a task list. Send a stills contact sheet before the long render.

## Stage 1: Intake (always first)
If a voiceover is already attached, skip to Stage 4 (get the script text too). Otherwise ask one question: **"Where are you starting from?"**
- **Voiceover ready**: ask for the upload plus the script text.
- **I have a script, need the voiceover**: tighten it per Stage 3, give recording tips, ask for the upload.
- **Need ideas and a script**: go to Stage 2.
Also ask for the language (English, Filipino/Tagalog, or Taglish; natural spoken wording, no awkward mixing) and the target length (default 20-30 s, up to 60 s).

## Stage 2: 10 ideas
Give exactly 10 numbered ideas in one reply and ask for a number (or "more"). Each has: **Title** (5-8 words), **Hook line** (first spoken sentence, a paradox stated as fact), **The twist** (one line), **Why it animates well** (2-3 big visual moments), **True or legend** (documented, disputed, folklore, or fiction).
Good ideas have one surprising story with visible cause and effect, an everyman hero, escalating stakes, a last-line twist, and a setting buildable from the kit's props and scenes (village, tower, bridge, desert, night, indoor). Mix eras and themes. Nothing graphic or political.

## Stage 3: Script (after they pick)
Narration only, about 3.7 words/s in English (20 s ≈ 75 words, 30 s ≈ 110, 60 s ≈ 220); Filipino and Taglish run slightly slower, so use about 3.2. Formula: **Hook** (sentence 1, the absurd fact) → **Setting** (1-2 lines, one concrete detail) → **Escalation** (2-4 beats, each bigger, one exaggeration joke) → **Pivot** ("But when…" with the real mechanism) → **Twist** (short, ironic, the last words).
Plain spoken language, contractions, 8-15 word sentences, numbers as words, never describe what the viewer already sees.
Reply with: the script in a copyable block (word count, estimated length), a one-paragraph visual plan, recording tips (one steady warm voice, a little slower than chatty, natural pauses at sentence ends, export without music), and the ask: **"Upload the voiceover when it's ready and I'll make the full video."** Save the final script text as `script.txt`.

## Stage 4: Build (after the voiceover arrives)
Do everything below without stopping unless timing cannot be resolved.

### 4.0 Set up
Locate this folder, then `bash <skill>/kit/new_project.sh <slug>`. It creates `~/shorts/<slug>/` with the engine, tools and a demo `story.py`. Requires Python 3 with `pillow` and `numpy`, and `ffmpeg`. Treat `kit/` as read-only; edit only the project copy.

### 4.1 Timing
`python3 timing.py voice.mp3 script.txt` writes `work/phrases.json`: `N` frames and phrases with `f0`/`f1`. Sentence ends are anchored to the longest real pauses; commas are interpolated. Check the printed list: boundaries should sit at pauses. Total frames = round(duration × 30).

### 4.2 Shot plan (`work/PLAN.md` before code)
One row per shot: phrase range, frames, scene, camera move, characters/pose/face, props, fx, SFX cue. Usually one shot per phrase (group tiny ones with `SHOT_AT`). Illustrate every sentence literally; props carry the jokes. Vary size: hook medium-close → wide reveal → two-shot → insert on the key object → reaction close-up → move for the payoff. Light for beats: `day` normal, `golden` for decline or drama, `night` for explanation; a time jump gets a 6-frame white `flash`. The twist line gets a sting (music stops, `sting` SFX, push-in with roll or `kick`).

### 4.3 Write `story.py`
It must export `N`, `CUES` and `frame(f)`; everything is a pure function of `f`. Start from the demo.
- `frame(f)` returns `dict(scene, cam, items, tint=(r,g,b,alpha), flash=0..1, vignette=.22)`.
- **Scenes**: `day`, `golden`, `night`, `desert`, `indoor` (edit `SCENES` in `engine2d.py` for more). Characters stand on `GROUND_Y` (1300) plus 0-250 for depth. Items sort by `y`; `par>1` draws as foreground.
- **Items**: `dict(kind='actor', x, y, s, outfit, face, pose, flip, walk, look, lift, squash, seed, armR/armL)`; `dict(kind='prop', name, x, y, s, par, ...)`; `dict(kind='fx', name, x, y, t=0..1)`.
- **Outfits**: peasant, soldier, king, merchant, kid, scientist, sailor, granny. Add new ones to `OUTFITS` (body, pants, skin, hair, hat helmet/cap/crown/tophat, beard, glasses).
- **Faces**: neutral, happy, laugh, sad, shock, angry, smirk, sleep, squint. **Poses**: hang, wave, point, up, hip, cheek, cross, shrug, thumb (or pass `armR=(upper, lower)` angles).
- **Props**: house, tree, pine, bush, rock, crate, sign(text), cloud, tower, flag, chest, fence, bridge. Register new ones with `PROPS['name'] = fn(p, item)`, drawn with `p.ell/rrect/poly/line/arc/chord/text`.
- **FX**: dust, zzz, sparkle, pop(text), rain.
- **Camera**: `cam_from_keys([(frame, x, y, zoom, roll), ...], f)` glides with smootherstep and always creeps slightly. Add `kick(f, f0)` to x (and `*0.1` to roll) for impacts. Visible half-width is 540/zoom, so stage characters close together.
- **Motion**: anticipation → `back()` overshoot → `spring()` settle; `squash` on landings; `walk=f*.36` while moving, `None` when still; keep something always moving (clouds, flags, zzz).

### 4.4 Look check
`python3 render.py stills "<mid-shot frames>" --ss 1` then `python3 sheet.py stills stills/sheet.jpg 4`. View the sheet and fix: characters cut by the frame edge, overlaps hiding faces, wrong scene or light, text clipped. Send the sheet with a one-line shot summary, then start the full render.

### 4.5 Sound
Fill `CUES = dict(music_off_s=<twist time in s>, sfx=[(frame, 'name'), ...])`. SFX: whoosh, thunk, ting, sting, pop, crash, splash, boing, creak. Then `python3 audio.py story.py` and `python3 mix.py voice.mp3 work/music.wav work/sfx.wav`. Confirm music shows -6.0 dB vs voice and SFX at or below. Lock picture timing first; any timing change means re-running audio and mix.

### 4.6 Render and finish
`python3 render.py frames "0-<N-1>"` (parallel; run it in the background and watch progress; `RESUME=1` continues). Then `python3 finish.py "Title"`: one linear gain to about -14 LUFS, a peak limiter, H.264 CRF 17 + AAC, freeze/black QA, and `out/qa_sheet.jpg`. Look at the sheet; frozen spans of 0.4 s or more, or black frames, need a fix. Deliver `out/short.mp4` with a few lines on what each shot shows, and offer captions, tweaks, or the next idea.

## Reference
- `engine2d.py` draws each frame at 2x then downsamples; `--ss 1` is for quick previews. Roughly 0.25 s per frame per core.
- `timing.py` · `audio.py` · `mix.py` · `render.py` · `finish.py` · `sheet.py` are small, single-file tools; read them before changing behavior.
