#!/usr/bin/env python3
"""Render a standalone, software-3D Roblox-inspired obby episode for Android/Termux."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math, os, shutil, subprocess, tempfile, wave, struct, sys

W,H,FPS,DURATION = 540,960,18,24
OUT=Path("output"); FR=OUT/"episode3d_frames"; OUT.mkdir(exist_ok=True)
FR.mkdir(exist_ok=True)
BG=(8,12,34); CYAN=(20,220,255); PURPLE=(130,75,255); WHITE=(248,250,255)
BEATS=[
 (0,4.0,"THE ULTIMATE 3D OBBY!","A brand-new challenge begins. Can our hero beat the impossible course?"),
 (4,9.0,"JUMP FOR YOUR LIFE!","Run, jump, and land on every floating platform. One mistake changes everything!"),
 (9,14.0,"OVER THE LAVA!","The lava is waiting below. Keep moving and time every single jump!"),
 (14,19.0,"THE FINAL LEAP!","The finish is so close. One last jump stands between our hero and victory!"),
 (19,24.0,"VICTORY… OR A NEW LEVEL?","The gate is glowing! Would you dare to enter the next level? Comment below!")
]
def font(sz):
    for p in ("/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p,sz)
    return ImageFont.load_default()
FT=font(25); FC=font(21); FS=font(15)
def sub(a,b): return tuple(a[i]-b[i] for i in range(3))
def dot(a,b): return sum(a[i]*b[i] for i in range(3))
def norm(a):
    l=math.sqrt(dot(a,a)) or 1
    return tuple(v/l for v in a)
def project(p,cam,target):
    f=norm(sub(target,cam)); right=norm((f[2],0,-f[0])); up=norm((right[1]*f[2]-right[2]*f[1],right[2]*f[0]-right[0]*f[2],right[0]*f[1]-right[1]*f[0]))
    q=sub(p,cam); z=dot(q,f)
    if z<0.2: return None
    x= W/2 + dot(q,right)*690/z
    y= H*0.48 - dot(q,up)*690/z
    return (int(x),int(y),z)
def _rotate_offset(offset, rotation):
    """Rotate a local vertex around its own part center for readable limb articulation."""
    x, y, z = offset
    rx, ry, rz = rotation
    cy, sy = math.cos(rx), math.sin(rx)
    y, z = y * cy - z * sy, y * sy + z * cy
    cx, sx = math.cos(ry), math.sin(ry)
    x, z = x * cx + z * sx, -x * sx + z * cx
    cz, sz = math.cos(rz), math.sin(rz)
    x, y = x * cz - y * sz, x * sz + y * cz
    return x, y, z

def hero_pose(t, segment_progress):
    """Deterministic takeoff/air/landing gait; returns visible limb and torso rotations."""
    phase = 2.0 * math.pi * segment_progress
    stride = math.sin(phase)
    airtime = math.sin(math.pi * max(0.0, min(1.0, segment_progress)))
    landing = max(0.0, 1.0 - abs(segment_progress - 0.88) / 0.12)
    return {
        "arm_left": (-0.42 + airtime * 0.92 + stride * 0.34, 0.0, 0.18 + airtime * 0.20),
        "arm_right": (-0.42 + airtime * 0.92 - stride * 0.34, 0.0, -0.18 - airtime * 0.20),
        "leg_left": (stride * 0.78 + landing * 0.30, 0.0, 0.0),
        "leg_right": (-stride * 0.78 + landing * 0.30, 0.0, 0.0),
        "torso": (0.10 + airtime * 0.18 - landing * 0.22, 0.0, stride * 0.055),
        "head": (-airtime * 0.07, 0.0, -stride * 0.035),
    }

def box_faces(center,size,color,cam,target,rotation=(0.0,0.0,0.0)):
    x,y,z=center; sx,sy,sz=[v/2 for v in size]
    local=[_rotate_offset((dx*sx,dy*sy,dz*sz),rotation) for dx,dy,dz in
         [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    pts=[(x+v[0],y+v[1],z+v[2]) for v in local]
    faces=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)]
    shade=[.55,.8,.68,1.0,.48,.72]
    out=[]
    for j,ids in enumerate(faces):
        pp=[project(pts[i],cam,target) for i in ids]
        if all(pp):
            poly=[(p[0],p[1]) for p in pp]
            dep=sum(p[2] for p in pp)/4
            c=tuple(max(0,min(255,int(v*shade[j]))) for v in color)
            out.append((dep,poly,c))
    return out
def draw_frame(t):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    # subtle star field
    for i in range(55):
        x=(i*97+23)%W; y=(i*173+int(t*5))%H
        d.ellipse((x,y,x+2,y+2),fill=(65,83,145))
    # scripted route: 6 clear jumps
    seg=min(int(t/3.15),5); u=min(1,(t-seg*3.15)/3.15)
    pts=[(0,1.0,0),(2.8,1.2,-1.5),(5.6,1.5,-3),(8.4,1.8,-1.5),(11.2,1.5,0),(14,1.3,-1.5),(16.8,1.3,-3)]
    a,b=pts[seg],pts[seg+1]
    hx=a[0]+(b[0]-a[0])*u; hz=a[2]+(b[2]-a[2])*u
    hy=a[1]+(b[1]-a[1])*u+math.sin(u*math.pi)*1.75
    cam=(hx-3.3,hy+2.7,hz+4.6); target=(hx,hy+0.82,hz)
    items=[]
    # lava basin
    items += box_faces((8,-1.05,-1.5),(24,.28,3.8),(255,65,18),cam,target)
    # floating course platforms
    for i,p in enumerate(pts):
        col=[(30,190,255),(135,70,255),(255,45,55),(30,190,255),(135,70,255),(40,230,145),(255,195,35)][i]
        items += box_faces((p[0],p[1]-.55,p[2]),(2.15,.38,2.15),col,cam,target)
    # finish gate on final platform
    fx,fy,fz=pts[-1]
    for c,s in [((fx-1.15,fy+.9,fz),(.18,2.2,.18)),((fx+1.15,fy+.9,fz),(.18,2.2,.18)),((fx,fy+2,fz),(2.45,.18,.18))]:
        items += box_faces(c,s,CYAN,cam,target)
    for dep,poly,col in sorted(items,key=lambda x:x[0],reverse=True):
        d.polygon(poly,fill=col)
        d.line(poly+[poly[0]],fill=tuple(min(255,v+35) for v in col),width=2)
    # Blocky hero with an explicit six-phase jump gait. The torso, head, arms,
    # and legs rotate independently so motion is visible in the silhouette,
    # not merely implied by camera tracking or changing background geometry.
    hero=[]
    pose=hero_pose(t,u)
    hero += box_faces((hx,hy+.52,hz),(1.42,1.62,.88),(35,105,255),cam,target,pose["torso"])
    hero += box_faces((hx,hy+1.42,hz),(1.18,1.18,1.02),(255,190,135),cam,target,pose["head"])
    hero += box_faces((hx,hy+1.88,hz),(1.22,.30,1.08),(30,24,55),cam,target)
    hero += box_faces((hx-.64,hy+.48,hz),(.48,1.32,.5),(255,190,135),cam,target,pose["arm_left"])
    hero += box_faces((hx+.64,hy+.48,hz),(.48,1.32,.5),(255,190,135),cam,target,pose["arm_right"])
    hero += box_faces((hx-.25,hy-.42,hz),(.54,1.28,.56),(20,35,80),cam,target,pose["leg_left"])
    hero += box_faces((hx+.25,hy-.42,hz),(.54,1.28,.56),(20,35,80),cam,target,pose["leg_right"])
    for dep,poly,col in sorted(hero,key=lambda x:x[0],reverse=True):
        d.polygon(poly,fill=col); d.line(poly+[poly[0]],fill=(20,25,55),width=1)
    beat=next((q for q in BEATS if q[0]<=t<q[1]),BEATS[-1])
    # branding + cinematic HUD
    d.rounded_rectangle((18,18,W-18,58),radius=12,fill=(12,20,52),outline=CYAN,width=2)
    d.text((W//2,38),"ROBLOX CHALLENGE PH",font=FS,fill=CYAN,anchor="mm")
    d.text((W//2,83),beat[2],font=FT,fill=WHITE,anchor="mm",stroke_width=2,stroke_fill=(8,10,30))
    # caption panel
    d.rounded_rectangle((20, H-166, W-20,H-28),radius=18,fill=(7,10,28),outline=(80,100,190),width=2)
    words=beat[3].split(); lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if d.textbbox((0,0),test,font=FC)[2] > W-70:
            lines.append(line); line=word
        else: line=test
    if line: lines.append(line)
    yy=H-140
    for line in lines[:3]:
        d.text((W//2,yy),line,font=FC,fill=WHITE,anchor="mm",stroke_width=1,stroke_fill=(0,0,0)); yy+=29
    d.text((W//2,H-48),"PLAY  •  JUMP  •  WIN",font=FS,fill=CYAN,anchor="mm")
    return im
def make_audio(td):
    voices=[]
    for i,b in enumerate(BEATS):
        p=td/f"v{i}.mp3"
        subprocess.run([sys.executable,"-m","edge_tts","--voice","en-US-AriaNeural","--rate","-6%","--text",b[3],"--write-media",str(p)],check=True)
        voices.append(p)
    # original soft electronic pulse + synthesized jump chimes
    wavp=td/"bgm.wav"; rate=22050
    with wave.open(str(wavp),"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        data=bytearray()
        for n in range(rate*DURATION):
            sec=n/rate; freq=(110,146.83,164.81,220)[int(sec//2)%4]
            val=int(850*(math.sin(2*math.pi*freq*sec)+.25*math.sin(2*math.pi*freq*2*sec)))
            data.extend(struct.pack("<h",max(-32767,min(32767,val))))
            if len(data)>=8192: wf.writeframesraw(data); data.clear()
        if data: wf.writeframesraw(data)
    # Short original jump chimes, synchronized to each platform leap.
    sfxp=td/"jump_sfx.wav"
    with wave.open(str(sfxp),"wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        samples=bytearray()
        jumps=[3.15*i for i in range(1,7)]
        for n in range(rate*DURATION):
            sec=n/rate; val=0
            for jt in jumps:
                age=sec-jt
                if 0 <= age < .32:
                    env=math.exp(-age*13)
                    val += int(4200*env*math.sin(2*math.pi*(880-500*age)*age))
            samples.extend(struct.pack("<h",max(-32767,min(32767,val))))
            if len(samples)>=8192: wf.writeframesraw(samples); samples.clear()
        if samples: wf.writeframesraw(samples)
    cmd=["ffmpeg","-y"]
    for p in voices: cmd+=["-i",str(p)]
    cmd+=["-i",str(wavp),"-i",str(sfxp)]
    fs=[]; labs=[]
    for i,b in enumerate(BEATS):
        delay=int(b[0]*1000); fs.append(f"[{i}:a]adelay={delay}|{delay},volume=1.0[v{i}]"); labs.append(f"[v{i}]")
    fs.append(f"[{len(voices)}:a]volume=0.13[m]")
    fs.append(f"[{len(voices)+1}:a]volume=0.48[s]")
    fs.append("".join(labs)+"[m][s]amix=inputs=7:duration=longest:normalize=0,alimiter=limit=0.92[a]")
    mixed=td/"mix.wav"
    cmd+=["-filter_complex",";".join(fs),"-map","[a]","-t",str(DURATION),str(mixed)]
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return mixed
def main():
    for p in FR.glob("frame-*.jpg"): p.unlink()
    for n in range(FPS*DURATION):
        draw_frame(n/FPS).save(FR/f"frame-{n:05d}.jpg",quality=88)
    with tempfile.TemporaryDirectory(prefix="obby3d-audio-") as tmp:
        audio=make_audio(Path(tmp))
        target=OUT/"ROBLOX_CHALLENGE_PH_3D_FINAL.mp4"
        subprocess.run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(FR/"frame-%05d.jpg"),"-i",str(audio),
          "-map","0:v:0","-map","1:a:0","-t",str(DURATION),"-vf","scale=720:1280:flags=lanczos",
          "-c:v","libx264","-preset","ultrafast","-crf","23","-pix_fmt","yuv420p",
          "-c:a","aac","-b:a","128k","-movflags","+faststart",str(target)],check=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","default=noprint_wrappers=1",str(target)],capture_output=True,text=True,check=True)
    print("3D-STYLE FINAL RENDER CREATED:",target)
    print(probe.stdout.strip())
    print("720x1280 vertical | 18 FPS | 24 seconds | female English neural narration | burned-in captions | original generated BGM")
if __name__=="__main__": main()
