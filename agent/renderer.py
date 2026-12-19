"""Deterministic 2D cartoon preview renderer.

This module creates an actual silent MP4 preview from original Pillow-drawn frames.
It is deliberately labelled a preview: it does not claim to provide AI-generated
story, voice acting, final sound mix, review, or publishing.
"""
from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def _font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default()


def _character(draw, x, floor, scale, color, name, expression="smirk", waving=False):
    w, h = int(72 * scale), int(110 * scale)
    # legs and shoes
    draw.rounded_rectangle((x-w//3, floor-h//3, x-5*scale, floor+12*scale), radius=5*scale, fill=(42, 45, 58))
    draw.rounded_rectangle((x+5*scale, floor-h//3, x+w//3, floor+12*scale), radius=5*scale, fill=(42, 45, 58))
    draw.ellipse((x-w//2, floor+3*scale, x-2*scale, floor+18*scale), fill=(30, 30, 38))
    draw.ellipse((x+2*scale, floor+3*scale, x+w//2, floor+18*scale), fill=(30, 30, 38))
    # torso and head
    draw.rounded_rectangle((x-w//2, floor-h, x+w//2, floor-h//3), radius=12*scale, fill=color, outline=(45, 30, 55), width=max(1, int(4*scale)))
    head = int(65*scale)
    draw.rounded_rectangle((x-head//2, floor-h-head+8*scale, x+head//2, floor-h+8*scale), radius=12*scale, fill=(255, 205, 155), outline=(45, 30, 55), width=max(1, int(4*scale)))
    ey = floor-h-head//2+5*scale
    draw.ellipse((x-13*scale, ey, x-6*scale, ey+8*scale), fill=(25, 25, 35))
    draw.ellipse((x+6*scale, ey, x+13*scale, ey+8*scale), fill=(25, 25, 35))
    if expression == "shock":
        draw.ellipse((x-5*scale, ey+15*scale, x+5*scale, ey+28*scale), fill=(90, 35, 45))
    else:
        draw.arc((x-12*scale, ey+12*scale, x+12*scale, ey+29*scale), 10, 170, fill=(90, 35, 45), width=max(1, int(3*scale)))
    # beanie
    draw.rounded_rectangle((x-head//2-2*scale, floor-h-head+2*scale, x+head//2+2*scale, floor-h-head//2), radius=9*scale, fill=(230, 205, 45), outline=(45, 30, 55), width=max(1, int(3*scale)))
    # arm gesture
    arm_y = floor-h+20*scale
    if waving:
        draw.line((x+w//2-4*scale, arm_y, x+w//2+22*scale, arm_y-35*scale), fill=(255, 205, 155), width=max(5, int(12*scale)))
    else:
        draw.line((x+w//2-4*scale, arm_y, x+w//2+22*scale, arm_y+20*scale), fill=(255, 205, 155), width=max(5, int(12*scale)))
    draw.text((x, floor+26*scale), name, anchor="mm", font=_font(max(10, int(14*scale))), fill=(255,255,255), stroke_width=max(1,int(2*scale)), stroke_fill=(30,25,40))


def _frame(index: int, width: int, height: int, fps: int, total_frames: int) -> Image.Image:
    t = index / fps
    scene = min(3, int(t // 7))
    im = Image.new("RGB", (width, height), (145, 205, 245))
    d = ImageDraw.Draw(im)
    s = width / 540
    floor = int(height * .78)
    # sky, shop wall, floor and shelves
    d.rectangle((0, 0, width, floor), fill=[(150,210,245),(235,220,185),(220,235,220),(245,205,165)][scene])
    d.rectangle((0, floor, width, height), fill=(105,145,100))
    d.rectangle((0, int(height*.12), width, int(height*.18)), fill=(255,255,255))
    for j in range(3):
        yy=int(height*(.30+j*.13))
        d.rectangle((int(width*.05),yy,int(width*.95),yy+int(10*s)), fill=(130,85,55))
        for k in range(6):
            xx=int(width*(.09+k*.15))
            d.rectangle((xx,yy-int(40*s),xx+int(35*s),yy), fill=[(230,80,80),(70,150,220),(245,190,50)][(j+k)%3])
    # shopping carts: increasingly chaotic pile
    cart_x = int(width*(.68 - .10*math.sin(t*2)))
    carts = [1,2,5,3][scene]
    for c in range(carts):
        cx=cart_x + int((c%2)*34*s - (c//2)*16*s)
        cy=floor-int((c//2)*30*s)
        d.rectangle((cx,cy-int(38*s),cx+int(62*s),cy-int(8*s)), outline=(45,55,65), width=max(2,int(4*s)))
        d.line((cx+int(5*s),cy-int(8*s),cx+int(58*s),cy-int(8*s)), fill=(45,55,65), width=max(2,int(3*s)))
        d.ellipse((cx+int(8*s),cy,cx+int(20*s),cy+int(12*s)),fill=(30,30,35))
        d.ellipse((cx+int(45*s),cy,cx+int(57*s),cy+int(12*s)),fill=(30,30,35))
    # characters move and react per beat
    progress=(t%7)/7
    pip_x=int(width*(.30 + .12*math.sin(progress*math.pi*2)))
    manager_x=int(width*.80)
    _character(d,pip_x,floor,int(s*1.05),(105,205,90),"PIP", "smirk" if scene<2 else "shock",scene==0)
    _character(d,manager_x,floor,int(s*1.18),(55,145,95),"MANAGER","shock" if scene>=2 else "smirk",False)
    captions=[
        "PIP HAS A BRILLIANT PLAN",
        "ONE CART BECOMES FIVE",
        "THE CART AVALANCHE!",
        "THE MANAGER SAW EVERYTHING"
    ]
    title=captions[scene]
    d.rounded_rectangle((int(width*.04),int(height*.035),int(width*.96),int(height*.12)),radius=int(12*s),fill=(35,30,48))
    d.text((width//2,int(height*.078)),title,anchor="mm",font=_font(max(12,int(22*s))),fill=(255,245,190))
    # motion streaks and impact burst during the avalanche beat
    if scene==2:
        cx=int(width*.62); cy=int(height*.58); r=int((24+18*math.sin(t*9))*s)
        pts=[]
        for n in range(16):
            a=n*math.pi/8; rr=r if n%2==0 else r*.45
            pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr))
        d.polygon(pts,fill=(255,220,70),outline=(90,45,45))
    return im


def render_preview(output: str | Path, seconds: float=8, width: int=480, height: int=854, fps: int=12) -> Path:
    if seconds <= 0 or width < 160 or height < 160 or fps < 1:
        raise ValueError("seconds, dimensions, and fps must be positive (minimum 160px dimensions)")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to encode the MP4")
    output=Path(output).expanduser().resolve()
    output.parent.mkdir(parents=True,exist_ok=True)
    frames=round(seconds*fps)
    with tempfile.TemporaryDirectory(prefix="animation-agent-") as td:
        frame_dir=Path(td)
        for i in range(frames):
            _frame(i,width,height,fps,frames).save(frame_dir/f"frame_{i:06d}.png", optimize=True)
        cmd=[ffmpeg,"-y","-v","error","-framerate",str(fps),"-i",str(frame_dir/"frame_%06d.png"),
             "-c:v","libx264","-preset","ultrafast","-crf","23","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
        result=subprocess.run(cmd,capture_output=True,text=True)
        if result.returncode:
            raise RuntimeError(result.stderr[-3000:])
    return output
