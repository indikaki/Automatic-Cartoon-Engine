import os,random,sys,subprocess,wave
from math import *
from cmath import rect,phase
from functools import lru_cache
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter
import numpy as np
seed=int(os.environ['GAME_SEED'])
if len(sys.argv)>1 and sys.argv[1] in ('supercar_gp','coastal_gt'):
 from cars import render
 render(sys.argv[1],seed)
 raise SystemExit(0)
if len(sys.argv)>1 and sys.argv[1]=='beatbounce':
 from beatbounce import render
 render(seed)
 raise SystemExit(0)
names='RED BLUE GOLD GREEN PURPLE PINK'.split()
colors='#ff334d #339aff #ffd22c #42ff91 #ae73ff #ff55ac'.split()
from games import match,modes,rules,titles,gate,lava
mode=modes.index(sys.argv[1])
data,out,hits,w,extra=match(mode,seed)
theme=random.Random(seed)
names=theme.sample('FRA ITA GER NED AUT BEL POL UKR JPN IND BRA ARG USA CAN GBR LKA AUS KOR ZAF MEX'.split(),6)
end=29.2
speed=out[-1][0]/end
out=[(t/speed,i,z) for t,i,z in out]
hits=[(t/speed,z,j) for t,z,j in hits]
replay=end+1.8;finish=replay+2.6
print(modes[mode],seed,names[w],flush=True)
N=round((finish+2.4)*60)
font='gravity_premium/BarlowCondensed_700Bold_Italic.ttf'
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
stage=['NEON STADIUM','GOLDEN PALACE','ICE ARENA','COSMIC DOME','VOLCANIC RING','EMERALD GARDEN'][(seed//10+seed%10)%6]
stage_rgb={'NEON STADIUM':(17,53,87),'GOLDEN PALACE':(92,57,12),'ICE ARENA':(16,65,95),'COSMIC DOME':(62,18,94),'VOLCANIC RING':(95,22,8),'EMERALD GARDEN':(12,75,42)}[stage]
for r in range(970,0,-4):
 a=1-r/970;d.ellipse(box(520,890,r),tuple(6+int(v*a) for v in stage_rgb))
hue=random.Random(seed).choice([(8,1,18),(2,12,9),(13,3,5),(1,4,12)])
bg=ImageChops.add(bg,Image.new('RGB',bg.size,hue))
d=ImageDraw.Draw(bg)
for i in range(550):
 rng=random.Random(seed+i);x=rng.randrange(1080);y=rng.randrange(1920);d.ellipse(box(x,y,rng.choice([1,2,3])),rng.choice(['#325178','#263359','#40748c']))
# Distinct procedural scenery, outside the gameplay area.
scenery=random.Random(seed+983)
for side in (-1,1):
 for j in range(15):
  y=350+j*83
  x=540+side*(490+scenery.randrange(0,35))
  if stage=='GOLDEN PALACE':
   d.rounded_rectangle((x-20,y-34,x+20,y+34),7,'#4b341c','#c18c40',3)
  elif stage=='ICE ARENA':
   d.polygon([(x,y-38),(x+24,y),(x,y+35),(x-20,y)],'#24566d','#83cde5')
  elif stage=='COSMIC DOME':
   d.ellipse(box(x,y,scenery.randrange(8,22)),outline='#9465d0',width=3)
  elif stage=='VOLCANIC RING':
   d.line([(x-20,y-35),(x+12,y-9),(x-8,y+8),(x+20,y+35)],'#d45c28',4)
  elif stage=='EMERALD GARDEN':
   for k in range(5):
    d.ellipse(box(x+scenery.randrange(-22,23),y+scenery.randrange(-30,31),12),'#235a42','#4c9367')
  else:
   d.rounded_rectangle((x-12,y-30,x+12,y+30),5,'#143650','#3b98c7',2)
paste(bg,Image.open('arena.png').convert('RGBA').resize((1040,1040),1),520,890)
d=ImageDraw.Draw(bg)
floor=tuple(min(255,18+v//2) for v in stage_rgb)
if stage in ('NEON STADIUM','COSMIC DOME'):
 for r in range(90,440,90):d.ellipse(box(520,890,r),outline=floor,width=2)
 for i in range(24):d.line([xy(rect(55,i*pi/12)),xy(rect(432,i*pi/12))],floor,2)
elif stage in ('GOLDEN PALACE','ICE ARENA'):
 for y in range(-400,401,64):
  x=sqrt(432**2-y*y)
  d.line([xy(complex(-x,y)),xy(complex(x,y))],floor,3)
 for x in range(-400,401,64):
  y=sqrt(432**2-x*x)
  d.line([xy(complex(x,-y)),xy(complex(x,y))],floor,3)
else:
 for j in range(100):
  z=rect(scenery.uniform(40,410),scenery.random()*tau)
  d.line([xy(z),xy(z+rect(12,scenery.random()*tau))],floor,3)
mint='#63fff0';red='#ff3756'
label(520,134,'G R A V I T Y    /    C L A S H',37,mint)
label(520,182,stage,28,'#c7e6ff')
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
if True:
 flags=dict(FRA="003594 ffffff ef2434",ITA="009755 ffffff e31f34",GER="141722 f51524 ffd337",NED="b51d34 ffffff 2242ae",AUT="ea1738 ffffff ea1738",BEL="141722 ffd337 ee1634",POL="ffffff d81544",UKR="135ad9 ffdd1a",JPN="ffffff",IND="ff9933 ffffff 138808",BRA="009739",ARG="75aadb ffffff 75aadb",USA="bf0a30 ffffff bf0a30 ffffff bf0a30 ffffff bf0a30 ffffff bf0a30 ffffff bf0a30 ffffff bf0a30",CAN="d80621 ffffff d80621",GBR="012169",LKA="8d153a",AUS="012169",KOR="ffffff",ZAF="de3831 ffffff 007749 ffffff 002395",MEX="006847 ffffff ce1126")
 for i,c in enumerate(names):
  flag=Image.new("RGBA",(256,256),"white")
  draw=ImageDraw.Draw(flag)
  stripes=flags[c].split()
  for j,col in enumerate(stripes):
   a,b=256*j//len(stripes),256*(j+1)//len(stripes)
   draw.rectangle((a,0,b,256) if c in ('FRA','ITA','BEL','CAN','MEX') else (0,a,256,b),'#'+col)
  if c=='JPN':draw.ellipse(box(128,128,62),'#e01335')
  if c=='IND':
   draw.ellipse(box(128,128,24),outline='#000080',width=4)
   for j in range(24):draw.line((128,128,128+22*cos(j*tau/24),128+22*sin(j*tau/24)), '#000080',1)
  if c=='BRA':
   draw.polygon([(128,32),(235,128),(128,224),(21,128)],'#ffdf00')
   draw.ellipse(box(128,128,48),'#002776')
   draw.arc(box(128,144,49),205,335,'white',8)
  if c=='USA':
   draw.rectangle((0,0,112,138),'#3c3b6e')
   for j in range(9):
    for k in range(6 if j%2==0 else 5):draw.ellipse(box(9+18*k+(9 if j%2 else 0),8+15*j,2),'white')
  if c=='ARG':draw.ellipse(box(128,128,17),'#f6b40e')
  if c=='CAN':draw.polygon([(128,65),(141,105),(163,92),(155,123),(180,130),(143,155),(135,190),(121,190),(121,155),(76,130),(101,123),(93,92),(115,105)],'#d80621')
  if c in ('GBR','AUS'):
   q=256 if c=='GBR' else 128
   for a,b in [((0,0),(q,q)),((q,0),(0,q))]:draw.line((a,b),'white',max(8,q//7));draw.line((a,b),'#c8102e',max(4,q//18))
   draw.line((q//2,0,q//2,q),'white',q//5);draw.line((0,q//2,q,q//2),'white',q//5)
   draw.line((q//2,0,q//2,q),'#c8102e',q//10);draw.line((0,q//2,q,q//2),'#c8102e',q//10)
   if c=='AUS':
    for x,y in [(65,190),(193,55),(165,120),(221,115),(193,190),(210,145)]:draw.polygon([(x+(12 if j%2==0 else 5)*cos(j*pi/7-pi/2),y+(12 if j%2==0 else 5)*sin(j*pi/7-pi/2)) for j in range(14)],'white')
  if c=='KOR':
   draw.pieslice(box(128,128,52),180,360,'#cd2e3a');draw.pieslice(box(128,128,52),0,180,'#0047a0')
   draw.ellipse(box(102,128,26),'#cd2e3a');draw.ellipse(box(154,128,26),'#0047a0')
   for x,y in [(50,50),(206,50),(50,206),(206,206)]:
    for j in range(3):draw.line((x-18,y-10+j*10,x+18,y-10+j*10),'#111111',5)
  if c=='LKA':
   draw.rectangle((0,0,256,256),'#ffbe29');draw.rectangle((12,12,53,244),'#00534e');draw.rectangle((53,12,94,244),'#eb7400');draw.rectangle((106,12,244,244),'#8d153a')
   draw.text((175,128),'SL','#ffbe29',face(64),anchor='mm')
  if c=='ZAF':
   draw.polygon([(0,0),(120,128),(0,256)],'#ffb612');draw.polygon([(0,20),(100,128),(0,236)],'#000000')
   draw.line([(0,0),(120,128),(256,128)],'#007749',28);draw.line([(0,256),(120,128)],'#007749',28)
  if c=='MEX':draw.ellipse(box(128,128,17),'#93652b')
  flag.putalpha(balls[i].getchannel('A'))
  balls[i]=coat(flag,0)
size0={0:80,4:70}.get(mode,100)
icons=[o.resize((size0,size0),1) for o in balls]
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
accent=dict(zip(['NEON STADIUM','GOLDEN PALACE','ICE ARENA','COSMIC DOME','VOLCANIC RING','EMERALD GARDEN'],[mint,'#ffcb62','#a9eaff','#d684ff','#ff6940','#62ff97']))[stage]
d=ImageDraw.Draw(bg)
for j in range(24):
 a=j*tau/24
 z=rect(490,a)
 if stage in ('GOLDEN PALACE','EMERALD GARDEN'):d.polygon([xy(z+rect(14,k*tau/4+a)) for k in range(4)],accent)
 elif stage in ('ICE ARENA','COSMIC DOME'):d.line([xy(rect(477,a)),xy(rect(501,a))],accent,5)
 else:d.arc(box(520,890,495),degrees(a),degrees(a)+7,accent,5)
if mode in (0,4):
 d=ImageDraw.Draw(bg)
 d.rectangle((0,372,1080,1409),'#070f22')
 d.rounded_rectangle((53,374,987,1406),30,'#081831',accent,6)
 if mode==4:
  for z in extra:
   d.rectangle(box(*xy((z-4-4.5j)*98),42),'#305177')
  for z,adj in extra.items():
   for q in adj:
    d.line([xy((z-4-4.5j)*98),xy((q-4-4.5j)*98)],'#305177',84)
  d.polygon([xy(441j+rect(38 if j%2==0 else 16,j*pi/5-pi/2)) for j in range(10)],'#ffce45')
else:
 layer=Image.new('RGB',bg.size)
 ImageDraw.Draw(layer).ellipse(box(520,890,473),outline=accent,width=14)
 bg=ImageChops.add(bg,layer.filter(ImageFilter.GaussianBlur(12)))
def frame(k):
 global d
 t=k/60;rep=replay<=t<finish;done=t>=finish
 u=min(end,max(0,t-1.25)) if not rep else min(end,end-1+.45*(t-replay))
 clock=u*speed
 idx=min(len(data)-1,round(clock*120))
 p=data[idx]
 live=list(p)
 im=bg.copy();d=ImageDraw.Draw(im)
 shift=0j
 # Follow the leading pack down the peg board.
 if mode==0:
  shift=1j*max(290,min(5700,max(z.imag for z in p.values())-180))
  for x in (70,970):
   for y0 in range(420,1340,96):
    y=y0-int(shift.imag)%96
    if y>400:d.line((x,y,x,y+48),accent,6)
  for y in range(0,6000,390):
   Y=890+y-shift.imag
   if 425<Y<1360:label(520,Y,str(y//390+1).zfill(2),88,'#1a3653')
  for z in extra:
   x,y=xy(z-shift)
   if 415<y<1365:
    d.ellipse(box(x,y,33),accent)
    d.ellipse(box(x,y,26),'#17517a')
    d.ellipse(box(x-6,y-9,13),'#baffff')
  Y=6890-shift.imag
  if Y<1340:
   for j in range(44):
    x=80+(j%22)*40;y=Y+40*(j//22)
    d.rectangle((x,y,x+40,y+40),'white' if (j+j//22)%2 else '#091129')
 elif mode==1:
  a=degrees(gate(clock))
  for width,c in [(40,'#62162f'),(26,red),(7,'#ffdad0')]:d.arc(box(520,890,446),a-30,a+30,c,width)
  label(520,882,str(len(live)),155,'#304963')
 elif mode==2:
  a=degrees(gate(clock))
  d.arc(box(520,890,410),a+16,a+344,accent,18)
  for delta in (-16,16):d.ellipse(box(*xy(rect(401,radians(a+delta))),15),'white')
  for n in range(3):
   d.line([xy(rect(397+n*20,radians(a+h))) for h in (-6,0,6)],mint,7)
 elif mode==10:
  scores,boards,falling=extra[idx]
  for player in range(2):
   left=82+player*480
   top=445
   cell=40
   d.rounded_rectangle((left-12,top-12,left+10*cell+12,top+20*cell+12),16,'#07111e',accent,4)
   label(left+200,top-45,names[player]+'  '+str(scores[player]),42,colors[player])
   for row in range(20):
    for col in range(10):
     x=left+col*cell;y=top+row*cell
     d.rectangle((x,y,x+cell,y+cell),outline='#20354b')
   for col,row,c in list(boards[player])+list(falling[player]):
    if row<0:continue
    x=left+col*cell;y=top+row*cell
    d.rounded_rectangle((x+1,y+1,x+39,y+39),5,colors[c],'#d5eaff',2)
    d.line((x+5,y+5,x+34,y+5),'white',3)
    d.line((x+5,y+35,x+34,y+35),'#172338',4)
 elif mode in (3,5,8,9):
  scores,blocks=extra[idx]
  if mode==3:
   for i in range(2):
    d.arc(box(520,890,450),180*i-24,180*i+24,colors[1-i],27)
   label(520,890,'%d   /   %d'%tuple(scores[:2]),112,'#496989')
  else:
   for z in blocks:
    x,y=xy(z)
    d.rounded_rectangle((x-38,y-23,x+38,y+31),7,'#351c17')
    d.rounded_rectangle((x-38,y-27,x+38,y+23),7,accent,'#fff0ae',3)
    d.line((x-32,y+17,x+32,y+17),'#513b35',4)
    d.line((x-30,y-15,x+30,y-15),'#fff0ae',6)
 elif mode==6:
  r=48+15*clock
  for j in range(9):
   a=clock*110+40*j
   d.arc(box(520,890,r+6*j),a,a+134,'#a664ff',4)
  d.ellipse(box(520,890,r),'#02010a','#efbaff',8)
 elif mode==7:
  for y0 in range(int(lava(clock)),447,5):
   x0=sqrt(max(0,446**2-y0**2))
   d.line((520-x0,890+y0,520+x0,890+y0),'#ffb939' if y0-lava(clock)<12 else '#af2432',6)
  for j in range(110):
   z=rect(440*sqrt((j*.618)%1),j*12.31)+1j*(sin(clock*4+j)*13)
   if abs(z)<440 and z.imag>lava(clock):d.ellipse(box(*xy(z),3+j%6),'#ff8534')
 # Use the actual playback clock so impacts decay during pauses and replay.
 for when,z,heavy in pulses:
  age=t-when
  if not 0<=age<(.41 if heavy else .19):continue
  q=age/(.41 if heavy else .19)
  x,y=xy(z-shift)
  if mode==0 and not 420<y<1360:continue
  if q<.5:paste(im,flash,x,y)
  r=12+(1-(1-q)**2)*(178 if heavy else 72)
  c=tuple(int(v*(1-q)+b*q) for v,b in zip((255,199,118) if heavy else (129,240,255),(32,60,89)))
  d.ellipse(box(x,y,r),outline=c,width=max(1,int((1-q)*(10 if heavy else 5))))
  if heavy:
   for j in range(12):
    a1=j*30+q*24
    d.arc(box(520,890,464+q*41),a1,a1+23,c,max(1,int(12*(1-q))))
 for i in ([] if mode==10 else live):
  x,y=xy(p[i]-shift)
  if mode==0 and not 416<y<1364:continue
  if mode not in (0,4):paste(im,shadow,x+4,y+9)
  if mode not in (0,4):
   for q in range(3,0,-1):
    old=data[max(0,idx-q*3)].get(i,p[i]);ox,oy=xy(old-shift)
    d.ellipse(box(ox,oy,9-q),fill=colors[i])
  paste(im,icons[i],x,y)
 title=titles[mode]
 sub=rules[mode]
 if t<1.25:title='PICK YOUR COUNTRY'
 if mode in (1,6,7):
  if len(live)==2:title='FINAL DUEL'
  for h,i,z in out:
   if 0<=u-h<.9:title=names[i]+' IS OUT'
 if rep:title='REPLAY';sub='SLOW MOTION    /    0.45×'
 if mode in (0,4):
  d.rectangle((0,365,1080,373),'#0c1e37')
  d.rectangle((0,365,round(1080*u/end),373),accent)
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
 label(520,235,title,99 if len(title)<16 else 70,colors[w] if done else 'white')
 label(520,326,sub,47,red if not (rep or done) else mint)
 for i in range(2 if mode in (3,4,10) else 6):
  x=435+i*170 if mode in (3,4,10) else 145+i*145
  d.rounded_rectangle((x-63,1433,x+63,1498),15,'#0a1222',colors[i] if i in live else '#29354b',3)
  label(x,1464,(names[i]+(' '+str(scores[i]) if mode in (3,5,8,9,10) else '')) if i in live else '×',32,colors[i] if i in live else '#61718a')
 msg='WHICH COUNTRY WILL WIN?' if t<4 else 'CHEER FOR YOUR COUNTRY' if t<8 else 'FOLLOW FOR THE NEXT WORLD CUP'
 label(520,1563+int(4*sin(t*5)),msg,36,mint)
 return im
crown=bloom(780,colors[w])
pulses=[(h+1.25,z,False) for h,z,j in hits if mode!=0 or abs(z.imag-max(290,min(5700,max(a.imag for a in data[min(len(data)-1,round(h*speed*120))].values())-180)))<430]
pulses.extend((replay+(h-end+1)/.45,z,False) for h,z,j in hits if end-1<h<end)
pulses.extend((h+1.25,z,True) for h,i,z in out)
pulses.extend([(replay+1/.45,out[-1][2],True),(finish,0j,True),(1.25,0j,True)])
if 'test' in sys.argv:
 frame(360).resize((270,480)).save(modes[mode]+'.png')
 quit()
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
 v=np.arange(int(sr*(.48 if heavy else .14)))/sr
 pan=.55*max(-1,min(1,z.real/460))
 env=(1-np.exp(-v/.0015))
 glass=sum(a*np.sin(tau*f*v)*np.exp(-v/d) for a,f,d in [( .19,920,.025),(.12,1570,.018),(.07,2410,.012)])
 mix(t,glass*env*(.45 if mode==10 else 1),pan)
 if heavy:
  mix(t,.64*np.sin(tau*(55*v+.8*(1-np.exp(-v/.025))))*env*np.exp(-v/.11),0)
 else:
  mix(t,.19*np.sin(tau*125*v)*env*np.exp(-v/.045),0)
last=-10
for t,z,heavy in sorted(pulses,key=lambda p:p[0]):
 if heavy or t-last>.20:
  thump(t,z,heavy)
  last=t
# Discrete applause transients instead of sustained hiss.
for k in range(90):
 t=finish+rng.uniform(.03,2.15)
 v=np.arange(int(sr*.055))/sr
 clap=air(v,12)*np.exp(-v/.009)*(1-np.exp(-v/.001))
 mix(t,.10*clap,float(rng.uniform(-.85,.85)))
for k in range(16):
 t=finish+rng.uniform(.02,.8)
 v=np.arange(int(sr*.9))/sr
 f=rng.uniform(140,320)
 voice=sum(np.sin(tau*(f*n*v+1.1*np.sin(17*v)))/n for n in range(1,5))
 mix(t,.018*voice*np.sin(pi*v/.9)**2,float(rng.uniform(-.9,.9)))
# Original sparse cinematic percussion, with audible upper bass for phone speakers.
for beat in np.arange(1.5,finish,.75):
 if any(abs(beat-t)<.22 for t,z,h in pulses if h):continue
 v=np.arange(int(sr*.24))/sr
 f=48 if int(beat/.75)%4==0 else 65
 kick=(np.sin(tau*(f*v+1.1*(1-np.exp(-v/.028))))+.28*np.sin(tau*2*f*v))*np.exp(-v/.065)*(1-np.exp(-v/.004))
 mix(float(beat),.075*kick,0)
for j,f in enumerate((261.63,329.63,392,523.25)):
 v=np.arange(int(sr*.7))/sr
 tone=(np.sin(tau*f*v)+.23*np.sin(tau*2*f*v))*np.exp(-v/.28)*(1-np.exp(-v/.018))
 mix(finish+.14*j,.12*tone,0)
audio=np.tanh(audio*1.42)
audio*=.86/max(.01,np.max(abs(audio)))
with wave.open(modes[mode]+'.wav','wb') as f:
 f.setparams((2,2,sr,0,'NONE',''));f.writeframes((audio*32767).astype('<i2').tobytes())
target=modes[mode]+'-'+str(seed)
with open(target+'.txt','w') as f:
 f.write(titles[mode]+' • '+rules[mode]+'. Who did you pick? Follow @gravityclash for the next round. #GravityClash #'+titles[mode].title().replace(' ','')+' #MarbleGames #CountryVsCountry #MarbleWorldCup')
proc=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 60 -i - -i SOUND -c:v libx264 -threads 5 -preset veryfast -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart '.replace('SOUND',modes[mode]+'.wav').split()+[target+'.mp4'],stdin=subprocess.PIPE)
for k in range(N):proc.stdin.write(frame(k).tobytes())
proc.stdin.close()
assert proc.wait()==0
