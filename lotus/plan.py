from voiceset import cast_story
from artwork import plate
from editorial import review
"""Convert supported scene descriptions into actor layouts; reject unknown assets."""
import json
import math
import re
ALIASES={"human":("මිනිසා","ළමයා","මිනිස්","human","person","boy","girl"),"car":("කාර්","වාහන","car","vehicle"),"bear":("වලසා","බූබූ","bear"),"rabbit":("හාවා","ටිකිරි","rabbit"),"lion":("සිංහයා","රාජා","lion"),"parrot":("ගිරවා","කිකී","parrot"),"deer":("මුව","deer"),"bird":("කුරුල්ලා","bird"),"fish":("මාළු","fish")}
FOREST={"coast","castle","moon","village","city","park","forest_waterfall","waterfall_rocks","forest_mud_pit","forest_sunset"}
def matches(words, text):
    return any((re.search(r"(?<![a-z])" + re.escape(w) + r"(?:s|es|ing|ed)?(?![a-z])", text)
                if w.isascii() else w in text) for w in words)


def movement_clause(visual, name, kind):
    # Avoid leaking one character's direction into another clause.
    parts = re.split(r"[.,;!\n]|\b(?:while|then)\b", visual)
    options = [p for p in parts if matches([name.lower()], p)]
    if not options:
        options = [p for p in parts if matches(ALIASES.get(kind, ()), p)]
    return " ".join(options) if options else visual


def direct_generated(scene, previous):
    """Stage automatically inferred casts, without changing explicit choreography."""
    if scene["background"] == "lotus_lake" or scene.get("rescue"):
        return
    actors=scene.get("actors",[])
    ground=[a for a in actors if a["type"] in ("bear","rabbit","lion","deer","human")]
    old={a.get("speaker"):a for a in previous.get("actors",[])} if previous and previous["background"]==scene["background"] else {}
    for a in ground:
        p=old.get(a.get("speaker"))
        if p and p["type"]==a["type"]:
            a["x"]=max(150,min(1130,p["x"]+p.get("dx",0)))
            a["y"]=max(0,min(720,p["y"]+p.get("dy",0)))
        if "dx" in a:
            a["dx"]=max(150-a["x"],min(1130-a["x"],a["dx"]))
    speakers=[l.get("speaker") for l in scene.get("dialogue",[])]
    for a in ground:
        others=[b for b in ground if b is not a]
        if not others: continue
        target=next((b for b in others if b.get("speaker") in speakers),others[0])
        gap=target["x"]-a["x"]
        if abs(gap)>1 and not a.get("dx"):
            a["face"]=1 if gap>0 else -1
        # Only approach when the script explicitly calls for it.
        clause=movement_clause(scene.get("visual","").lower(),a.get("speaker",""),a["type"])
        if a.get("action","idle")=="idle" and any(w in clause for w in ("approach","ළඟට ගිහින්","ළඟට එන")) and abs(gap)>230:
            a["action"]="hop" if a["type"]=="rabbit" else "walk"
            a["dx"]=(1 if gap>0 else -1)*min(140,abs(gap)-230)

