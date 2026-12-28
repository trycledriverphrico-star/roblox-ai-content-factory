#!/usr/bin/env python3
"""Render the approved original blocky obby Episode 1 (vertical, watermark-free)."""
from PIL import Image, ImageDraw, ImageFont
import math, os, shutil, subprocess, tempfile, wave, struct, textwrap
from pathlib import Path

W, H, FPS, DURATION = 720, 1280, 24, 43.6
OUT = Path("output")
OUT.mkdir(exist_ok=True)
FRAMES = OUT / "episode1_frames"
FRAMES.mkdir(exist_ok=True)

BEATS = [
    (0.0, 7.0, "THINK YOU CAN BEAT THIS OBBY?", "Think you can beat this Roblox obby?", "hook"),
    (7.0, 16.0, "JUMP… DON'T FALL!", "First, make the jump. One mistake and it's back to the start!", "platforms"),
    (16.0, 25.0, "WATCH THE MOVING OBSTACLES!", "Next, cross the bridge and watch those moving obstacles!", "bridge"),
    (25.0, 35.0, "TIME EVERY JUMP!", "Now the tricky part. Time every jump and keep moving!", "lava"),
    (35.0, 41.0, "YOU MADE IT!", "And that's the finish! Did you beat it?", "finish"),
    (41.0, 43.6, "COMMENT: I WON!", "Comment, I won!", "end"),
]
BG1, BG2 = (10, 16, 43), (27, 10, 67)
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
    s = scale
    # shadow
    d.ellipse((x-43*s, y+112*s, x+47*s, y+130*s), fill=(5,7,22))
    # legs and shoes
    leg = int(48*s)
    bob = int(8*math.sin(t*8))
    rect(d,(x-28*s,y+58*s+bob,x-5*s,y+58*s+leg),(36,74,170))
    rect(d,(x+5*s,y+58*s-bob,x+28*s,y+58*s+leg),(36,74,170))
    rect(d,(x-34*s,y+99*s+bob,x-1*s,y+112*s+bob),(20,225,255))
    rect(d,(x+1*s,y+99*s-bob,x+34*s,y+112*s-bob),(20,225,255))
    # torso and arms
    rect(d,(x-39*s,y+4*s,x+39*s,y+65*s),(123,97,255), (205,195,255), max(1,int(3*s)))
    arm = int(20*s)
    rect(d,(x-57*s,y+10*s,x-39*s,y+53*s),(0,190,235))
    rect(d,(x+39*s,y+10*s,x+57*s,y+53*s),(0,190,235))
    # square head
    rect(d,(x-34*s,y-58*s,x+34*s,y+7*s),(255,190,130),(255,230,200),max(1,int(3*s)))
    # hair, eyes, smile
    rect(d,(x-35*s,y-62*s,x+35*s,y-45*s),(28,22,52))
    rect(d,(x-20*s,y-29*s,x-10*s,y-19*s),(18,20,32))
    rect(d,(x+10*s,y-29*s,x+20*s,y-19*s),(18,20,32))
    d.line((x-10*s,y-5*s,x+10*s,y-5*s), fill=(115,45,50), width=max(2,int(3*s)))

