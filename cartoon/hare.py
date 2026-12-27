import cairocffi as c
import math, random, subprocess as sp, pathlib, wave, numpy as np
W,H,FPS=1920,1080,30
out=pathlib.Path('cartoon-output');out.mkdir(exist_ok=True)
lines=[('rabbit','අනේ! මට ගෙදර යන පාර හොයාගන්න බැහැ.'),('elephant','බය වෙන්න එපා යාළුවා. මම ඔයාට උදව් කරන්නම්.'),('rabbit','ඇත්තටම? ගොඩක් ස්තුතියි අලි යාළුවේ!'),('elephant','අපි අර ලොකු ගහ ළඟින් යමු.'),('rabbit','අන්න මගේ ගෙදර! ඔයා හරිම හොඳ යාළුවෙක්.'),('elephant','යාළුවෝ හැමදාම එකිනෙකාට උදව් කරනවා.')]
rate=24000; chunks=[]; cues=[]; cursor=1.5
chunks.append(np.zeros(int(cursor*rate),dtype=np.int16))
for i,(role,line) in enumerate(lines):
    model,speed,pitch=('dilu',1.02,2.5) if role=='rabbit' else ('ashoka',1.0,-2)
    raw=out/'raw.wav'; dest=out/'line.wav'
    sp.run(['python','-m','piper','-m',f'models/si_LK-{model}-medium.onnx','-f',str(raw)],input=line+'\n',text=True,check=True)
    with wave.open(str(raw)) as w: sr=w.getframerate()
    factor=2**(pitch/12)
    sp.run(['ffmpeg','-v','error','-y','-i',str(raw),'-af',f'asetrate={round(sr*factor)},aresample={sr},atempo={speed/factor:.6f}','-ar',str(rate),'-ac','1','-c:a','pcm_s16le',str(dest)],check=True)
    with wave.open(str(dest)) as w: a=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2').copy()
    assert len(a)>rate*.3 and np.sqrt(np.mean(a.astype(float)**2))>10
    cues.append((cursor,cursor+len(a)/rate,role,a))
    chunks.extend([a,np.zeros(rate,dtype=np.int16)]);cursor+=len(a)/rate+1
chunks.append(np.zeros(rate*2,dtype=np.int16))
audio=np.concatenate(chunks);duration=len(audio)/rate
with wave.open(str(out/'dialogue.wav'),'wb') as w:
    w.setparams((1,2,rate,0,'NONE','not compressed'));w.writeframes(audio.tobytes())
raw.unlink();dest.unlink()
s=c.ImageSurface(c.FORMAT_ARGB32,W,H);g=c.Context(s)
def rgb(col):g.set_source_rgb(*col)
def ellipse(x,y,rx,ry,col):
    g.save();g.translate(x,y);g.scale(rx,ry);g.arc(0,0,1,0,math.tau);rgb(col);g.fill();g.restore()
def path(points,col,width):
    rgb(col);g.set_line_width(width);g.set_line_cap(c.LINE_CAP_ROUND);g.move_to(*points[0])
    for p in points[1:]:g.line_to(*p)
    g.stroke()
def grad(x,y,rx,ry,a,b):
    g.save();g.translate(x,y);g.scale(rx,ry);g.arc(0,0,1,0,math.tau)
    p=c.RadialGradient(-.3,-.4,.05,0,0,1.2);p.add_color_stop_rgb(0,*a);p.add_color_stop_rgb(1,*b);g.set_source(p);g.fill();g.restore()