def plan(script):
    if not isinstance(script,dict) or not isinstance(script.get("scenes"),list) or not script["scenes"]:
        raise ValueError("Provide a JSON story with a nonempty scenes list")
    names=script.get("characters",{})
    if not isinstance(names, dict): raise ValueError("characters must map names to species")
    previous = None
    previous_scene = None
    for idx, scene in enumerate(script["scenes"], 1):
        if not isinstance(scene, dict): raise ValueError(f"Scene {idx} must be an object")
        visual=(scene.get("heading","")+" "+scene.get("visual","")).lower()
        if "background" not in scene:
            if any(x in visual for x in ("මී පැණි","වදය","hive")): scene["background"]="waterfall_rocks"
            elif any(x in visual for x in ("මඩ","mud")): scene["background"]="forest_mud_pit"
            elif any(x in visual for x in ("හවස්","බැස","sunset")): scene["background"]="forest_sunset"
            elif any(x in visual for x in ("beach","coast","වෙරළ")): scene["background"]="coast"
            elif any(x in visual for x in ("castle","මාලිගා")): scene["background"]="castle"
            elif any(x in visual for x in ("moon surface","lunar","සඳ මතුපිට")): scene["background"]="moon"
            elif any(x in visual for x in ("නගර","city")): scene["background"]="city"
            elif any(x in visual for x in ("ගමේ","ගමක","ගමක්","ගම්මාන","village")): scene["background"]="village"
            elif any(x in visual for x in ("උද්‍යාන","park")): scene["background"]="park"
            elif any(x in visual for x in ("දිය ඇල්ල","දියඇල්ල","waterfall","කැලෑ","කැලේ","වනාන්තර","forest","jungle")): scene["background"]="forest_waterfall"
            elif any(x in visual for x in ("lotus","lake","වැව","නෙළුම්")): scene["background"]="lotus_lake"
            elif previous and not visual.strip(): scene["background"]=previous
            else: raise ValueError(f"Scene {idx}: specify a supported background")
        previous = scene["background"]
        if scene.get("shot","wide") not in ("wide","pair","detail","left","right"):
            raise ValueError(f"Scene {idx}: unknown painted shot")
        if not isinstance(scene.get("dialogue", []), list):
            raise ValueError(f"Scene {idx}: dialogue must be a list")
        for line in scene.get("dialogue", []):
            if not isinstance(line, dict) or not isinstance(line.get("text"), str) or not line["text"].strip():
                raise ValueError(f"Scene {idx}: empty dialogue")
            if line.get("voice", "dilu") not in ("ashoka","dilu"):
                raise ValueError(f"Scene {idx}: expected ashoka or dilu")
        scene.setdefault("duration",max(5,3+sum(len(line["text"].split())/2 for line in scene.get("dialogue",[]))))
        if "actors" in scene:
            previous_scene = scene
            continue
        speakers=[line.get("speaker","") for line in scene.get("dialogue",[])]
        found={}
        for name,kind in names.items():
            if matches([name.lower()], visual) or name in speakers: found[name]=kind
        for speaker in speakers:
            if speaker not in found and speaker not in ("", "Narrator", "කථකයා", "හැමෝම"):
                kind = identify(speaker)
                if not kind: raise ValueError(f"Scene {idx}: unknown speaker {speaker}")
                found[speaker] = kind
        for kind,aliases in ALIASES.items():
            if kind == "bird" and "parrot" in found.values() and scene["background"] in FOREST:
                continue
            if kind not in found.values() and matches(aliases, visual): found[kind]=kind
        if scene["background"] in FOREST:
            found = {n: ("parrot" if k == "bird" else k) for n,k in found.items()}
        else:
            found = {n: ("bird" if k == "parrot" else k) for n,k in found.items()}
        actors=[]
        for i,(name,kind) in enumerate(found.items()):
            if scene["background"] in FOREST:
                if kind not in ("bear","rabbit","lion","parrot","deer","human","car","hermit"): raise ValueError("Unsupported forest character: "+kind)
                a={"type":kind,"speaker":name,"x":180+i*min(200,900/max(1,len(found))),"y":250 if kind=="parrot" else 630,"scale":.8 if kind in ("rabbit","parrot") else 1}
                clause=movement_clause(visual,name,kind)
                walking=any(w in clause for w in ("ඇවිද","යනවා","walk"))
                hopping=kind=="rabbit" and any(w in clause for w in ("පැන","පනි","hop","jump"))
                if (walking or hopping) and kind in ("bear","rabbit","lion","deer","human"):
                    left="වමට" in clause or "left" in clause
                    away=any(w in clause for w in ("away","ඈතට","පිටුපසට"))
                    toward=any(w in clause for w in ("toward","ඉස්සරහට","ළඟට එන"))
                    a["action"]="hop" if hopping else "walk"
                    if away or toward:
                        a["y"]=625 if away else 515
                        a["dy"]=-110 if away else 110
                        a["dx"]=0
                    if left or "right" in clause or "දකුණට" in clause or not (away or toward):
                        length=185 if hopping else 240
                        if left:
                            a["x"]=max(a["x"],length+155)
                            a["dx"]=-length
                        else:
                            a["dx"]=min(length,1120-a["x"])
                if kind=="car": a["action"]="drive";a["dx"]=min(700,1140-a["x"]);a["y"]=650
                if kind=="parrot": a["dx"]=min(350,1130-a["x"])
                if kind in ("bear","lion") and any(x in visual for x in ("අදි","pull")): a["action"]="pull"
                if any(x in visual for x in ("අත්පුඩි","clap")): a["action"]="clap"
            else:
                if kind not in ("bird","fish"): raise ValueError("Unsupported lake character: "+kind)
                a={"type":kind,"speaker":name,"x":100+i*200,"y":170 if kind=="bird" else 550,"action":"fly" if kind=="bird" else "jump","speed":215}
            actors.append(a)
        if scene["background"]=="forest_mud_pit" and {"deer","lion","bear"}<=set(found.values()) and any(w in visual for w in ("අදි","pull","බේර","rescue")):
            scene["rescue"]=True
            scene["duration"]=max(20,scene["duration"])
            for a in actors:
                k=a["type"]
                if k in ("lion","bear","deer","rabbit","parrot"):
                    x,y,scale={"lion":(436,645,1.14),"bear":(249,645,1.1),"deer":(844,687,1),"rabbit":(1121,638,.89),"parrot":(695,310,.85)}[k]
                    a.update(x=x,y=y,scale=scale,dx=0,face=-1 if k in ("deer","rabbit") else 1,action="pull" if k in ("lion","bear") else "idle")
        if not actors and any(n not in ("","Narrator","කථකයා") for n in speakers): raise ValueError("No supported character matched dialogue")
        if actors or previous != "lotus_lake":
            scene["actors"]=actors
        direct_generated(scene, previous_scene)
        previous_scene = scene
    for idx, scene in enumerate(script["scenes"], 1):
        validate(scene, idx)
    script = cast_story(script)
    for scene in script['scenes']:
        plate(scene)
    if script.get('editorial_review'):
        issues = review(script)
        if issues: raise ValueError('; '.join(issues))
    return script

