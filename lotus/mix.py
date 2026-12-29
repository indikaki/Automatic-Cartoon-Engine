import wave, math, array, random, os

def envelope(path,count):
    if not path:return [0]*count
    result=[]
    with wave.open(str(path)) as f:
        for _ in range(count):
            a=array.array('h',f.readframes(1600))
            rms=math.sqrt(sum(x*x for x in a)/1600)
            result.append(round(min(1,max(0,(rms-65)/1750)),3))
    return result

def atmosphere(scene,speech,duration,tmp,index):
    rate=48000
    rng=random.Random(index)
    dest=tmp/f"sound{index}.wav"
    bed=array.array('h',[0])*round(rate*duration)
    if speech:
        with wave.open(str(speech)) as f:
            dialog=array.array('h',f.readframes(len(bed)))
            bed[:len(dialog)]=dialog
    falls=scene['background'] in ('forest_waterfall','waterfall_rocks')
    coast=scene["background"]=="coast"
    water=0
    for i in range(len(bed)):
        water=.94*water+rng.uniform(-1,1)
        bed[i]=int(.87*bed[i]+water*(105+73*math.sin(i/rate*1.8) if coast else 132 if falls else 35))
    def effect(start,seconds,volume,chirp):
        a=round(start*rate)
        for j in range(min(round(seconds*rate),len(bed)-a)):
            t=j/rate
            v=math.sin(math.tau*(2150*t+2300*t*t)+2*math.sin(53*t)) if chirp else rng.uniform(-1,1)
            env=math.sin(math.pi*t/seconds)**2 if chirp else math.exp(-5*t/seconds)
            bed[a+j]=max(-32767,min(32767,bed[a+j]+int(v*env*volume)))
    if scene.get("prop")=="firefly":
        for n in range(int(duration*2)):
            for j in range(3):
                start=.5*n+j*.061
                for k in range(1870):
                    idx=round(start*rate)+k
                    if idx>=len(bed):break
                    bed[idx]+=int(92*math.sin(math.pi*k/1870)**2*math.sin(math.tau*(3700+47*n)*k/rate))
    for j in range(0 if scene.get("prop")!="firefly" else int(duration),int(duration),6):
        for n in range(3):effect(j+.22*n,.17,770,True)
    if scene.get("prop")=="kite":
        beat=scene.get("beat")
        def rustle(start,length,level,smooth):
            x=0.
            for j in range(round(rate*length)):
                i=round(start*rate)+j
                if i>=len(bed):break
                x=smooth*x+(1-smooth)*rng.uniform(-1,1)
                bed[i]=max(-32767,min(32767,bed[i]+int(level*x*math.sin(math.pi*j/(rate*length))**2)))
        if beat in (0,2,6):
            for n in range(2 if beat==0 else 1):rustle(.69+n*.62,.17,7800,.966)
        if beat==2:rustle(.03,1.52,4900,.935)
        if beat==4:
            for n in range(8):rustle(.38+n*.235,.16,9000,.985)
        if beat in (3,5):
            for n in range(5 if beat==3 else 18):rustle(.06+.299*n,.18,3200,.91)
        if beat==5:
            for a in (1.51,3.68):rustle(a,.12,4900,.8)
    # Match ordinary locomotion timing in staging.py and motion.hpp.
    for actor in scene.get("actors", []):
        kind=actor.get("type")
        action=actor.get("action")
        distance=math.hypot(actor.get("dx",0),actor.get("dy",0))
        scale=actor.get("scale",1)
        start=actor.get("start",0)+.24
        if distance<1 or scene.get("rescue") or scene.get("prop")=="kite":
            continue
        if action=="hop":
            count=max(1,math.floor(distance/(122*scale)+.5))
            for n in range(count):
                effect(start+(n+.85)*.62,.10,1250,False)
        elif action=="walk" and kind in ("human","bear","rabbit","lion","deer"):
            if kind in ("lion","deer"):
                count=max(1,math.ceil(distance/(46*scale)))
                cycle=.42 if kind=="lion" else .37
                for n in range(count*4):
                    effect(start+(n+1)*cycle/4,.055,550,False)
            else:
                count=max(2,1+math.ceil(distance/(35*scale)))
                for n in range(count):
                    effect(start+(n+1)*.235,.075,900,False)
    if scene.get('rescue'):
        for n in range(5):effect(duration*(.54+.048*n),.45,1720,False)
    if any(a.get("action")=="clap" for a in scene.get("actors",[])):
        for n in range(math.ceil(duration*13/math.tau)):
            if n*math.tau/13>duration*.3:effect(n*math.tau/13,.1,2360,False)
    with wave.open(str(dest),'wb') as f:
        f.setparams((1,2,rate,0,'NONE','NONE'));f.writeframes(bed.tobytes())
    return dest

def stereo_atmosphere(scene,speech,duration,tmp,index):
    """Preserve existing effects, center dialogue and add a ducked spatial ambience."""
    if os.environ.get("LOTUS_DIALOGUE_ONLY")=="1":
        voice=array.array('h')
        if speech:
            with wave.open(str(speech)) as f:
                voice.frombytes(f.readframes(round(duration*48000)))
        voice.extend([0]*max(0,round(duration*48000)-len(voice)))
        stereo=array.array('h')
        for v in voice:
            stereo.extend((v,v))
        dest=tmp/f"dry{index}.wav"
        with wave.open(str(dest),"wb") as f:
            f.setparams((2,2,48000,0,"NONE","NONE"))
            f.writeframes(stereo.tobytes())
        return dest
    mono=atmosphere(scene,speech,duration,tmp,index)
    with wave.open(str(mono)) as f:
        base=array.array('h',f.readframes(f.getnframes()))
    rng=random.Random(10000+index)
    voice=array.array('h')
    if speech:
        with wave.open(str(speech)) as f:
            voice.frombytes(f.readframes(len(base)))
    result=array.array('h')
    left=right=0.
    level=0.
    water=scene.get("background") in ("coast","forest_waterfall","waterfall_rocks","lotus_lake")
    for i,s in enumerate(base):
        v=voice[i] if i<len(voice) else 0
        level=max(abs(v),level*.9995)
        duck=1/(1+level/1800)
        left=.97*left+.03*rng.uniform(-1,1)
        right=.97*right+.03*rng.uniform(-1,1)
        t=i/48000
        gain=(120 if water else 0)*duck
        if water: gain*=.75+.25*math.sin(t*1.7)
        center=.87*v+(s-.87*v)*(.08+.92*duck)
        for side in (left,right):
            result.append(max(-30000,min(30000,round(center*.90+gain*side))))
    dest=tmp/f"stereo{index}.wav"
    with wave.open(str(dest),"wb") as f:
        f.setparams((2,2,48000,0,"NONE","NONE"))
        f.writeframes(result.tobytes())
    return dest
