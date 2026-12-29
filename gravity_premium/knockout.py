import os,random,sys,subprocess,wave
from math import *
from cmath import rect,phase
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
seed=int(os.getenv('GAME_SEED','42'))
names='RED BLUE GOLD GREEN PURPLE PINK'.split()
colors='#ff334d #339aff #ffd22c #42ff91 #ae73ff #ff55ac'.split()
def angle(t):return t*1.55+.037*t*t
def simulate(s):
 rng=random.Random(s)
 p={i:rect(235,i*pi/3) for i in range(6)}
 v=[rect(rng.uniform(420,590),rng.random()*tau) for i in p]
 data=[];out=[];hits=[]
 for k in range(240*19):
  t=k/240
  if k%2==0:data.append(p.copy())
  for i in list(p):
   p[i]+=v[i]/240
   for j in list(p):
    if j>=i:continue
    d=p[i]-p[j]
    if 0<abs(d)<108:
     n=d/abs(d);u=((v[i]-v[j])*n.conjugate()).real
     p[i]+=n*(108-abs(d))/2;p[j]-=n*(108-abs(d))/2
     if u<0:
      v[i]-=u*n;v[j]+=u*n;hits.append((t,p[i]-54*n,0))
   if abs(p[i])>=392:
    n=p[i]/abs(p[i]);p[i]=392*n
    if cos(phase(n)-angle(t))>cos(.55):
     out.append((t,i,p.pop(i)))
     if len(p)==1:return data,out,hits,next(iter(p))
    else:
     v[i]-=2*max(0,(v[i]*n.conjugate()).real)*n;hits.append((t,440*n,1))
   if i in p:v[i]*=min(740,max(365,abs(v[i])))/max(.01,abs(v[i]))
for s in range(seed,seed+2000):
 result=simulate(s)
 if result:
  data,out,hits,w=result
  times=[x[0] for x in out]
  if 13.8<times[-1]<16 and times[0]>1 and max(np.diff(times))<5 and min(np.diff(times))>.95 and times[-1]-times[-2]>2:break
else:raise ValueError('no balanced match')
print(s,times,w,flush=True)
end=times[-1];replay=end+1.8;finish=replay+2.6
N=round((finish+2.4)*60)
font='marble_gp/BarlowCondensed_700Bold_Italic.ttf'
if not os.path.isfile(font):font='/usr/share/fonts/truetype/artifacts/barlow-condensed/BarlowCondensed_700Bold_Italic.ttf'
@lru_cache(None)
def face(n):return ImageFont.truetype(font,n)
def label(x,y,msg,n,c='white'):
 d.text((x,y),msg,c,face(n),anchor='mm',stroke_width=2,stroke_fill='#060b19')
