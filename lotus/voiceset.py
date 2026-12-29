"""Character direction. All filters are made from bounded numeric presets."""
import hashlib
from math import isfinite

# Model, pitch ratio, delivery speed, presence in dB.
ROLES={
 "human": ("ashoka",1.045,1.01,.4),
 "rabbit": ("dilu",1.095,1.06,1.6),
 "bear": ("ashoka",.94,.96,-1.0),
 "parrot": ("ashoka",1.32,1.12,3.4),
 "lion": ("ashoka",.87,.92,1.5),
 "deer": ("dilu",1.17,1.02,2.1),
 "bright": ("dilu",1.065,1.04,1.8),
 "warm": ("ashoka",.97,.95,-1.1),
 "soft": ("dilu",.96,.94,-1.4),
 "quick": ("ashoka",1.14,1.11,2.0),
 "deep": ("ashoka",.87,.92,1.3),
 "narrator": ("dilu",1.,1.,0.),
}
MOODS={"normal":(1.,1.),"happy":(1.025,1.04),"worried":(1.04,1.045),
       "gentle":(.985,.94),"excited":(1.035,1.065),"curious":(1.02,.975)}
def bounded(x,lo,hi):
    if type(x) not in (int,float) or not isfinite(x) or not lo<=x<=hi:
        raise ValueError(f"Expected a voice control between {lo} and {hi}")
    return x

def profile(scene,line):
    name=line.get("speaker","")
    role=next((a["type"] for a in scene.get("actors",[]) if a.get("speaker")==name), "narrator")
    if name in ("Narrator","කථකයා",""): role="narrator"
    if "style" in line:
        role=line["style"]
        if not isinstance(role,str) or role not in ROLES:raise ValueError("Unknown voice style")
    base=ROLES.get(role)
    if base is None:
        key=hashlib.sha256(str(name).encode()).digest()
        base=("ashoka" if key[0]%2 else "dilu",.93+key[1]/1700,.94+key[2]/1900,0.)
    model,pitch,rate,tone=base
    model=line.get("voice",model)
    if model not in ("dilu","ashoka"):raise ValueError("Unknown voice")
    text=line["text"]
    mood=line.get("mood") or ("worried" if any(w in text for w in ("අයියෝ","බය","හිරවෙ")) else "curious" if "?" in text else "happy" if "!" in text else "normal")
    if mood not in MOODS:raise ValueError("Unknown mood")
    p,r=MOODS[mood]
    return model,bounded(line.get("pitch",pitch),.80,1.4)*p,bounded(line.get("rate",rate),.8,1.3)*r,tone

def filters(scene,line):
    model,pitch,rate,tone=profile(scene,line)
    chain=["aresample=48000",f"asetrate={round(48000*pitch)}","aresample=48000",
           f"atempo={rate/pitch:.6f}","highpass=f=85",f"equalizer=f=2700:t=q:w=1.1:g={tone}",
           "acompressor=threshold=0.14:ratio=2:attack=12:release=120:makeup=1.2",
           "alimiter=limit=0.81:level=0:latency=1"]
    return model,",".join(chain)

def cast_story(script):
    """Apply defaults once per name. Do not change user-supplied line controls."""
    cast=script.get('voice_cast',{})
    if not isinstance(cast,dict):raise ValueError("voice_cast must map character names to options")
    allowed={'studio_role','voice','pitch','rate','mood','style'}
    for name,options in cast.items():
        if not isinstance(options,dict) or set(options)-allowed:
            raise ValueError(f"Bad voice options for {name}")
    for scene in script["scenes"]:
        for line in scene.get("dialogue",[]):
            name=line.get('speaker','')
            if not isinstance(name,str):raise ValueError("Expected a speaker name")
            for k,v in cast.get(name,{}).items():line.setdefault(k,v)
            from studio import CAST
            if not any(k in line for k in ('voice','style','pitch','rate','recording','studio_role')):
                kind=next((a['type'] for a in scene.get('actors',[]) if a.get('speaker')==name),None)
                default={'human':'villager','rabbit':'rabbit','bear':'bear'}.get(kind)
                if name in ('Narrator','කථකයා'): default='narrator'
                if default: line['studio_role']=default
            if 'studio_role' in line and line['studio_role'] not in CAST:
                raise ValueError('Unknown V4 role')
            profile(scene,line)
    return script
