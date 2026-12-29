#!/usr/bin/env python3
"""Render the original underwater temple obby Episode 2 with a new explorer hero."""
from PIL import Image, ImageDraw, ImageFont
import math, os, shutil, subprocess, tempfile, wave, struct, textwrap, sys
from pathlib import Path

W, H, FPS, DURATION = 720, 1280, 24, 46.0
OUT = Path("output")
OUT.mkdir(exist_ok=True)
FRAMES = OUT / "episode2_frames"
FRAMES.mkdir(exist_ok=True)

BEATS = [
    (0.0, 6.5, "THE SUNKEN TEMPLE!", "A hidden ocean temple has appeared. Can our new explorer uncover its secret?", "hook"),
    (6.5, 15.0, "DIVE THROUGH THE RUINS!", "Swim between ancient stone arches and drifting sea crystals. Watch the current!", "arches"),
    (15.0, 24.0, "WEAVE THE KELP MAZE!", "The giant kelp is moving. Find the twisting path through the underwater garden!", "kelp"),
    (24.0, 34.0, "THE PEARL GATE TRIAL!", "Ride the rising bubbles and pass through the pearl rings without losing your way!", "rings"),
    (34.0, 41.5, "THE TEMPLE AWAKENS!", "The ancient doors are opening. Our explorer found the hidden ocean treasure!", "finish"),
    (41.5, 46.0, "WHAT LIES BELOW?", "A deeper chamber just opened. Would you explore the next underwater level?", "end"),
]
BG1, BG2 = (4, 58, 91), (5, 18, 55)
CYAN, PURPLE, WHITE = (0, 212, 255), (123, 97, 255), (248, 250, 255)

def font(size, bold=True):
    paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_TITLE, F_CAP, F_SMALL = font(37), font(35), font(22)

def rect(d, xy, fill, outline=None, width=1):
    d.rectangle(xy, fill=fill, outline=outline, width=width)

