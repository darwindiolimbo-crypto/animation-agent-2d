"""Demo story: 3 phrases, 3 shots. Copy to story.py and edit. Everything is a function of the frame f."""
from engine2d import *

PH = load_phrases(); N = PH['N']; P = PH['phrases']     # P[i]['f0'], P[i]['f1'] = frames of phrase i
SHOT_AT = [0, 1, 2]          # phrase index where each shot begins (here: phrases 2+3 share the last shot)
SHOTS = [(P[a]['f0'], P[b]['f0'] if b is not None else N) for a, b in zip(SHOT_AT, SHOT_AT[1:] + [None])]
def shot_of(f): return max(i for i, (a, b) in enumerate(SHOTS) if f >= a)

# Audio cues: music loop plays until music_off_s (the twist), then a low drone. SFX: (frame, name).
CUES = dict(music_off_s=SHOTS[2][0] / FPS, sfx=[(SHOTS[1][0], 'pop'), (SHOTS[2][0] - 2, 'whoosh'), (SHOTS[2][0], 'sting'), (N - 10, 'ting')])

def world(f):
    return [dict(kind='prop', name='cloud', x=300 + f * .6, y=520, s=1.2, par=.9),
            dict(kind='prop', name='cloud', x=820 + f * .4, y=360, s=.9, par=.9),
            dict(kind='prop', name='pine', x=140, y=GROUND_Y - 60, s=1.0),
            dict(kind='prop', name='house', x=1020, y=GROUND_Y, s=1.0),
            dict(kind='prop', name='fence', x=560, y=GROUND_Y + 10, n=6, s=1.0),
            dict(kind='prop', name='sign', x=330, y=GROUND_Y + 60, text='TOWN')]

def frame(f):
    s = shot_of(f); a, b = SHOTS[s]; t = f - a; items = world(f); flash = 0.0
    scene, tint = 'day', None
    if s == 0:     # wide: the farmer walks in
        x = lerp(-120, 640, ease_out(span(f, a, b - 8)))
        walking = x < 636
        items.append(dict(kind='actor', x=x, y=GROUND_Y + 150, outfit='peasant', face='happy', walk=f * .36 if walking else None, s=1.0))
        cam = cam_from_keys([(0, 400, 1000, 1.0), (b, 640, 1020, 1.12)], f)
    elif s == 1:   # medium: waves hello, bounces in
        sq = 1 + .12 * (1 - spring(t / FPS)) * (1 if t < 14 else 0)
        items.append(dict(kind='actor', x=640, y=GROUND_Y + 150, outfit='peasant', face='laugh', pose='wave', squash=sq))
        items.append(dict(kind='fx', name='sparkle', x=760, y=GROUND_Y - 330, t=span(t, 0, 20)))
        cam = cam_from_keys([(a, 640, 1010, 1.5), (b, 650, 990, 1.65, 2)], f)
    else:          # time jump to dusk: nobody answers; granny sleeps
        scene, tint = 'golden', (255, 205, 150, .25)
        flash = max(0, 1 - t / 6)
        items.append(dict(kind='actor', x=640, y=GROUND_Y + 150, outfit='peasant', face='squint', pose='shrug', look=(1, 0)))
        items.append(dict(kind='actor', x=930, y=GROUND_Y + 120, outfit='granny', face='sleep', pose='cross', s=.9, flip=-1, seed=5))
        items.append(dict(kind='fx', name='zzz', x=960, y=GROUND_Y - 330, t=(f * .02) % 1))
        cam = cam_from_keys([(a, 640, 1000, 1.3), (a + 40, 800, 1010, 1.45, -3), (b, 840, 1010, 1.55, -3)], f)
        cam['x'] += kick(f, a, 16)
    return dict(scene=scene, cam=cam, items=items, tint=tint, flash=flash)
