"""Marble Music-style Beat Bounce mode.

A deterministic, seed-driven marble course. Each jump follows a ballistic arc
under gravity and lands on a tilted floating pad. Pad strikes trigger tuned
mallet notes and soft impact bass. No external music or copied melodies.
"""
from bisect import bisect_right
import math
import os
import random
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT = 540, 960
FPS = 60
DURATION = 36.0
BALL_R = 19
GRAVITY = 1500.0
SR = 48000
SCALE = (392.00, 440.00, 493.88, 587.33, 659.25, 783.99, 880.00, 987.77)
ACCENTS = ((255, 183, 72), (255, 79, 113), (74, 159, 255),
           (181, 104, 255), (105, 238, 198), (246, 225, 172))


def _course(seed):
    rng = random.Random(int(seed))
    pads = []
    x, y = WIDTH * 0.52, 435.0
    for i in range(45):
        if i:
            x = max(65.0, min(WIDTH - 65.0, x + rng.uniform(-142, 142)))
            y += rng.uniform(108, 132)
        angle = math.radians(rng.uniform(-17, 17))
        pads.append({
            "x": x, "y": y, "w": rng.uniform(63, 84),
            "h": rng.uniform(24, 32), "angle": angle,
            "accent": rng.randrange(len(ACCENTS)),
            "note": rng.randrange(len(SCALE)),
            "phase": rng.random() * math.tau,
        })

    contacts = []
    for pad in pads:
        nx, ny = -math.sin(pad["angle"]), math.cos(pad["angle"])
        contacts.append((pad["x"] - nx * (BALL_R + 1),
                         pad["y"] - ny * (BALL_R + 1)))

    starts = [(WIDTH * 0.51, 267.0)] + contacts[:-1]
    targets = contacts
    raw_times = [0.92] + [rng.uniform(0.76, 0.91) for _ in range(len(pads)-1)]
    factor = DURATION / sum(raw_times)
    times = [v * factor for v in raw_times]
    segments, cumulative = [], [0.0]
    for p0, p1, flight in zip(starts, targets, times):
        dx, dy = p1[0]-p0[0], p1[1]-p0[1]
        vx = dx / flight
        vy = (dy - 0.5 * GRAVITY * flight * flight) / flight
        # A valid landing must be descending at the pad.
        if vy + GRAVITY * flight <= 0:
            raise ValueError("Generated an unreachable pad")
        segments.append((p0[0], p0[1], vx, vy, flight))
        cumulative.append(cumulative[-1] + flight)

    # Decorative pads sit away from the ball's actual route.
    decor = []
    for i, pad in enumerate(pads[1:-1]):
        if i % 2 == 0:
            side = -1 if i % 4 == 0 else 1
            dx = side * rng.uniform(105, 205)
            px = max(35, min(WIDTH-35, pad["x"] + dx))
            py = pad["y"] + rng.uniform(-58, 62)
            decor.append({
                "x": px, "y": py, "w": rng.uniform(52, 72),
                "h": rng.uniform(21, 29), "angle": math.radians(rng.uniform(-24,24)),
                "accent": rng.randrange(len(ACCENTS)), "note": rng.randrange(len(SCALE)),
                "phase": rng.random()*math.tau, "decor": True,
            })
    return pads, decor, segments, cumulative


def validate_seed(seed):
    pads, decor, segments, cumulative = _course(seed)
    assert len(pads) == 45 and len(segments) == 45
    assert abs(cumulative[-1] - DURATION) < 1e-6
    assert len(decor) >= 15
    for p0x, p0y, vx, vy, flight in segments:
        assert flight > 0.65
        assert vy + GRAVITY * flight > 0
    # Every simulated ballistic arc reaches its intended next pad contact.
    for i, (p0x, p0y, vx, vy, flight) in enumerate(segments):
        px = p0x + vx * flight
        py = p0y + vy * flight + 0.5 * GRAVITY * flight * flight
        nx, ny = pads[i]["x"] + math.sin(pads[i]["angle"])*(BALL_R+1), pads[i]["y"] - math.cos(pads[i]["angle"])*(BALL_R+1)
        assert math.hypot(px-nx, py-ny) < 1e-5
    return True


