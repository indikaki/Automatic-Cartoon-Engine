"""Convert supported scene descriptions into actor layouts; reject unknown assets."""
import re
ALIASES={"human":("මිනිසා","ළමයා","මිනිස්","human","person","boy","girl"),"car":("කාර්","වාහන","car","vehicle"),"bear":("වලසා","බූබූ","bear"),"rabbit":("හාවා","ටිකිරි","rabbit"),"lion":("සිංහයා","රාජා","lion"),"parrot":("ගිරවා","කිකී","parrot"),"deer":("මුව","deer"),"bird":("කුරුල්ලා","bird"),"fish":("මාළු","fish")}
FOREST={"village","city","park","forest_waterfall","waterfall_rocks","forest_mud_pit","forest_sunset"}
def plan(script):
    if not isinstance(script,dict) or not isinstance(script.get("scenes"),list) or not script["scenes"]:
        raise ValueError("Provide a JSON story with a nonempty scenes list")
    names=script.get("characters",{})
    for scene in script["scenes"]:
        visual=scene.get("visual","").lower()
        if "background" not in scene:
            if any(x in visual for x in ("මඩ","mud")): scene["background"]="forest_mud_pit"
            elif any(x in visual for x in ("හවස්","බැස","sunset")): scene["background"]="forest_sunset"
            elif any(x in visual for x in ("නගර","city")): scene["background"]="city"
            elif any(x in visual for x in ("ගමේ","ගමක","ගමක්","village")): scene["background"]="village"
            elif any(x in visual for x in ("උද්‍යාන","park")): scene["background"]="park"
            elif any(x in visual for x in ("දිය ඇල්ල","waterfall","කැලෑ","forest")): scene["background"]="forest_waterfall"
            elif any(x in visual for x in ("lotus","lake","වැව","නෙළුම්")): scene["background"]="lotus_lake"
            else: raise ValueError("Unknown background; add an artwork asset")
        scene.setdefault("duration",max(5,3+sum(len(line["text"].split())/2 for line in scene.get("dialogue",[]))))
        if "actors" in scene: continue
        speakers=[line.get("speaker","") for line in scene.get("dialogue",[])]
        found={}
        for name,kind in names.items():
            if name.lower() in visual or name in speakers: found[name]=kind
        for kind,aliases in ALIASES.items():
            if kind not in found.values() and any(a in visual for a in aliases): found[kind]=kind
        actors=[]
        for i,(name,kind) in enumerate(found.items()):
            if scene["background"] in FOREST:
                if kind not in ("bear","rabbit","lion","parrot","deer","human","car"): raise ValueError("Unsupported forest character: "+kind)
                a={"type":kind,"speaker":name,"x":180+i*min(200,900/max(1,len(found))),"y":250 if kind=="parrot" else 630,"scale":.8 if kind in ("rabbit","parrot") else 1}
                if kind=="human": a["action"]="walk";a["dx"]=150
                if kind=="car": a["action"]="drive";a["dx"]=700;a["y"]=650
                if kind=="parrot": a["dx"]=350
                if kind=="rabbit" and any(x in visual for x in ("පැන","hop")): a["action"]="hop";a["dx"]=100
                if kind in ("bear","lion") and any(x in visual for x in ("අදි","pull")): a["action"]="pull"
                if any(x in visual for x in ("අත්පුඩි","clap")): a["action"]="clap"
            else:
                if kind not in ("bird","fish"): raise ValueError("Unsupported lake character: "+kind)
                a={"type":kind,"x":100+i*200,"y":170 if kind=="bird" else 550,"action":"fly" if kind=="bird" else "jump","speed":215}
            actors.append(a)
        if scene["background"]=="forest_mud_pit" and {"deer","lion","bear"}<=set(found.values()) and any(w in visual for w in ("අදි","pull","බේර","rescue")):
            scene["rescue"]=True
            scene["duration"]=max(20,scene["duration"])
            for a in actors:
                k=a["type"]
                if k in ("lion","bear","deer","rabbit","parrot"):
                    x,y,scale={"lion":(436,645,1.14),"bear":(249,645,1.1),"deer":(844,687,1),"rabbit":(1121,638,.89),"parrot":(695,310,.85)}[k]
                    a.update(x=x,y=y,scale=scale,dx=0,face=-1 if k in ("deer","rabbit") else 1,action="pull" if k in ("lion","bear") else "idle")
        if not actors and any(n not in ("Narrator","කථකයා") for n in speakers): raise ValueError("No supported character matched dialogue")
        scene["actors"]=actors
    return script

import json

def identify(label):
    label=label.casefold()
    return next((kind for kind,words in ALIASES.items()
                 if any(word in label for word in words)),None)

def parse(raw):
    raw=raw.strip()
    if raw.startswith(("{","[")):return json.loads(raw)
    names={}
    scenes=[]
    title=""
    current=None
    for line in raw.splitlines():
        line=re.sub(r"^(?:[-#> ]+|\d+[.)]\s*)","",line.replace("*","").strip()).strip()
        if not line:continue
        if re.match(r"^(දර්ශනය|scene)\s*\d+",line,re.I):
            current={"visual":"","dialogue":[],"lead":1.2}
            scenes.append(current)
            continue
        label,sep,body=line.partition(":")
        label=label.strip()
        body=body.strip()
        if current is None and label.lower() in ("කතාවේ නම","title"):
            title=body
            continue
        if current is None and ("චරිත" in label or label.lower()=="characters"):continue
        name=label.split("(")[0].strip()
        if current is None and sep and "(" in label and not body.startswith(('"','“')):
            kind=identify(label)
            if not kind:raise ValueError("Missing character drawing: "+label)
            names[name]=kind
            continue
        if current is None:
            current={"visual":"","dialogue":[],"lead":1.2}
            scenes.append(current)
        if not sep or label.lower().startswith(("දර්ශනය","visual","action","පසුබිම")):
            current["visual"]+=" "+(body if sep else line)
            continue
        if name.lower() in ("හැමෝම එකට","everyone","all"):name="හැමෝම"
        if name not in ("හැමෝම","Narrator","කථකයා"):
            kind=names.get(name) or identify(label)
            if not kind:raise ValueError("Add a known species in parentheses for "+label)
            names[name]=kind
        if body.startswith("(") and ")" in body:
            stage,body=body.split(")",1)
            current["visual"]+=" "+stage[1:]
        body=body.strip(' “”"')
        if body:current["dialogue"].append({"speaker":name,"text":body,"voice":"ashoka" if names.get(name) in ("lion","bear","rabbit") else "dilu"})
    if not scenes:raise ValueError("Empty script")
    for scene in scenes:
        v=scene["visual"].lower()
        if any(x in v for x in ("මී පැණි","වදය","hive")):scene["background"]="waterfall_rocks"
        if any(x in v for x in ("හැමෝම","everyone")) or any(d["speaker"]=="හැමෝම" for d in scene["dialogue"]):
            scene["visual"]+=" "+" ".join(names)
    return {"title":title,"characters":names,"scenes":scenes}
