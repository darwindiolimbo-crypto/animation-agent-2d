# 2D Animation Short Agent

An AI agent workspace that turns an idea into a finished vertical 2D cartoon short (1080x1920, 30 fps MP4):

**idea → script → your voiceover → animated video with music and SFX at half the voice level.**

## Use it
1. Give `SKILL.md` to your AI agent (Claude skill folder, or paste it as the agent's instructions).
2. Tell the agent what you want. It offers 10 ideas, writes the script, and asks for your voiceover.
3. Upload the voiceover. The agent builds, previews and renders the video with the tools in `kit/`.

## Layout
```
SKILL.md              the agent's instructions (stages, rules, story.py API)
kit/engine2d.py       flat 2D renderer: scenes, characters, props, fx, camera
kit/timing.py         script + voiceover -> frame timing (work/phrases.json)
kit/audio.py          synthesized music + SFX stems
kit/mix.py            levels: music and SFX at 50% of the voice
kit/render.py         parallel frame renderer
kit/finish.py         loudness, encode, QA
kit/sheet.py          contact sheets for look checks
kit/new_project.sh    creates ~/shorts/<slug> from the kit
kit/examples/         demo story
```

## Quick test (no voiceover needed beyond a short audio file)
```
bash kit/new_project.sh demo && cd ~/shorts/demo
python3 timing.py voice.mp3 script.txt && python3 audio.py story.py
python3 mix.py voice.mp3 work/music.wav work/sfx.wav
python3 render.py frames "0-<N-1>" && python3 finish.py "Demo"
```
Requires Python 3 with `pillow` and `numpy`, plus `ffmpeg`.