def _marble_sprite():
    r = 30
    yy, xx = np.mgrid[-r:r+1, -r:r+1].astype(np.float32)
    nx, ny = xx/r, yy/r
    rr = np.sqrt(nx*nx + ny*ny)
    mask = rr <= 1
    nz = np.sqrt(np.clip(1 - nx*nx - ny*ny, 0, 1))
    hue = (np.arctan2(ny, nx)/(2*math.pi) + 0.58) % 1.0
    h6 = hue * 6
    c = np.ones_like(h6) * 0.92
    x = c * (1 - np.abs((h6 % 2) - 1))
    z = np.zeros_like(c)
    m = np.ones_like(c) - c
    choices = np.stack([
        np.stack((c,x,z),-1), np.stack((x,c,z),-1),
        np.stack((z,c,x),-1), np.stack((z,x,c),-1),
        np.stack((x,z,c),-1), np.stack((c,z,x),-1)], axis=0)
    idx = np.floor(h6).astype(np.int32) % 6
    rgb = choices[idx, np.indices(idx.shape)[0], np.indices(idx.shape)[1]]
    rgb = (rgb + m[...,None]) * (0.34 + 0.66*nz[...,None])
    rim = np.clip((rr-0.72)/0.28,0,1)
    rgb = rgb*(1-0.22*rim[...,None]) + np.array([0.62,0.78,1.0])*(0.22*rim[...,None])
    arr = np.zeros((2*r+1,2*r+1,4),dtype=np.uint8)
    arr[:,:,:3] = np.uint8(np.clip(rgb*255,0,255))
    arr[:,:,3] = (mask*255).astype(np.uint8)
    sphere = Image.fromarray(arr,"RGBA")
    d = ImageDraw.Draw(sphere,"RGBA")
    d.ellipse((9,7,23,19),fill=(255,255,255,235))
    d.ellipse((10,7,15,12),fill=(255,255,255,255))
    d.arc((2,2,2*r-2,2*r-2),205,322,fill=(255,255,255,210),width=2)
    return sphere


