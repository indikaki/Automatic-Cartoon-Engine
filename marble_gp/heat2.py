import pymunk as p, numpy as np,random,sys
from math import *
F=8550
pegs=[(x,1060+j*1300+abs(540-x)//2) for j in range(6) for x in ([160,540,920] if j%2==0 else [275,805])]+[(540,1350+j*1300) for j in [1,3,5]]
def sim(seed):
 s=p.Space();s.gravity=(0,1550);s.damping=.54; rng=random.Random(seed)
 def add(q,e=.68):
  q.elasticity=e;q.friction=.25;s.add(q)
 for x in (55,1025):add(p.Segment(s.static_body,(x,-500),(x,F+3000),0))
 for x,y in pegs:add(p.Circle(s.static_body,41,(x,y)))
 rot=[];bs=[];hits=[]
 for j in range(6):
  for i in range(1):
   b=p.Body(body_type=p.Body.KINEMATIC);b.position=(540,1830+1300*j);b.angle=rng.random()*pi;b.angular_velocity=(-1)**(i+j)*rng.uniform(1.3,2.2);s.add(b);rot.append(b)
   add(p.Segment(b,(-274,0),(274,0),23),.51)
 for i in range(6):
  b=p.Body(1,1682);b.position=(140+160*i,640);b.velocity=(rng.uniform(-100,100),0);s.add(b);bs.append(b);add(p.Circle(b,58),.86)
 def hit(a,s,d):
  if a.total_impulse.length>220:hits.append((k/240,*a.contact_point_set.points[0].point_a,a.total_impulse.length))
 s.on_collision(None,None,post_solve=hit)
 data=[];win=[]
 for k in range(240*22):
  if k%4==0:data.append(([(b.position.x,b.position.y,b.angle) for b in bs],[b.angle for b in rot]))
  for i,b in enumerate(bs):
   if b.position.y>=F-58 and i not in [a[1] for a in win]:win.append((k/240,i))
  if win and k/240>win[0][0]+.85:break
  s.step(1/240)
 return data,win,hits
if len(sys.argv)==1:
 for seed in range(45):
  data,w,h=sim(seed)
  if len(w)>1 and .035<w[1][0]-w[0][0]<.27:
   a=np.array([x[0] for x in data])[:,:,1];print(seed,w,len(set(a.argmax(1))),np.mean((a.max(1)[:,None]-a)<1000))
 quit()
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import functools,subprocess,wave
data,w,hits=sim(27);end=w[0][0];print(w)
names=['SWE','SUI','BAN','GER','IND','ITA'];colors=['#7aff8a','#479aff','#ff4863','#ffce45','#ff913b','#28e6bf']
ink='#160d30';mint='#59efff';gold='#ffce43'
@functools.lru_cache(None)
def font(sz):return ImageFont.truetype('BarlowCondensed_700Bold_Italic.ttf',sz)
def txt(d,x,y,t,sz,c='white',a='mm',sw=0):d.text((x,y),t,c,font(sz),anchor=a,stroke_width=sw,stroke_fill=ink)
def ball(i):
 m=Image.new('RGB',(360,360),'white');d=ImageDraw.Draw(m)
 if i==5:
  d.rectangle((0,0,118,360),'#0035a4' if i==1 else '#009755');d.rectangle((242,0,360,360),'#ef1735')
 if i==3:
  for j,c in enumerate(['#131523','#e71320','#ffcb00']):d.rectangle((0,j*120,360,j*120+120),c)
 if i==0:
  d.rectangle((0,0,360,360),'#0067a5');d.rectangle((111,0,160,360),'#ffd525');d.rectangle((0,155,360,205),'#ffd525')
 if i==1:
  d.rectangle((0,0,360,360),'#ed1023');d.rectangle((145,64,215,296),'white');d.rectangle((64,145,296,215),'white')
 if i==2:
  d.rectangle((0,0,360,360),'#00684b');d.ellipse((65,83,259,277),'#ff163d')
 if i==4:
  d.rectangle((0,0,360,118),'#ff8e27');d.rectangle((0,242,360,360),'#058537');d.ellipse((127,127,233,233),outline='navy',width=6)
  for a in np.arange(24)*pi/12:d.line((180,180,180+53*cos(a),180+53*sin(a)),'navy',3)
 y,x=np.mgrid[-180:180,-180:180]/180;r=x*x+y*y;z=np.sqrt(np.maximum(0,1-r))
 l=.54+.5*z-.15*y-.09*x;gl=210*np.exp(-((x+.32)**2/.09+(y+.63)**2/.02))+95*r**9
 m=Image.fromarray(np.clip(np.asarray(m)*l[:,:,None]+gl[:,:,None],0,255).astype('uint8'));m.putalpha(Image.fromarray((r<1).astype('uint8')*255));return m
balls=list(map(ball,range(6)))
def put(im,b,x,y,size=0):
 if size:b=b.resize((size,size),Image.Resampling.LANCZOS)
 im.paste(b,(round(x-b.width/2),round(y-b.height/2)),b)
icons=[b.resize((116,116),1) for b in balls]
bg=Image.new('RGB',(1080,11000),ink);d=ImageDraw.Draw(bg)
for x in range(55,1026):
 f=1-abs(x-540)/485;d.line((x,0,x,11000),(int(28+21*f),int(14+10*f),int(47+36*f)))
for y in range(0,11000,54):
 for x in range(108,1000,54):d.ellipse((x,y,x+3,y+3),'#624586')
for x in (39,1041):
 d.line((x,0,x,11000),'#215573',32);d.line((x,0,x,11000),mint,6)
 for y in range(0,11000,160):d.rounded_rectangle((x-13,y,x+13,y+110),10,'#101c37','#62819e',3)
for j in range(6):
 y=1425+1300*j
 txt(d,540,y,'%02d'%(j+1),198,'#493067')
 for x in [124,956]:
  for a in range(3):d.line([(x-24,y+a*36-40),(x,y+a*36-22),(x+24,y+a*36-40)],'#37788f',9)
for x,y in pegs:
 for dy,r,c in [(14,48,'#071125'),(0,44,mint),(0,37,'#16627a'),(-4,31,'#36bdce'),(-8,24,'#7efffb'),(-12,14,'#bcffff')]:d.ellipse((x-r,y+dy-r,x+r,y+dy+r),c)
for j in range(3):
 for i in range(25):d.rectangle((55+i*39,F+j*39,94+i*39,F+39+j*39),'white' if (i+j)%2 else ink)
txt(d,540,F+200,'FINISH',120,mint)
shadow=Image.new('RGBA',(160,160));ImageDraw.Draw(shadow).ellipse((19,23,143,147),(1,3,19,205));shadow=shadow.filter(ImageFilter.GaussianBlur(7))
intro=2;finish=intro+end+.3;replay=finish+2.45;duration=replay+2.6
pos=np.array([a for a,b in data]);ang=np.array([b for a,b in data])
from scipy.ndimage import gaussian_filter1d
cam=gaussian_filter1d(np.clip(pos[:,:,1].max(1)-1110,0,F-1070),12)
def frame(t):
 rep=finish<=t<replay;done=t>=replay
 u=end-.48+(t-finish)*.3 if rep else max(0,min(end+.3,t-intro))
 k=int(u*60);p=u*60-k;P=pos[k]*(1-p)+pos[k+1]*p;A=ang[k]*(1-p)+ang[k+1]*p
 cy=round(cam[k]);im=bg.crop((0,cy,1080,cy+1920));d=ImageDraw.Draw(im)
 for j,a in enumerate(A):
  x=540;y=1830+1300*j-cy
  if -310<y<2230:
   dx=274*cos(a);dy=274*sin(a)
   for off,r,c in [(14,28,'#061124'),(0,24,'#ffe474'),(0,18,'#ce29bf'),(-4,9,'#ff94ea')]:
    d.line((x-dx,y-dy+off,x+dx,y+dy+off),c,r*2)
    for z in [-1,1]:
     X=x+dx*z;Y=y+dy*z+off;d.ellipse((X-r,Y-r,X+r,Y+r),c)
   d.ellipse((x-32,y-32,x+32,y+32),ink,'white',4);d.ellipse((x-14,y-14,x+14,y+14),gold)
 if t<intro:
  txt(d,540,362,'PICK A WINNER',124,mint);txt(d,540,476,'6 FLAGS   /   SPIN ZONE',52)
  d.rounded_rectangle((65,705,1015,729),12,'#ff506b')
  for j in range(3):d.ellipse((416+j*90,824,484+j*90,892),gold if t>j*.64 else ink,'white',4)
 for i in range(6):
  for j in range(min(k,9),0,-1):
   x,y=pos[k-j,i,:2];y-=cy;r=29-j*2
   if 0<y<1920:d.ellipse((x-r,y-r,x+r,y+r),['#387dd9','#fb5969','#0ba06b','#ffc454','#ff9247','#41d4c9'][i])
 for i,(x,y,a) in enumerate(P):
  y-=cy
  if -80<y<2000:
   put(im,shadow,x,y+9);put(im,icons[i],x,y)
   if t<intro:txt(d,x,y-103,names[i],42,'white','mm',3)
 if rep:
  d=ImageDraw.Draw(im)
 d.rounded_rectangle((66,92,1014,233),40,ink,'#426084',3)
 txt(d,104,158,'MARBLE  GP',65,mint,'lm')
 txt(d,955,158,'REPLAY   ×0.3' if rep else ('HEAT   02' if t<intro else '%05.2f  SEC'%min(u,end)),54,gold if rep else 'white','rm')
 if t>=intro:
  d.rounded_rectangle((101,213,979,222),4,'#304462');d.rounded_rectangle((101,213,105+874*min(1,u/end),222),4,mint)
  if not done:
   i=P[:,1].argmax();txt(d,540,1540,'PHOTO FINISH' if rep else ('GO!' if u<.58 else 'LEADER   '+names[i]),72,gold if rep else 'white','mm',6)
 if done:
  im=Image.blend(im,Image.new('RGB',im.size,ink),.72);d=ImageDraw.Draw(im);rng=random.Random(11)
  for _ in range(170):
   x=rng.randrange(1080);y=(rng.randrange(2100)+(t-replay)*rng.randrange(240,750))%2100;d.line((x,y,x+12*sin(t*6+y),y+17),rng.choice(colors),7)
  d.rounded_rectangle((130,360,950,1500),60,ink,mint,5)
  txt(d,540,481,'RACE WINNER',76,mint);put(im,balls[w[0][1]],540,727,330);txt(d,540,995,['SWEDEN','SWISS','BANGLADESH','GERMANY','INDIA','ITALY'][w[0][1]],135,gold)
  for j,(tm,i) in enumerate(w[:2]):
   y=1150+112*j;txt(d,237,y,str(j+1),58,mint);put(im,icons[i],357,y,78);txt(d,480,y,names[i],55);txt(d,839,y,'%.3f s'%tm,52,'white','rm')
  txt(d,540,1402,"WINNING GAP   %.3f s"%(w[1][0]-end),51,mint)
 return im
if sys.argv[1]=='test':
 out=Image.new('RGB',(1350,480))
 for i,t in enumerate([1,5,11,finish+1.6,replay+1]):out.paste(frame(t).resize((270,480)),(270*i,0))
 out.save('/tmp/test.jpg',quality=93);quit()
random.seed(75)
sr=48000;N=round(duration*60);audio=np.zeros(N*800);rng=np.random.default_rng(4)
def sound(t,f,vol,length=.16,slide=0,noise=.1):
 a=int(t*sr);v=np.arange(round(length*sr))/sr
 tone=np.sin(2*pi*(v*f+slide*v*v/2))
 sig=vol*np.exp(-5*v/length)*(tone+noise*rng.normal(size=len(v)))*np.minimum(1,v*2500)
 if a<len(audio):audio[a:a+len(v)]+=sig[:len(audio)-a]
for t in [0,.64,1.28,2]:sound(t,1200 if t==2 else 620,.42,.55 if t==2 else .26)
for t,x,y,v in hits:
 if t>end+.29 or abs(y-cam[min(len(cam)-1,int(t*60))]-920)>900:continue
 sound(t+intro,380+x*.57,min(.34,v/4000),.14,-600,.22);sound(t+intro,140,.21,.1,-850)
for t in [intro,finish,replay]:
 sound(t,170,.45,.6,-270,.32);sound(t,65,.5,.7,-55)
for j in range(3):sound(finish+1.6+j*.35,350,.4,.35,-460)
for j in range(65):sound(replay+random.random()*1.95,1800,.038,.13,0,3)
with wave.open('s.wav','wb') as f:
 f.setparams((1,2,sr,0,'NONE',''));f.writeframes((np.tanh(audio)*30000).astype('<i2').tobytes())
proc=subprocess.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 60 -i - -i s.wav -c:v libx264 -preset veryfast -threads 6 -crf 17 -pix_fmt yuv420p -c:a aac -movflags +faststart Spin-Zone.mp4'.split(),stdin=subprocess.PIPE)
for k in range(N):proc.stdin.write(frame(k/60).tobytes())
proc.stdin.close();sys.exit(proc.wait())