def identify(label):
    label=label.casefold()
    return next((kind for kind,words in ALIASES.items()
                 if matches(words, label)),None)

def parse(raw):
    raw=raw.strip()
    if raw.startswith(("{","[")):return json.loads(raw)
    names={}
    scenes=[]
    title=""
    current=None
    roster=False
    for line in raw.splitlines():
        line=re.sub(r"^(?:[-#> ]+|\d+[.)]\s*)","",line.replace("*","").strip()).strip()
        if not line:continue
        if re.match(r"^(දර්ශනය|scene)\s*\d+",line,re.I):
            heading = line.partition(":")[2].strip()
            current={"visual":"","dialogue":[],"lead":1.2,"heading":heading}
            roster=False
            scenes.append(current)
            continue
        label,sep,body=line.partition(":")
        label=label.strip()
        body=body.strip()
        if current is None and label.lower() in ("කතාවේ නම","title"):
            title=body
            continue
        if current is None and (label.startswith("චරිත") or label.lower().startswith("characters")):
            roster=True
            continue
        name=label.split("(")[0].strip()
        if roster and sep and "(" in label:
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
        if name.lower()=="narrator":name="Narrator"
        if name.lower() in ("හැමෝම එකට","everyone","all"):name="හැමෝම"
        if name not in ("හැමෝම","Narrator","කථකයා"):
            kind=names.get(name) or identify(label)
            if not kind:raise ValueError("Add a known species in parentheses for "+label)
            names[name]=kind
        if body.startswith("(") and ")" in body:
            stage,body=body.split(")",1)
            current["visual"]+=" "+stage[1:]
        body=body.strip(' “”"')
        if body:current["dialogue"].append({"speaker":name,"text":body})
    if not scenes:raise ValueError("Empty script")
    for scene in scenes:
        if not scene["visual"].strip():
            scene["visual"]=scene.get("heading", "")
        v=scene["visual"].lower()
        if any(x in v for x in ("මී පැණි","වදය","hive")):scene["background"]="waterfall_rocks"
        if any(x in v for x in ("හැමෝම","everyone")) or any(d["speaker"]=="හැමෝම" for d in scene["dialogue"]):
            scene["visual"]+=" "+" ".join(names)
    return {"title":title,"characters":names,"scenes":scenes}


def validate(scene, index):
    def fail(reason):
        raise ValueError(f"Scene {index}: {reason}")

    def bounded(value, lo, hi, field):
        if type(value) not in (float, int) or not lo <= value <= hi or not math.isfinite(value):
            fail(f"{field} must be between {lo} and {hi}")

    lake = scene["background"] == "lotus_lake"
    if not lake and scene["background"] not in FOREST:
        fail("unknown background " + str(scene["background"]))
    bounded(scene["duration"], 1, 120, "duration")
    bounded(scene.get("lead", 0), 0, 30, "lead")
    actors = scene.get("actors", [])
    if not isinstance(actors, list):
        fail("actors must be a list")
    types = set()
    for a in actors:
        if not isinstance(a, dict):
            fail("invalid actor")
        kind = a.get("type")
        if lake:
            action = {"bird":"fly", "fish":"jump"}.get(kind)
            if not action or a.get("action", action) != action:
                fail("choose bird/fly or fish/jump for Lotus Lake")
            bounded(a.get("speed", 100), -500, 500, "speed")
        else:
            if kind not in ("bear","rabbit","lion","parrot","deer","human","car","hermit"):
                fail("unsupported actor " + str(kind))
            if kind=="hermit":
                if a.get("action","hide") not in ("hide","peek","wave","walk") or kind in types:
                    fail("use one hermit with hide, peek, wave or walk")
            elif a.get("action","idle") not in ("idle","hop","pull","clap","walk","drive"):
                fail("unsupported action " + str(a["action"]))
            if type(a.get("face",1)) not in (int,float) or a.get("face",1) not in (-1,1):
                fail("face must be 1 or -1")
            bounded(a.get("dx", 0), -1000, 1000, "dx")
            bounded(a.get("dy", 0), -720, 720, "dy")
        types.add(kind)
        bounded(a.get("x"), -200, 1480, "x")
        bounded(a.get("y"), 0, 720, "y")
        bounded(a.get("scale", 1), .1, 3, "scale")
        bounded(a.get("start", 0), 0, scene["duration"], "start")
    if scene.get("rescue") and (scene["background"] != "forest_mud_pit" or
                                not {"lion","bear","deer"} <= types):
        fail("rescue needs lion, bear and deer at the mud pit")