def _draw_pad(draw, pad, sx, sy, impact=0.0):
    w, h, angle = pad["w"], pad["h"], pad["angle"]
    c, s = math.cos(angle), math.sin(angle)
    corners = [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    top = [(sx+dx*c-dy*s, sy+dx*s+dy*c) for dx,dy in corners]
    side = [(x+4,y+12) for x,y in top]
    accent = ACCENTS[pad["accent"]]
    # Solid dark slab with visible side wall and a recessed top face.
    draw.polygon(side,fill=(1,2,7,255))
    draw.polygon(top,fill=(7,9,16,255),outline=(74,82,101,235))
    inset = [ (sx+(dx*.84)*c-(dy*.72)*s,
               sy+(dx*.84)*s+(dy*.72)*c) for dx,dy in corners ]
    draw.polygon(inset,fill=(15,18,28,255),outline=(31,38,53,255))
    draw.line((top[0],top[1]),fill=(165,174,191,185),width=2)
    draw.line((top[3],top[2]),fill=(2,3,8,255),width=2)
    # Short coloured contact strip, tiny metal studs and two underside pegs.
    a0=(sx-w*.18*c-h*.25*s,sy-w*.18*s+h*.25*c)
    a1=(sx+w*.18*c-h*.25*s,sy+w*.18*s+h*.25*c)
    draw.line((a0,a1),fill=tuple(accent)+(150,),width=2)
    for dx in (-w*.31,w*.31):
        px,py=sx+dx*c,sy+dx*s
        draw.ellipse((px-2.2,py-2.2,px+2.2,py+2.2),fill=(202,210,224,245))
        draw.line((px,py+h*.42,px-2,py+h*.42+14),fill=(2,3,8,255),width=4)
        draw.ellipse((px-3,py+h*.42+12,px+2,py+h*.42+17),fill=(54,61,77,255))
    if impact > 0.04:
        k=min(1.0,impact)
        draw.ellipse((sx-24*k,sy-16*k,sx+24*k,sy+16*k),
                     fill=tuple(accent)+(int(42*k),),
                     outline=tuple(accent)+(int(205*k),),width=3)


def _make_audio(seed, pads, cumulative, path):
    rng = np.random.default_rng(int(seed) ^ 0xB0A7CE)
    count = int(SR*DURATION)
    mix = np.zeros((count,2),dtype=np.float32)

    def put(t, signal, pan=0.0, gain=1.0):
        start=max(0,int(t*SR))
        if start>=count:return
        sig=np.asarray(signal,dtype=np.float32)
        end=min(count,start+len(sig))
        sig=sig[:end-start]
        mix[start:end,0]+=sig*math.sqrt((1-pan)*0.5)*gain
        mix[start:end,1]+=sig*math.sqrt((1+pan)*0.5)*gain

    def hit_tone(freq, length=0.31, amp=0.14):
        n=int(SR*length); t=np.arange(n,dtype=np.float32)/SR
        env=(1-np.exp(-t/0.002))*np.exp(-t/0.19)
        return amp*(np.sin(2*math.pi*freq*t)+0.25*np.sin(4*math.pi*freq*t)+
                    0.08*np.sin(6*math.pi*freq*t))*env

    def thud(length=0.18):
        n=int(SR*length); t=np.arange(n,dtype=np.float32)/SR
        f=74-22*t/length
        phase=2*math.pi*np.cumsum(f)/SR
        return 0.16*(np.sin(phase)+0.12*np.sin(2*phase))*np.exp(-t/0.065)

    # A fresh, seed-specific note sequence: each physical landing makes its own note.
    for i, when in enumerate(cumulative[1:]):
        pad=pads[i]
        freq=SCALE[pad["note"]]
        pan=max(-0.65,min(0.65,(pad["x"]-WIDTH/2)/(WIDTH/2)*0.55))
        put(when,hit_tone(freq),pan,1.0)
        put(when,thud(),0,0.85)
        if i%4==3:
            put(when+0.045,hit_tone(freq*2,0.17,0.045),-pan,0.8)

    # A restrained pulse underneath; impacts and notes stay in front.
    for beat_no in range(int(DURATION/(60/112))):
        t=beat_no*(60/112)
        n=int(SR*0.20); v=np.arange(n,dtype=np.float32)/SR
        kick=0.055*np.sin(2*math.pi*(52*v+0.7*(1-np.exp(-v/0.025))))*np.exp(-v/0.07)
        put(t,kick,0,1.0)
        if beat_no%2:
            noise=rng.normal(0,1,int(SR*0.035)).astype(np.float32)
            v2=np.arange(len(noise),dtype=np.float32)/SR
            put(t,noise*np.exp(-v2/0.012),0.25,0.012)

    mix=np.tanh(mix*1.25)
    mix*=0.88/max(float(np.max(np.abs(mix))),1e-8)
    with wave.open(str(path),"wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((mix*32767).astype("<i2").tobytes())


def render(seed):
    seed=int(seed)
    validate_seed(seed)
    rng=random.Random(seed ^ 0xBEEFBA11)
    pads, decor, segments, cumulative = _course(seed)
    output=Path("beatbounce-"+str(seed)+".mp4")
    caption=output.with_suffix(".txt")
    work=Path(".beatbounce-"+str(seed))
    work.mkdir(exist_ok=True)
    wav=work/"music.wav"
    silent=work/"silent.mp4"
    _make_audio(seed,pads,cumulative,wav)

    yy,xx=np.mgrid[0:HEIGHT,0:WIDTH]
    rad=np.sqrt(((xx-WIDTH*0.5)/(WIDTH*0.9))**2+((yy-HEIGHT*0.45)/(HEIGHT*0.8))**2)
    bg=np.zeros((HEIGHT,WIDTH,3),dtype=np.uint8)
    bg[:,:,0]=np.clip(8+10*(1-rad),0,255)
    bg[:,:,1]=np.clip(10+12*(1-rad),0,255)
    bg[:,:,2]=np.clip(28+34*(1-rad),0,255)
    background=Image.fromarray(bg,"RGB").convert("RGBA")
    marble=_marble_sprite()
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise RuntimeError("ffmpeg is required")

    cmd=[ffmpeg,"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{WIDTH}x{HEIGHT}","-r",str(FPS),"-i","-","-an",
         "-c:v","libx264","-threads","4","-preset","ultrafast","-crf","19",
         "-pix_fmt","yuv420p",str(silent)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

    # Precompute frame timing, so the ball follows gravity continuously and hits each pad.
    for frame_no in range(round(DURATION*FPS)):
        t=frame_no/FPS
        seg=min(len(segments)-1,max(0,bisect_right(cumulative,t)-1))
        local=max(0.0,min(segments[seg][4],t-cumulative[seg]))
        x0,y0,vx,vy,flight=segments[seg]
        wx=x0+vx*local
        wy=y0+vy*local+0.5*GRAVITY*local*local
        camera_y=wy-HEIGHT*0.43
        camera_x=(wx-WIDTH*0.5)*0.14
        sx=wx-camera_x
        sy=wy-camera_y

        frame=background.copy()
        # Coloured spotlights bloom behind the randomly scattered floating pads.
        glow=Image.new("RGBA",(WIDTH,HEIGHT),(0,0,0,0))
        gd=ImageDraw.Draw(glow)
        visible=[]
        for pad in pads+decor:
            px=pad["x"]-camera_x
            py=pad["y"]-camera_y
            if -90<px<WIDTH+90 and -90<py<HEIGHT+90:
                visible.append((pad,px,py))
                col=ACCENTS[pad["accent"]]
                gd.ellipse((px-75,py-86,px+75,py+86),fill=tuple(col)+(30,))
        frame=Image.alpha_composite(frame,glow.filter(ImageFilter.GaussianBlur(48)))
        d=ImageDraw.Draw(frame,"RGBA")

        # Sparse floating dust, no UI, captions, title, logo or watermark.
        for j in range(16):
            px=(j*113+frame_no*(0.20+(j%3)*0.07))%WIDTH
            py=(j*173+frame_no*(0.10+(j%4)*0.04))%HEIGHT
            d.ellipse((px,py,px+1.8,py+1.8),fill=(157,181,220,72))

        # The opening has the short twin orange launch rail seen in the supplied clip.
        if t<2.0:
            rail_y=310-camera_y
            if -50<rail_y<HEIGHT+50:
                points=[]
                for q in range(41):
                    u=q/40
                    rx=145+u*255
                    ry=rail_y-34*math.sin(math.pi*u)+22*u
                    points.append((rx,ry))
                d.line(points,fill=(105,44,21,255),width=8)
                d.line([(x,y-4) for x,y in points],fill=(244,117,49,255),width=3)
                d.line([(x,y-7) for x,y in points],fill=(255,194,125,205),width=1)
                for u in (0.25,0.55,0.83):
                    q=int(u*40); rx,ry=points[q]
                    d.line((rx,ry+3,rx-5,ry+24),fill=(35,26,29,255),width=4)

        # Pads are deliberately irregular in position, angle, size and colour.
        for pad,px,py in sorted(visible,key=lambda z:z[2]):
            hit_index=seg if seg<len(pads) else len(pads)-1
            impact=0.0
            if pad is pads[hit_index]:
                impact=math.exp(-((local-flight+0.035)/0.055)**2)
            _draw_pad(d,pad,px,py,impact)

        # Ball shadow, soft spectral halo and glossy rainbow-glass sphere.
        d.ellipse((sx-17,sy+22,sx+20,sy+31),fill=(0,0,0,105))
        halo=Image.new("RGBA",(WIDTH,HEIGHT),(0,0,0,0))
        hd=ImageDraw.Draw(halo)
        hd.ellipse((sx-43,sy-43,sx+43,sy+43),fill=(93,146,255,24))
        frame=Image.alpha_composite(frame,halo.filter(ImageFilter.GaussianBlur(17)))
        marble_rot=marble.rotate((t*115)%360,resample=Image.Resampling.BICUBIC)
        frame.alpha_composite(marble_rot,(int(sx-marble_rot.width/2),int(sy-marble_rot.height/2)))

        # Tiny landing sparks, synchronized to the pad impact.
        if local>flight-0.075 and seg<len(pads):
            strength=max(0.0,1-(flight-local)/0.075)
            col=ACCENTS[pads[seg]["accent"]]
            for q in range(8):
                a=q*math.tau/8
                r1,r2=24,24+16*strength
                d.line((sx+math.cos(a)*r1,sy+math.sin(a)*r1,
                        sx+math.cos(a)*r2,sy+math.sin(a)*r2),
                       fill=tuple(col)+(int(155*strength),),width=2)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    err=proc.stderr.read().decode("utf-8","replace")
    if proc.wait()!=0:
        raise RuntimeError("Beat Bounce video render failed: "+err[-1200:])

    subprocess.run([ffmpeg,"-v","error","-y","-i",str(silent),"-i",str(wav),
                    "-vf","scale=1080:1920:flags=lanczos,format=yuv420p",
                    "-frames:v",str(round(DURATION*FPS)),
                    "-c:v","libx264","-threads","4","-preset","veryfast","-crf","18",
                    "-c:a","aac","-b:a","192k","-t",str(DURATION),
                    "-movflags","+faststart",str(output)],check=True)
    caption.write_text(
        "Beat Bounce • a fresh marble music run. Which bounce was your favourite? "
        "Follow @gravityclash for more. #GravityClash #BeatBounce #MarbleMusic #Satisfying\n",
        encoding="utf-8")
    shutil.rmtree(work,ignore_errors=True)
    print("Rendered",output,"36s 1080x1920 60fps stereo",flush=True)
