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
            elif any(x in visual for x in ("ගම","village")): scene["background"]="village"
            elif any(x in visual for x in ("උද්‍යාන","park")): scene["background"]="park"
            elif any(x in visual for x in ("දිය ඇල්ල","waterfall","කැලෑ","forest")): scene["background"]="forest_waterfall"
            elif any(x in visual for x in ("lotus","lake","වැව","නෙළුම්")): scene["background"]="lotus_lake"
            else: raise ValueError("Unknown background; add an artwork asset")
        scene.setdefault("duration",max(5,3+sum(len(line["text"].split())/2 for line in scene.get("dialogue",[]))))
        if "actors" in scene: continue
        speakers=[line.get("speaker","") for line in scene.get("dialogue",[])]
        found={}
        for name,kind in names.items():
            if name in visual or name in speakers: found[name]=kind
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
        if not actors and speakers: raise ValueError("No supported character matched dialogue")
        scene["actors"]=actors
    return script