def centered(d, y, text, f, fill, stroke=3):
    box = d.textbbox((0,0), text, font=f, stroke_width=stroke)
    x = (W - (box[2]-box[0]))//2
    d.text((x,y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(5,7,20))

def avatar(d, x, y, t, scale=1.0, jumping=0):
    """Episode 2's original deep-sea explorer: bubble helmet, coral suit and flippers."""
    s = scale
    bob = int(7 * math.sin(t * 2.4))
    y += bob
    # Soft shadow / water glow
    d.ellipse((x-54*s, y+111*s, x+56*s, y+128*s), fill=(3, 24, 48))
    # Orange flippers and navy boots
    d.polygon([(x-30*s,y+102*s),(x-7*s,y+105*s),(x-2*s,y+137*s),(x-39*s,y+132*s)], fill=(255,137,48))
    d.polygon([(x+7*s,y+105*s),(x+30*s,y+102*s),(x+40*s,y+132*s),(x+3*s,y+137*s)], fill=(255,137,48))
    # Legs, teal wetsuit
    rect(d,(x-27*s,y+55*s,x-5*s,y+111*s),(12,104,116))
    rect(d,(x+5*s,y+55*s,x+27*s,y+111*s),(12,104,116))
    # Torso with bright coral-orange harness
    rect(d,(x-39*s,y+1*s,x+39*s,y+67*s),(10,151,157),(135,248,235),max(2,int(3*s)))
    rect(d,(x-34*s,y+10*s,x+34*s,y+20*s),(255,137,48))
    rect(d,(x-8*s,y+24*s,x+8*s,y+43*s),(255,220,95))
    # Arms with chunky aqua gloves
    arm_swing = int(9*math.sin(t*3.2)*s)
    rect(d,(x-58*s,y+8*s+arm_swing,x-38*s,y+52*s+arm_swing),(12,104,116))
    rect(d,(x+38*s,y+8*s-arm_swing,x+58*s,y+52*s-arm_swing),(12,104,116))
    d.ellipse((x-61*s,y+43*s+arm_swing,x-36*s,y+63*s+arm_swing),fill=(65,235,211))
    d.ellipse((x+36*s,y+43*s-arm_swing,x+61*s,y+63*s-arm_swing),fill=(65,235,211))
    # Large golden diving helmet: unmistakably different head silhouette
    d.ellipse((x-43*s,y-78*s,x+43*s,y+9*s),fill=(245,185,58),outline=(255,236,145),width=max(2,int(4*s)))
    d.ellipse((x-33*s,y-68*s,x+33*s,y-1*s),fill=(125,224,225),outline=(235,255,250),width=max(2,int(4*s)))
    # Visible friendly face behind glass, with curly dark hair
    d.arc((x-24*s,y-57*s,x+2*s,y-26*s),190,350,fill=(53,35,43),width=max(3,int(7*s)))
    d.ellipse((x-17*s,y-43*s,x-8*s,y-34*s),fill=(18,40,54))
    d.ellipse((x+8*s,y-43*s,x+17*s,y-34*s),fill=(18,40,54))
    d.arc((x-13*s,y-30*s,x+13*s,y-10*s),5,175,fill=(105,50,48),width=max(2,int(3*s)))
    # Helmet side fittings and oxygen pack
    d.ellipse((x-48*s,y-42*s,x-34*s,y-28*s),fill=(255,137,48),outline=(255,230,140))
    d.ellipse((x+34*s,y-42*s,x+48*s,y-28*s),fill=(255,137,48),outline=(255,230,140))
    rect(d,(x+36*s,y+15*s,x+54*s,y+57*s),(255,137,48),(255,220,120),max(1,int(2*s)))

def draw_scene(t, beat):
    idx = beat[4]
    im = Image.new("RGB",(W,H))
    d=ImageDraw.Draw(im)
    # Deep-ocean gradient and distant light shafts: a completely different world from Episode 1.
    for y in range(0,H,8):
        q=y/H
        c=tuple(int(BG1[k]*(1-q)+BG2[k]*q) for k in range(3))
        d.rectangle((0,y,W,y+7),fill=c)
    for i in range(7):
        x=35+i*112
        d.polygon([(x,150),(x+34,150),(x+145,940),(x+72,940)],fill=(8,75,105))
    # Distant reef silhouettes and coral fans
    for i in range(9):
        x=(i*91+22)%W
        d.ellipse((x-65,790+(i%3)*35,x+65,1040),fill=(7,48,77))
        for k in range(4):
            d.line((x,960-k*22,x+(k-2)*19,850-k*27),fill=(22,135+8*k,133),width=7)
    # Floating bubbles at different depths
    for i in range(34):
        x=(i*83+int(t*19*(1+(i%3)*.2)))%W
        y=(H-180-(i*137+int(t*48))%1050)
        r=3+(i%5)*2
        d.ellipse((x-r,y-r,x+r,y+r),outline=(105,226,242),width=2)
    centered(d,55,"ROBLOX CHALLENGE PH",F_SMALL,CYAN,2)
    centered(d,105,beat[2],F_TITLE,WHITE,3)

    # Distinct route: broken temple stairways, curved arch corridor, moving kelp maze,
    # rising bubble columns and a monumental double-door pearl chamber.
    if idx in ("hook","arches"):
        # Ancient stepped stone ruins; staggered heights and offset columns.
        for i in range(5):
            px=38+i*132
            py=900-(i%3)*74+int(5*math.sin(t*1.7+i))
            rect(d,(px,py,px+94,py+28),(63,111,132),(137,207,203),3)
            rect(d,(px+10,py+28,px+84,py+42),(31,72,101))
            d.ellipse((px+28,py-18,px+65,py+18),outline=(255,203,100),width=5)
        # broken temple arch in the distance
        rect(d,(505,490,535,835),(29,105,130))
        rect(d,(640,490,670,835),(29,105,130))
        rect(d,(505,470,670,505),(45,143,157))
        avatar(d,110+int((t*48)%390),700-abs(math.sin(t*2.1))*70,t,0.95)
        centered(d,760,"ANCIENT SUNKEN ARCHWAY",F_SMALL,(125,245,235),2)
    elif idx=="kelp":
        # Tall twisting kelp stalks create a vertical slalom, not a bridge.
        for i in range(7):
            x=65+i*98
            sway=int(28*math.sin(t*2.2+i*.8))
            d.line((x,1000,x+sway,510),fill=(20,158,119),width=13)
            for k in range(5):
                yy=570+k*76
                side=-1 if (k+i)%2 else 1
                d.ellipse((x+sway//2+side*24-19,yy-31,x+sway//2+side*24+19,yy+31),fill=(37,191,139),outline=(100,235,184),width=2)
        # coral hoops form a winding swim path
        for i in range(4):
            x=130+i*155
            y=690+int(50*math.sin(t*1.4+i))
            d.ellipse((x-43,y-75,x+43,y+75),outline=(255,134,99),width=9)
        avatar( d, 90+int((t%9)*55), 670-abs(math.sin(t*1.5))*45, t, .9)
        centered(d,760,"TWISTING KELP GARDEN",F_SMALL,(117,246,190),2)
    elif idx=="rings":
        # Bubble columns and luminous pearl rings at three different elevations.
        for i in range(3):
            x=125+i*235
            d.rounded_rectangle((x-42,500,x+42,1000),radius=38,fill=(10,91,132),outline=(52,196,221),width=4)
            for j in range(7):
                yy=930-((j*73+int(t*85))%410)
                rr=7+(j%3)*4
                d.ellipse((x-rr,yy-rr,x+rr,yy+rr),outline=(165,244,255),width=3)
            y=660+(i%2)*105
            d.ellipse((x-58,y-58,x+58,y+58),outline=(255,215,110),width=11)
            d.ellipse((x-39,y-39,x+39,y+39),outline=(255,248,205),width=4)
        avatar(d,75+int((t%8)*68),690-abs(math.sin(t*2))*110,t,.88)
        centered(d,760,"PEARL RING ASCENT",F_SMALL,(255,225,135),2)
    else:
        # Monumental carved doors and pearl dais, unlike the old neon finish gate.
        rect(d,(75,720,645,1010),(36,89,112),(116,214,211),6)
        rect(d,(145,420,300,820),(23,105,127),(121,215,204),8)
        rect(d,(420,420,575,820),(23,105,127),(121,215,204),8)
        for x in (222,498):
            d.ellipse((x-35,555,x+35,625),fill=(255,218,122),outline=(255,247,204),width=6)
        d.ellipse((290,650,430,790),fill=(255,218,122),outline=(255,250,215),width=8)
        d.ellipse((322,682,398,758),fill=(245,255,246),outline=(255,255,255),width=5)
        centered(d,635,"TEMPLE OF THE TIDAL PEARL",font(30),WHITE,3)
        avatar(d,360,730,t,1.0)
        for i in range(16):
            x=(i*47+int(t*22))%W
            y=500+(i*59)%280
            d.ellipse((x,y,x+8,y+8),fill=(255,220,125) if i%2 else (112,242,228))
    # Caption panel and persistent channel identity.
    rect(d,(30,1035,690,1200),(4,23,43),(65,151,176),3)
    caption=textwrap.fill(beat[3],width=34)
    cap_font=font(27)
    bb=d.multiline_textbbox((0,0),caption,font=cap_font,spacing=7,align="center",stroke_width=2)
    cap_w,cap_h=bb[2]-bb[0],bb[3]-bb[1]
    d.multiline_text(((W-cap_w)//2,1050+max(0,72-cap_h)//2),caption,font=cap_font,fill=WHITE,spacing=7,align="center",stroke_width=2,stroke_fill=(2,13,25))
    centered(d,1160,"PLAY • JUMP • WIN",F_SMALL,CYAN,2)
    return im

def make_audio(work):
    # Prefer a natural neural voice; use slower eSpeak only as a fallback.
    voice_files = []
    neural = True  # Always use the installed neural TTS module; never silently fall back to robotic eSpeak.
    for i, beat in enumerate(BEATS):
        voice = work / ("voice_" + str(i) + (".mp3" if neural else ".wav"))
        if neural:
            subprocess.run([sys.executable, "-m", "edge_tts", "--voice", "en-US-AriaNeural", "--rate", "-8%", "--text", beat[3], "--write-media", str(voice)], check=True)
        else:
            raise RuntimeError("Neural voice generation failed. Check internet access and run: python -m pip install edge-tts")
        voice_files.append(voice)
    music = work / "original_bgm.wav"
    rate = 22050
    with wave.open(str(music), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        chunk = bytearray()
        for n in range(int(rate * DURATION)):
            sec = n / rate
            notes = (110.0, 138.59, 164.81, 220.0)
            freq = notes[int(sec // 2.2) % len(notes)]
            env = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.8 * sec))
            val = int(700 * env * (math.sin(2 * math.pi * freq * sec) + 0.35 * math.sin(2 * math.pi * 2 * freq * sec)))
            chunk += struct.pack("<h", max(-32767, min(32767, val)))
            if len(chunk) >= 8192: wf.writeframesraw(chunk); chunk.clear()
        if chunk: wf.writeframesraw(chunk)
    cmd = ["ffmpeg", "-y"]
    for voice in voice_files: cmd += ["-i", str(voice)]
    cmd += ["-i", str(music)]
    filters, labels = [], []
    for i, beat in enumerate(BEATS):
        delay = int(beat[0] * 1000)
        filters.append("[%d:a]adelay=%d|%d,volume=1.0[v%d]" % (i, delay, delay, i))
        labels.append("[v%d]" % i)
    mi = len(voice_files)
    filters.append("[%d:a]volume=0.12[m]" % mi)
    filters.append("".join(labels) + "[m]amix=inputs=%d:duration=longest:normalize=0,alimiter=limit=0.92[a]" % (len(voice_files)+1))
    mixed = work / "mix.wav"
    cmd += ["-filter_complex", ";".join(filters), "-map", "[a]", "-t", str(DURATION), str(mixed)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return mixed

def main():
    for p in FRAMES.glob("frame-*.jpg"): p.unlink()
    for n in range(int(FPS*DURATION)):
        t=n/FPS
        beat=next((b for b in BEATS if b[0] <= t < b[1]),BEATS[-1])
        draw_scene(t,beat).save(FRAMES/f"frame-{n:05d}.jpg",quality=88,optimize=True)
    with tempfile.TemporaryDirectory(prefix="obby-audio-") as td:
        audio=make_audio(Path(td))
        target=OUT/"ROBLOX_CHALLENGE_PH_EPISODE_2.mp4"
        subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(FRAMES/"frame-%05d.jpg"),
                        "-i",str(audio),"-map","0:v:0","-map","1:a:0","-t",str(DURATION),
                        "-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p",
                        "-c:a","aac","-b:a","160k","-movflags","+faststart",str(target)],check=True)
    print(f"CREATED: {target}")
    print(f"DURATION: {DURATION}s | SIZE: 720x1280 | FPS: {FPS}")
    print("Contains animated blocky avatar/scenes, English neural narration, burned-in captions and original generated background music.")
if __name__=="__main__":
    main()
