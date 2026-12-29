import os,random,sys,subprocess,wave
from math import *
from cmath import rect,phase
from functools import lru_cache
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter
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
# Lacquer finish with a curved strip light and reflected horizon.
def coat(ball,shift):
 y,x=np.mgrid[-128:128,-128:128]/127
 r=np.hypot(x,y)
 z=np.sqrt(np.maximum(0,1-r*r))
 rgb=np.asarray(ball.filter(ImageFilter.GaussianBlur(1.45)))[:,:,:3].astype(float)
 light=.39+.64*z-.32*y-.14*x-.32*np.exp(-((y-.29+.21*x*x)/.29)**2)
 rgb*=light[:,:,None]
 rim=np.exp(-((r-.95)/.033)**2)*(.38+.27*y)
 sky=np.exp(-((y+.63-.45*x*x)/.17)**2-((x+.19)/.63)**4)
 strip=np.exp(-((y+.64-.47*x*x+.13*x)/.074)**4-((x+.28-shift)/.35)**6)
 edge=np.exp(-((x-.78+.53*y*y)/.048)**2-((y+.15)/.38)**4)
 spot=np.exp(-((x+.48-shift)**2+(y+.37)**2)/.006)
 v= np.clip(rim+sky*.39+strip*.9+edge*.8+spot,0,1)
 rgb+= (255-rgb)*v[:,:,None]
 result=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
 result.putalpha(ball.getchannel('A'))
 return result
balls=[coat(o,0) for o in balls]
icons=[o.resize((108,108),1) for o in balls]
def bloom(size,c):
 a=Image.new('RGBA',(size,size),c)
 y,x=np.mgrid[-1:1:complex(size),-1:1:complex(size)]
 a.putalpha(Image.fromarray(np.uint8(175*np.exp(-5*(x*x+y*y)))))
 return a
glows=[bloom(190,c) for c in colors]
flash=bloom(210,'#aaffff')
alarm=bloom(180,red)
# Light leaking from the recessed rails.
layer=Image.new('RGB',bg.size)
ld=ImageDraw.Draw(layer)
for r in (456,508):ld.ellipse(box(520,890,r),outline='#00abff',width=10)
bg=ImageChops.add(bg,layer.filter(ImageFilter.GaussianBlur(17)))
for i in range(72):
 a=i*tau/72
 d=ImageDraw.Draw(bg)
 d.line([xy(rect(402 if i%6 else 392,a)),xy(rect(414,a))],'#427590',3)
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
 for sign in (-1,1):
  x,y=xy(rect(436,a+sign*.55))
  paste(im,alarm,x,y)
  d.ellipse(box(x,y,10),'white')
 # Use the actual playback clock so impacts decay during pauses and replay.
 for when,z,heavy in pulses:
  age=t-when
  if not 0<=age<(.41 if heavy else .19):continue
  q=age/(.41 if heavy else .19)
  x,y=xy(z)
  if q<.5:paste(im,flash,x,y)
  r=12+(1-(1-q)**2)*(178 if heavy else 72)
  c=tuple(int(v*(1-q)+b*q) for v,b in zip((255,199,118) if heavy else (129,240,255),(32,60,89)))
  d.ellipse(box(x,y,r),outline=c,width=max(1,int((1-q)*(10 if heavy else 5))))
  if heavy:
   for j in range(12):
    a1=j*30+q*24
    d.arc(box(520,890,464+q*41),a1,a1+23,c,max(1,int(12*(1-q))))
 for i in live:
  x,y=xy(p[i])
  paste(im,shadow,x+4,y+9)
  paste(im,glows[i],x,y)
  paste(im,icons[i],x,y)
 title='PICK YOUR COLOR' if t<1.25 else 'FINAL DUEL' if len(live)==2 else 'LAST BALL STANDING'
 sub='TOUCH THE RED ARC AND YOU\'RE OUT'
 for h,i,z in out:
  age=t-(replay+1/.45 if rep else h+1.25)
  if rep and h!=end:continue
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
  paste(im,crown,520,860)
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
crown=bloom(780,colors[w])
pulses=[(h+1.25,z,False) for h,z,j in hits]
pulses.extend((replay+(h-end+1)/.45,z,False) for h,z,j in hits if end-1<h<end)
pulses.extend((h+1.25,z,True) for h,i,z in out)
pulses.extend([(replay+1/.45,out[-1][2],True),(finish,0j,True),(1.25,0j,True)])
if 'test' in sys.argv:
 sheet=Image.new('RGB',(1080,480))
 for i,t in enumerate([0,6,replay+.5,finish+1]):sheet.paste(frame(round(t*60)).resize((270,480)),(270*i,0))
 sheet.save('test.jpg');quit()
sr=48000
audio=np.zeros((N*800,2))
rng=np.random.default_rng(seed)
def mix(t,sig,pan):
 start=int(t*sr)
 n=min(len(sig),len(audio)-start)
 if n>0:
  audio[start:start+n]+=sig[:n,None]*np.sqrt([1-pan,1+pan])
def air(v,width):
 a=rng.standard_normal(len(v))
 return np.convolve(a,np.hanning(width),'same')/np.sqrt(width)
def thump(t,z,heavy):
 v=np.arange(int(sr*(.78 if heavy else .31)))/sr
 base=53 if heavy else rng.uniform(77,100)
 # Short downward pitch transient, mono low end, stereo contact layer.
 phase=tau*(base*v+(3.2 if heavy else 2.4)*(1-np.exp(-v/.022)))
 env=(1-np.exp(-v/.002))*np.exp(-v*(7 if heavy else 20))
 body=np.sin(phase)+.39*np.sin(2*phase)+.16*np.sin(3*phase)
 gain=.85 if heavy else .43
 mix(t,gain*env*body,0)
 contact=air(v,34)*np.exp(-v/.024)+.47*air(v,118)*np.exp(-v/.09)
 mix(t,gain*contact*(1-np.exp(-v/.001)),.6*z.real/460)
 if heavy:
  for pan in [-.62,.62]:
   mix(t,.19*air(v,78)*np.exp(-v/.16)*(1-np.exp(-v/.016)),pan)
for t,z,heavy in pulses:thump(t,z,heavy)
for t in [0,.41,.82]:thump(t,0j,False)
for t in [1.25,replay,finish]:
 v=np.arange(int(.49*sr))/sr
 for pan in (-.7,.7):
  mix(t-.44,.24*air(v,48)*np.sin(pi*v/.49)**2*(v/.49),pan)
thump(replay,0j,True)
audio=np.tanh(audio*1.42)
audio*=.86/max(.01,np.max(abs(audio)))
with wave.open('fx.wav','wb') as f:
 f.setparams((2,2,sr,0,'NONE',''));f.writeframes((audio*32767).astype('<i2').tobytes())
proc=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 60 -i - -i fx.wav -c:v libx264 -threads 5 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart Gravity-Clash.mp4'.split(),stdin=subprocess.PIPE)
for k in range(N):proc.stdin.write(frame(k).tobytes())
proc.stdin.close()
assert proc.wait()==0