rng=random.Random(8)
trees=[(rng.randrange(-100,2020),rng.randrange(380,650),rng.randrange(70,170)) for _ in range(30)]
grass=[(rng.randrange(W),rng.randrange(730,H),rng.randrange(8,35)) for _ in range(550)]
def background(t):
    p=c.LinearGradient(0,0,0,H);p.add_color_stop_rgb(0,.18,.48,.65);p.add_color_stop_rgb(.55,.86,.91,.65);p.add_color_stop_rgb(1,.22,.43,.18);g.set_source(p);g.paint()
    grad(1480,160,100,100,(1,.98,.78),(1,.78,.35))
    for x,y,z in trees:
        path([(x,y+180),(x+12,y-130)],(.28,.30,.17),z*.17)
        for k in range(5):
            grad(x+(k-2)*z*.35,y-80+abs(k-2)*22,z*.7,z*.8,(.39,.67,.29),(.10,.32,.20))
    g.move_to(0,690);g.curve_to(500,610,1300,790,1920,630);g.line_to(W,H);g.line_to(0,H);g.close_path();rgb((.34,.57,.24));g.fill()
    g.move_to(0,970);g.curve_to(520,690,1150,1010,1920,755);g.line_to(W,H);g.line_to(0,H);g.close_path();rgb((.72,.59,.38));g.fill()
    for x,y,z in grass:
        if y>950 or y<810:
            path([(x,y),(x+math.sin(t*2+x)*5,y-z)],(.18,.39,.17),2)
def eye(x,y,blink):
    ellipse(x,y,13,2 if blink else 18,(.98,.98,.93))
    if not blink:ellipse(x+4,y,7,11,(.10,.09,.08));ellipse(x+6,y-4,2,3,(1,1,1))
def rabbit(x,y,t,m):
    g.save();g.translate(x,y+3*math.sin(t*5))
    ellipse(0,125,110,15,(.26,.39,.20))
    grad(-12,50,77,90,(.99,.94,.83),(.69,.59,.46))
    for a in [-42,20]:
        g.save();g.translate(a,-88);g.rotate(.16*math.sin(t*2+a));grad(0,-58,23,79,(.98,.93,.82),(.73,.64,.53));ellipse(0,-60,11,59,(.88,.57,.56));g.restore()
    grad(0,-35,78,69,(1,.96,.87),(.77,.68,.57))
    grad(-77,65,31,31,(1,.99,.94),(.76,.69,.58))
    for a in [-43,38]:grad(a,116,39,19,(.99,.95,.85),(.69,.60,.48))
    eye(-26,-48,t%4<.12);eye(34,-48,t%4<.12)
    ellipse(9,-18,13,8,(.55,.30,.31));ellipse(9,5,15,3+15*m,(.35,.16,.16))
    for a in [-1,1]:
        for k in range(3):path([(a*28,0),(a*67, k*8-8)],(.46,.40,.34),2)
    g.restore()
def elephant(x,y,t,m):
    g.save();g.translate(x,y)
    ellipse(0,140,180,20,(.26,.39,.20))
    for a in [-95,-30,55,110]:grad(a,85,33,65,(.68,.76,.79),(.36,.48,.56))
    grad(0,5,155,105,(.72,.80,.82),(.39,.52,.60))
    grad(-108,-35,75,93,(.70,.77,.80),(.40,.53,.62))
    ellipse(-120,-32,46,64,(.72,.59,.65))
    grad(-125,-48,80,73,(.76,.83,.85),(.43,.55,.63))
    g.move_to(-176,-18);g.curve_to(-220,35,-188,110,-245,90+10*math.sin(t*3));g.set_line_width(37);g.set_line_cap(c.LINE_CAP_ROUND);rgb((.53,.66,.72));g.stroke()
    eye(-148,-57,t%5<.12);eye(-100,-57,t%5<.12)
    ellipse(-125,-9,17,4+15*m,(.29,.23,.29))
    g.restore()
proc=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(out/'dialogue.wav'),'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',str(out/'Little-Hare-Sinhala.mp4')],stdin=sp.PIPE)
for f in range(math.ceil(duration*FPS)):
    t=f/FPS; mouth={'rabbit':0,'elephant':0}
    for a,b,role,samples in cues:
        if a<=t<b:
            idx=int((t-a)*rate);v=samples[idx:idx+800].astype(float);mouth[role]=min(1,np.sqrt(np.mean(v*v))/3500) if len(v) else 0
    background(t)
    shift=140*max(0,min(1,(t-duration*.5)/(duration*.3)))
    rabbit(650+shift,780,t,mouth['rabbit']);elephant(1190+shift,755,t,mouth['elephant'])
    s.flush();proc.stdin.write(s.get_data())
proc.stdin.close()
assert proc.wait()==0
sp.run(['ffmpeg','-v','error','-i',str(out/'Little-Hare-Sinhala.mp4'),'-f','null','-'],check=True)
