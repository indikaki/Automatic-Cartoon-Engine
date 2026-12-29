import argparse, math, random, subprocess, wave, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MODES = ['Marble Race','Spin Zone','Ball Survival','Gravity Escape','Colour Wars','Maze Challenge','Tower Break','Black Hole']
COLORS = ['#ff526b','#36caff','#ffcf45','#54ed9b','#bd82ff','#ff913c']
NAMES = ['RED','BLUE','GOLD','GREEN','PURPLE','ORANGE']
W,H,FPS = 540,960,60
def render(mode,seed,out):
    rng=random.Random(seed)
    out.mkdir(parents=True,exist_ok=True)
    fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    fonts={s:ImageFont.truetype(fontpath,s) for s in (14,18,24,32,42)}
    def label(d,x,y,t,s=24,c='white'):
        d.text((x,y),t,font=fonts[s],fill=c,anchor='mm')
    p=np.array([[80+i*70,220+rng.random()*40] for i in range(6)],float)
    v=np.array([[rng.uniform(-100,100),rng.uniform(20,100)] for _ in p])
    score=np.zeros(6); active=np.ones(6,dtype=bool)
    trail=[]; hits=[]; frames=24*FPS
    bg=Image.new('RGB',(W,H),'#091426'); b=ImageDraw.Draw(bg)
    for x in range(0,W,30): b.line((x,140,x,780),fill='#14253a')
    for y in range(140,780,30): b.line((35,y,505,y),fill='#14253a')
    blocks=[(85+70*(j%6),410+55*(j//6)) for j in range(18)]
    winner=None
    with tempfile.TemporaryDirectory() as tmp:
        raw=Path(tmp)/'silent.mp4'; wav=Path(tmp)/'sound.wav'
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','540x960','-r','60','-i','-','-vf','scale=1080:1920:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',str(raw)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for k in range(frames):
            t=k/FPS; im=bg.copy(); d=ImageDraw.Draw(im)
            d.rounded_rectangle((35,145,505,780),18,outline='#355878',width=3)
            label(d,270,64,'GRAVITY CLASH',32,'#62f5dc')
            label(d,270,108,mode.upper(),24)
            center=np.array([270.,465.])
            if 2<=t<21:
                for i in range(6):
                    if not active[i]: continue
                    if mode in ('Black Hole','Gravity Escape'):
                        delta=center-p[i]; dist=max(30,np.linalg.norm(delta))
                        v[i]+=delta/dist*(100 if mode=='Black Hole' else -70)/FPS
                    else: v[i,1]+= (95 if mode in ('Marble Race','Maze Challenge','Tower Break') else 35)/FPS
                    v[i]*=.999
                    p[i]+=v[i]/FPS
                    for axis,lo,hi in [(0,53,487),(1,165,762)]:
                        if p[i,axis]<lo or p[i,axis]>hi:
                            p[i,axis]=np.clip(p[i,axis],lo,hi);v[i,axis]*=-.92
                            if axis==1 and p[i,axis]>=hi:
                                score[i]+=1;v[i,1]-=rng.uniform(110,230)
                            if len(hits)<600:hits.append(t)
                    if mode=='Black Hole' and np.linalg.norm(p[i]-center)<38: active[i]=False;score[i]=t
                    if mode=='Gravity Escape' and np.linalg.norm(p[i]-center)>275:score[i]+=1/FPS
                    if mode=='Ball Survival' and t>5 and np.linalg.norm(p[i]-center)>max(65,290-(t-5)*12):active[i]=False;score[i]=t
                    if mode=='Tower Break':
                        for block in blocks[:]:
                            if np.linalg.norm(p[i]-block)<32:blocks.remove(block);score[i]+=1;v[i,1]*=-1;break
                    if mode in ('Spin Zone','Maze Challenge','Marble Race'):
                        for j in range(3):
                            cx=270+110*math.sin(j*2+t*(1 if mode=='Spin Zone' else 0));cy=340+j*125
                            delta=p[i]-[cx,cy];dist=np.linalg.norm(delta)
                            if 0<dist<44:
                                n=delta/dist;p[i]=[cx,cy]+n*44
                                if np.dot(v[i],n)<0:v[i]-=2*np.dot(v[i],n)*n
                    for j in range(i):
                        if not active[j]:continue
                        delta=p[i]-p[j];dist=np.linalg.norm(delta)
                        if 0<dist<36:
                            n=delta/dist;p[i]+=n*(36-dist)/2;p[j]-=n*(36-dist)/2
                            rel=np.dot(v[i]-v[j],n)
                            if rel<0:
                                v[i]-=rel*n;v[j]+=rel*n
                                if mode=='Colour Wars':score[i if np.linalg.norm(v[i])>np.linalg.norm(v[j]) else j]+=1
                if mode in ('Ball Survival','Black Hole'):score[active]=t
            if mode in ('Black Hole','Gravity Escape','Ball Survival'):
                radius=38 if mode=='Black Hole' else (max(65,290-max(0,t-5)*12) if mode=='Ball Survival' else 120)
                d.ellipse((270-radius,465-radius,270+radius,465+radius),outline='#8d63ff',width=4)
            if mode in ('Spin Zone','Maze Challenge','Marble Race'):
                for j in range(3):
                    x=270+110*math.sin(j*2+t*(1 if mode=='Spin Zone' else 0));y=340+j*125
                    d.ellipse((x-26,y-26,x+26,y+26),fill='#284b69',outline='#62f5dc',width=3)
            if mode=='Tower Break':
                for x,y in blocks:d.rounded_rectangle((x-25,y-20,x+25,y+20),5,fill='#536e96',outline='white')
            trail.append(p.copy());trail=trail[-8:]
            for i,(x,y) in enumerate(p):
                if not active[i]:continue
                for j,q in enumerate(trail[:-1]):
                    a,b=q[i];r=3+j;d.ellipse((a-r,b-r,a+r,b+r),fill=COLORS[i])
                d.ellipse((x-18,y-18,x+18,y+18),fill=COLORS[i],outline='white',width=2)
                d.ellipse((x-10,y-12,x-3,y-5),fill='white')
            if t<2:label(d,270,410,'PICK YOUR WINNER',32)
            if t>=21:
                if winner is None:winner=int(np.argmax(score+np.linalg.norm(v,axis=1)*.000001))
                d.rounded_rectangle((55,340,485,570),24,fill='#101d32',outline=COLORS[winner],width=4)
                label(d,270,390,'WINNER',32);label(d,270,455,NAMES[winner],42,COLORS[winner]);label(d,270,520,'Follow for the next clash!',18)
            for i in range(6):
                label(d,80+(i%3)*155,805+(i//3)*24,NAMES[i]+' '+str(int(score[i])),14,COLORS[i])
            cta=['COMMENT YOUR PICK','LIKE IF YOU GUESSED IT','SHARE WITH A FRIEND','FOLLOW @gravityclash'][min(3,int(t//6))]
            label(d,270,875,cta,18,'#62f5dc');label(d,270,910,'@gravityclash',18)
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('render failed')
        sr=48000;audio=np.zeros(24*sr)
        for t in [0,.7,1.4,2,21,21.3,21.6]+hits:
            start=int(t*sr);n=min(4800,len(audio)-start);u=np.arange(n)/sr
            audio[start:start+n]+=.13*np.sin(2*np.pi*(440*u+300*u*u))*np.exp(-40*u)
        with wave.open(str(wav),'wb') as f:
            f.setparams((1,2,sr,0,'NONE',''));f.writeframes((np.tanh(audio)*30000).astype('<i2').tobytes())
        name=mode.lower().replace(' ','-')+'-'+str(seed)
        target=out/(name+'.mp4')
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(raw),'-i',str(wav),'-c:v','copy','-c:a','aac','-movflags','+faststart','-shortest',str(target)],check=True)
        (out/(name+'.txt')).write_text(f'{mode}: did you pick the winner? Follow @gravityclash for the next challenge! #GravityClash #Physics #MarbleRace #Gaming #Challenge\nhttps://www.tiktok.com/@gravityclash\n')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,required=True);ap.add_argument('--count',type=int,default=3);ap.add_argument('--out',type=Path,default=Path('output'));args=ap.parse_args()
    for i,mode in enumerate(random.Random(args.seed).sample(MODES,args.count)):render(mode,args.seed+i,args.out)
