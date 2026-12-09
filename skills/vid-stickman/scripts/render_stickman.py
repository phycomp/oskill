"""B-mode local stickman renderer (vid-stickman): PIL frames + ffmpeg, silent captioned.
Best-effort local render, NOT equivalent to upstream Ryan V4 baseline (no TTS/assets)."""
import math, pathlib, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/TTF/uming.ttc"
W, H = 1280, 720
def font(sz):
    try: return ImageFont.truetype(FONT, sz, index=0)
    except Exception: return ImageFont.load_default()

def stick(d, cx, cy, s, arm_deg, lean=0.0, wave=False):
    # slender figure ~4 heads: head r, torso, legs, arms(s=scale ~170px tall)
    r = s*0.11; hy = cy - s*0.5
    d.ellipse([cx-r, hy-r, cx+r, hy+r], outline=(20,20,20), width=5)
    # eyes (close-set ovals), hair tufts signature
    for dx in (-r*0.35, r*0.35): d.ellipse([cx+dx-3, hy-2, cx+dx+3, hy+8], fill=(20,20,20))
    d.arc([cx-r*0.7, hy-r*1.5, cx-r*0.1, hy-r*0.5], 200, 340, fill=(20,20,20), width=4)
    d.arc([cx+r*0.1, hy-r*1.5, cx+r*0.7, hy-r*0.5], 200, 340, fill=(20,20,20), width=4)
    neck=y=hy+r; hip=neck+s*0.42
    leanx = lean*s*0.3
    d.line([cx,neck,cx+leanx,hip], fill=(20,20,20), width=5)
    d.line([cx+leanx,hip,cx-s*0.16,hip+s*0.42], fill=(20,20,20), width=5)
    d.line([cx+leanx,hip,cx+s*0.18,hip+s*0.40], fill=(20,20,20), width=5)
    a=math.radians(arm_deg)
    d.line([cx+leanx*0.6,neck+s*0.08, cx+leanx*0.6+s*0.28*math.cos(a), neck+s*0.08+s*0.28*math.sin(a)], fill=(20,20,20), width=5)
    d.line([cx+leanx*0.6,neck+s*0.08, cx+leanx*0.6-s*0.24, neck+s*0.30], fill=(20,20,20), width=5)

def frame(shot, t):
    im = Image.new("RGB",(W,H),(253,253,252)); d=ImageDraw.Draw(im)
    for x in range(0,W,64): d.line([x,0,x,610], fill=(230,231,232), width=1)
    for y in range(0,610,64): d.line([0,y,W,y], fill=(230,231,232), width=1)
    d.text((60,36), shot["title"], font=font(54), fill=(20,20,20))
    d.text((62,104), shot["sub"], font=font(30), fill=(90,90,90))
    # prop board right
    bx,by=760,180
    d.rounded_rectangle([bx,by,bx+420,by+300], radius=18, outline=(20,20,20), width=4)
    d.text((bx+24,by+18), shot["prop"], font=font(30), fill=(160,30,30))
    for i,ln in enumerate(shot["lines"]):
        d.text((bx+24,by+70+i*44), "• "+ln, font=font(27), fill=(30,30,30))
    arm = -60 + 50*t  # raise arm over shot
    stick(d, 330, 430, 300, arm, lean=0.15*t)
    if shot.get("wave"):
        xs=[330+230*math.sin(t*6+i) for i in range(3)]
        for x in xs: d.arc([x-14,300,x+14,328],0,180,fill=(180,120,0),width=4)
    d.rectangle([0,610,W,H], fill=(253,253,252))
    d.line([0,610,W,610], fill=(200,200,200), width=2)
    cap=shot["caption"]
    tw=d.textlength(cap, font=font(34)); d.text(((W-tw)/2,652), cap, font=font(34), fill=(20,20,20))
    return im

def render(topic_id, shots, out_mp4, fps=12, sec_per=2.5):
    tmp=pathlib.Path(f"/home/josh/temp/vid-{topic_id}"); tmp.mkdir(parents=True,exist_ok=True)
    n=0
    for si,shot in enumerate(shots):
        for fi in range(int(fps*sec_per)):
            frame(shot, fi/(fps*sec_per)).save(tmp/f"f{n:04d}.png"); n+=1
    cmd=["ffmpeg","-y","-framerate",str(fps),"-i",str(tmp/"f%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-crf","20",str(out_mp4)]
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: raise RuntimeError(r.stderr[-2000:])
    return n

if __name__=="__main__":
    print("render_stickman module; use build_videos.py")