def draw_scene(t, beat):
    idx = beat[4]
    im = Image.new("RGB",(W,H))
    d=ImageDraw.Draw(im)
    # Draw a banded vertical gradient (fast and memory-efficient).
    for y in range(0, H, 8):
        q=y/H
        c=tuple(int(BG1[k]*(1-q)+BG2[k]*q) for k in range(3))
        d.rectangle((0,y,W,y+7), fill=c)
    # distant neon grid and stars
    for x in range(20,W,80):
        d.line((x,210,x,1050), fill=(37,39,91), width=1)
    for y in range(240,1060,80):
        d.line((0,y,W,y), fill=(37,39,91), width=1)
    for i in range(18):
        sx=(i*97+31)%W; sy=(i*173+80)%650
        d.ellipse((sx,sy,sx+4,sy+4), fill=(100,110,190))
    centered(d,55,"ROBLOX CHALLENGE PH",F_SMALL,CYAN,2)
    centered(d,105,beat[2],F_TITLE,WHITE,3)
    # scene stage
    ground=950
    if idx in ("hook","platforms"):
        for i in range(5):
            px=75+i*135
            py=ground-95-(i%2)*65+int(7*math.sin(t*3+i))
            rect(d,(px,py,px+105,py+25),PURPLE,(190,180,255),3)
            rect(d,(px+8,py+25,px+97,py+37),(48,42,112))
        ax=110+((t*90)%500)
        ay=ground-145-abs(math.sin(t*3))*90
        avatar(d,ax,ay,t,0.9)
        centered(d,760,"FLOATING PLATFORM RUN",F_SMALL,CYAN,2)
    elif idx=="bridge":
        # bridge deck and rails
        rect(d,(55,790,665,900),(46,49,102),(140,132,255),4)
        for x in range(70,660,70):
            rect(d,(x,760,x+10,790),CYAN)
            rect(d,(x,900,x+10,930),CYAN)
        # animated obstacles
        for i in range(3):
            ox=180+i*180
            oy=815+int(35*math.sin(t*3+i))
            rect(d,(ox,oy,ox+28,oy+75),CYAN,(220,250,255),2)
        avatar(d,115+int((t%8)*55),770,t,0.85)
        centered(d,700,"OBSTACLE BRIDGE",F_SMALL,CYAN,2)
    elif idx=="lava":
        rect(d,(0,900,W,1050),(235,65,28))
        for x in range(0,W,90):
            yy=900+int(15*math.sin(t*4+x))
            d.ellipse((x,yy,x+85,yy+36), fill=(255,150,32))
        for i in range(4):
            px=35+i*175
            py=790-(i%2)*35
            rect(d,(px,py,px+120,py+25),PURPLE,(200,190,255),3)
        avatar(d,100+int((t%9)*52),660-abs(math.sin(t*2))*65,t,0.9)
        centered(d,700,"LAVA JUMP CHALLENGE",F_SMALL,(255,185,70),2)
    else:
        # finish platform and arch
        rect(d,(65,870,655,980),(44,49,100),(150,140,255),4)
        rect(d,(245,600,275,870),CYAN)
        rect(d,(445,600,475,870),CYAN)
        rect(d,(245,590,475,630),PURPLE,(220,210,255),3)
        centered(d,635,"FINISH",font(38),WHITE,3)
        avatar(d,360,735,t,1.05)
        for i in range(12):
            x=(i*67+int(t*65))%W; y=520+(i*43)%250
            d.ellipse((x,y,x+9,y+9), fill=CYAN if i%2 else PURPLE)
    # Exact narration caption, wrapped to fit the panel.
    rect(d,(30,1035,690,1200),(7,10,30),(55,66,120),3)
    caption = textwrap.fill(beat[3], width=34)
    cap_font = font(27)
    bb = d.multiline_textbbox((0,0), caption, font=cap_font, spacing=7, align="center", stroke_width=2)
    cap_w, cap_h = bb[2]-bb[0], bb[3]-bb[1]
    d.multiline_text(((W-cap_w)//2, 1050+max(0,72-cap_h)//2), caption, font=cap_font, fill=WHITE, spacing=7, align="center", stroke_width=2, stroke_fill=(5,7,20))
    centered(d,1160,"PLAY • JUMP • WIN",F_SMALL,CYAN,2)
    return im

def make_audio(work):
    # Prefer a natural neural voice; use slower eSpeak only as a fallback.
    voice_files = []
    neural = bool(shutil.which("edge-tts"))
    for i, beat in enumerate(BEATS):
        voice = work / ("voice_" + str(i) + (".mp3" if neural else ".wav"))
        if neural:
            subprocess.run(["edge-tts", "--voice", "en-US-AriaNeural", "--rate", "-12%", "--text", beat[3], "--write-media", str(voice)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            engine = "espeak-ng" if shutil.which("espeak-ng") else "espeak"
            if not shutil.which(engine): raise RuntimeError("Install eSpeak with: pkg install espeak")
            subprocess.run([engine, "-v", "en-us", "-s", "132", "-p", "48", "-a", "150", "-g", "180", "-w", str(voice), beat[3]], check=True)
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
        target=OUT/"ROBLOX_CHALLENGE_PH_EPISODE_1.mp4"
        subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(FRAMES/"frame-%05d.jpg"),
                        "-i",str(audio),"-map","0:v:0","-map","1:a:0","-t",str(DURATION),
                        "-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p",
                        "-c:a","aac","-b:a","160k","-movflags","+faststart",str(target)],check=True)
    print(f"CREATED: {target}")
    print(f"DURATION: {DURATION}s | SIZE: 720x1280 | FPS: {FPS}")
    print("Contains original animated blocky avatar/scenes, English offline narration, captions and original generated background music.")
if __name__=="__main__":
    main()