def box(x,y,r):return x-r,y-r,x+r,y+r
def xy(z):return round(520+z.real),round(890+z.imag)
def paste(im,obj,x,y):im.paste(obj,(x-obj.width//2,y-obj.height//2),obj)
bg=Image.new('RGB',(1080,1920),'#060a18')
d=ImageDraw.Draw(bg)
for r in range(970,0,-4):
 a=1-r/970;d.ellipse(box(520,890,r),(6+int(17*a),10+int(53*a),24+int(87*a)))
for i in range(550):
 rng=random.Random(i);x=rng.randrange(1080);y=rng.randrange(1920);d.ellipse(box(x,y,rng.choice([1,2,3])),rng.choice(['#325178','#263359','#40748c']))
paste(bg,Image.open('arena.png').convert('RGBA').resize((1040,1040),1),520,890)
for r in range(90,440,90):d.ellipse(box(520,890,r),outline='#233b53',width=2)
for i in range(24):d.line([xy(rect(55,i*pi/12)),xy(rect(432,i*pi/12))],'#233b53',2)
mint='#63fff0';red='#ff3756'
label(520,134,'G R A V I T Y    /    C L A S H',37,mint)
balls=[Image.open('orb%d.png'%i).convert('RGBA') for i in range(6)]
icons=[b.resize((108,108),1) for b in balls]
shadow=Image.new('RGBA',(176,176));ImageDraw.Draw(shadow).ellipse(box(88,88,53),(0,0,8,235));shadow=shadow.filter(ImageFilter.GaussianBlur(10))
def frame(k):
 global d
 t=k/60;rep=replay<=t<finish;done=t>=finish
 u=min(end,max(0,t-1.25)) if not rep else min(end,end-1+.45*(t-replay))
 idx=min(len(data)-1,int(u*120));p=data[idx]
 live=[i for i in p if not any(a<=u and j==i for a,j,z in out)]
 im=bg.copy();d=ImageDraw.Draw(im)
 a=angle(u);b=degrees(a)
 for width,c in [(40,'#62162f'),(26,red),(7,'#ffdad0')]:d.arc(box(520,890,446),b-31.5,b+31.5,c,width)
 for h in [-.55,.55]:d.ellipse(box(*xy(rect(436,a+h)),13),'white')
 label(520,882,str(len(live)),155,'#304963')
 for i in live:
  for j in range(min(idx,24),0,-2):
   x,y=xy(data[idx-j][i]);d.ellipse(box(x,y,25-j),colors[i])
 for i in live:
  x,y=xy(p[i]);paste(im,shadow,x+6,y+14);paste(im,icons[i],x,y)
 for h,z,kind in hits:
  age=u-h
  if 0<age<.18:d.ellipse(box(*xy(z),6+age*210),outline=mint,width=max(1,int(6-age*30)))
 title='PICK YOUR COLOR' if t<1.25 else 'FINAL DUEL' if len(live)==2 else 'LAST BALL STANDING'
 sub='TOUCH THE RED ARC AND YOU\'RE OUT'
 for h,i,z in out:
  age=u-h
  if 0<=age<.9:
   title=names[i]+' IS OUT'
   for j in range(40):
    pt=z+rect((85+j%6*55)*age,j*2.4)
    d.ellipse(box(*xy(pt),max(1,9-10*age)),colors[i] if j%3 else 'white')
 if rep:title='FINAL HIT';sub='REPLAY    /    0.45×'
 if done:
  title=names[w]+' WINS';sub='DID YOU CALL IT?'
  d.ellipse(box(520,890,410),'#071329',colors[w],7)
  for j in range(130):
   pt=rect((j*43+240*(t-finish))%415,j*2.4)
   d.line([xy(pt),xy(pt+rect(17,j))],colors[j%6],6)
  size=int(310+40*sin((t-finish)*4))
  paste(im,balls[w].resize((size,size),1),520,860)
  label(520,1110,'CHAMPION',78,colors[w])
 label(520,235,title,99 if len(title)<16 else 85,colors[w] if done else 'white')
 label(520,326,sub,47,red if not (rep or done) else mint)
 for i in range(6):
  x=145+i*145
  d.rounded_rectangle((x-63,1433,x+63,1498),15,'#0a1222',colors[i] if i in live else '#29354b',3)
  label(x,1464,names[i] if i in live else '×',37,colors[i] if i in live else '#61718a')
 msg='COMMENT YOUR PICK' if t<4 else 'LIKE   /   SAVE   /   SHARE' if t<8 else '+  Follow @gravityclash'
 label(520,1563+int(4*sin(t*5)),msg,46,mint)
 return im
if 'test' in sys.argv:
 sheet=Image.new('RGB',(1080,480))
 for i,t in enumerate([0,6,replay+.5,finish+1]):sheet.paste(frame(round(t*60)).resize((270,480)),(270*i,0))
 sheet.save('test.jpg');quit()
sr=48000;audio=np.zeros(N*800);rng=np.random.default_rng(seed)
def fx(t,f,l=.15,g=.25,noise=.08):
 x=int(sr*t);v=np.arange(int(sr*l))/sr
 audio[x:x+len(v)]+=g*np.exp(-5*v/l)*(np.sin(tau*f*v*(1-.46*v/l))+noise*rng.normal(size=len(v)))*np.minimum(1,v*2000)
for t in [0,.41,.82,1.25]:fx(t,840 if t<1 else 1300,.26,.36)
for h,z,j in hits:
 fx(h+1.25,410 if j else 920)
 if end-1<h<end:fx(replay+(h-end+1)/.45,240,.32)
for t in [h+1.25 for h,i,z in out]+[replay,replay+1/.45,finish]:
 fx(t,112,.7,.68,.46);fx(t,700,.32,.22,.66)
for j in range(95):fx(finish+rng.random()*1.95,1800,.09,.05,2)
with wave.open('fx.wav','wb') as f:
 f.setparams((1,2,sr,0,'NONE',''));f.writeframes((np.tanh(audio)*30000).astype('<i2').tobytes())
proc=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 60 -i - -i fx.wav -c:v libx264 -threads 5 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -movflags +faststart Gravity-Clash.mp4'.split(),stdin=subprocess.PIPE)
for k in range(N):proc.stdin.write(frame(k).tobytes())
proc.stdin.close()
assert proc.wait()==0
