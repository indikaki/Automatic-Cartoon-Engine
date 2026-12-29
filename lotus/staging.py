"""Build movement instructions using only numeric parameters and known actor kinds."""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent


def drawing_source(original):
    source = "double voiceLevel=0,wingFold=0;\n" + original.split("int main(){")[0]
    # Keep lake.cpp intact. Fold the same feather paths on touchdown.
    changes = {
        "14+4*w,30,17": "14+12*voiceLevel,30,17+10*voiceLevel",
        "D f=sin(t*21),w=cos(t*21);":
            "D f=sin(t*21)*(1-wingFold),w=cos(t*21)*(1-wingFold);",
        "1.15*f+.12,far?.87:1);":
            "1.15*f+.12-.45*wingFold,(far?.87:1)*(1-.29*wingFold));",
        ".36-.16*j": "(.36-.16*j)*(1-.54*wingFold)",
        "push(26,-20,.08*w);": "push(26,-20,.08*w+wingFold*(.07+.09*sin(2*t)));",
        ".12+.2*i+w*.08": ".12+.2*i+w*.08-wingFold*(.76+.05*sin(3*t))",
    }
    for old, new in changes.items():
        if source.count(old) != 1:
            raise ValueError("Original bird drawing changed. Check staging.py")
        source = source.replace(old, new)
    forest = (ROOT / "forest.hpp").read_text()
    return source + "\n" + (ROOT / "motion.hpp").read_text().replace("#pragma once", "") + "\n" + forest.replace(
        '#include "habitat.hpp"', (ROOT / "habitat.hpp").read_text()).replace('#include "acting.hpp"', (ROOT / "acting.hpp").read_text())


def stage(actor, kind, action, mouth, mode, rescue, number):
    x, y = float(number(actor["x"],-200,1480)), float(number(actor["y"],0,720))
    dx, dy = float(number(actor.get("dx",0),-1000,1000)), float(number(actor.get("dy",0),-720,720))
    scale = float(number(actor.get("scale",1),.1,3))
    start = number(actor.get("start",0),0,120)
    face = number(actor.get("face",-1 if dx<0 else 1),-1,1)
    distance = math.hypot(dx,dy)
    # Assemble the rescue party on foot before the vine is cast.
    if rescue and kind in (0, 2) and not distance and action == 2:
        # Stagger the two entrances so the shorter bear stride does not
        # overtake the lion. Explicit start times still take precedence.
        if kind == 0 and "start" not in actor:
            start = "0.58"
        dx = min(x + 100, 270)
        x -= dx
        distance = abs(dx)
    if mode == 1 and kind == 0 and not distance and action == 0 and x > 400:
        dx = -min(106, 1130 - x) if x < 1130 else 0
        x -= dx
        distance = abs(dx)
    if kind == 3 and (mode < 4 or mode == 6):
        # Provide headroom for long rabbit ears and leave the hive unobstructed.
        tx = min(1120.,max(160.,x+dx))
        ty = min(143. if mode==0 else 220.,max(135.,y+dy))
        if rescue:
            tx,ty=918.,196.
        if not distance or rescue:
            x,y=(1320. if tx>640 else -40.),142.
        duration=max(.65,math.hypot(tx-x,ty-y)/410)
        # Keep the last approach facing inwards, even from across the frame.
        if (tx-x)*(tx-640) > 0:
            duration += .48
        perch=f"branch({tx},{ty}+39*{scale},t);"
        call=f"forest_bird({x},{y},{tx},{ty},{scale},t,t-{start},{duration},{mouth});"
        return perch,f"if(t>={start}){{{call}}}"
    if action == 1:
        duration = max(1,math.floor(distance/(122*scale)+.5))*.62
    elif kind in (2,4):
        duration=max(1,math.ceil(distance/(46*scale)))*(.42 if kind==2 else .37)
    elif kind in (3,6):
        duration = max(.45,distance/(465 if kind==3 else 245))
    else:
        duration = max(2,1+math.ceil(distance/(35*scale)))*.235
    return "", f"""if(t>={start}){{
        set_motion({kind},{action},t-{start},{duration},{dx},{dy},{scale},{face});
        world_actor({kind},{x}+({dx})*travel,{y}+({dy})*travel,{scale},playing?clockTime:t,{mouth},{action});
    }}"""


def attention_track(actor, scene, cues):
    """Use dialogue timing, not a looping gaze animation. Emit numbers only."""
    cast = scene.get("actors", [])
    lines = scene.get("dialogue", [])
    statements = ["acting={};"]
    for i, (name, start, end) in enumerate(cues):
        if name in ("හැමෝම", "everyone"):
            statements.append(f"acting.cue(t,{float(start)},{float(end)},640,370,true,0,.78);")
            continue
        own = name == actor.get("speaker")
        target = name
        if own:
            neighbours = cues[i+1:i+2] + cues[max(0,i-1):i]
            target = next((n for n, _, _ in neighbours if n not in (name,"හැමෝම")), None)
        other = next((a for a in cast if target and a.get("speaker")==target), None)
        if own and other is None:
            other = next((a for a in cast if a["type"]=="deer"), None) if scene.get("rescue") else None
            if other is None:
                other = next((a for a in cast if a is not actor),actor)
        if other is None:
            continue
        x = float(other["x"]) + float(other.get("dx",0))
        y = float(other["y"]) + float(other.get("dy",0))
        y = min(y,220.) if other["type"]=="parrot" else y-158*float(other.get("scale",1))
        words = lines[i]["text"].lower() if i<len(lines) else ""
        sad = int(any(w in words for w in ("හිරවෙ","මොකක්","අමාරු වෙයි","බය","help","stuck","scared")))
        joy = .58 if any(w in words for w in ("සුබ","ලස්සන","සෙල්ලම්","happy","hooray")) else 0
        statements.append(f"acting.cue(t,{float(start)},{float(end)},{x},{y},{str(own).lower()},{sad},{joy});")
    return "".join(statements)


def preview_dialogue(scene, duration):
    """Approximate cue timing only for the silent still-frame inspection mode."""
    lines = scene.get("dialogue", [])
    if not lines:
        return []
    begin = min(duration * .3, scene.get("lead", 0))
    weights = [max(2, len(line["text"].split())) for line in lines]
    seconds = (duration - begin) / sum(weights)
    cues = []
    for line, weight in zip(lines, weights):
        stop = begin + seconds * weight
        cues.append((line.get("speaker",""), begin, stop - min(.35,(stop-begin)*.12)))
        begin = stop
    return cues


def camera(scene, mode):
    """Conservative crop around the whole group, waiting for the entrances."""
    actors=scene.get("actors",[])
    if not actors or mode>=4 or not scene.get("camera",True):
        return "cairo_save(c);"
    points=[]
    settle=0.
    for a in actors:
        x,y=float(a["x"]),float(a["y"])
        dx,dy=float(a.get("dx",0)),float(a.get("dy",0))
        scale=float(a.get("scale",1))
        distance=math.hypot(dx,dy)
        start=float(a.get("start",0))
        if a["type"]=="parrot":
            x=min(1120.,max(160.,x+dx))
            y=min(143. if mode==0 else 220.,max(135.,y+dy))
            if scene.get("rescue"):
                x,y=918.,196.
            points.append((x-104*scale,y-82*scale,x+104*scale,y+66*scale))
            settle=max(settle,start+max(2.2,distance/410+.5))
        else:
            height={"rabbit":320,"lion":270,"bear":265}.get(a["type"],240)
            points.append((x+dx-120*scale,y+dy-height*scale,x+dx+120*scale,y+dy+31*scale))
            settle=max(settle,start+.56+.235*(1+math.ceil(distance/(35*scale))))
            if a["type"] in ("lion","deer"):
                settle=max(settle,start+.56+.42*math.ceil(distance/(46*scale)))
            if a.get("action")=="hop":
                settle=max(settle,start+.56+max(1,math.floor(distance/(122*scale)+.5))*.62)
    if mode==1:
        points.append((269,238,400,378))
    if scene.get("rescue"):
        points.append((80,155,1180,713))
    if mode==3:
        points.append((485,600,815,711))
    left,top,right,bottom=[f(p[k] for p in points) for k,f in enumerate((min,min,max,max))]
    if left<0 or top<0 or right>1280 or bottom>720:
        return "cairo_save(c);"
    zoom=min(1.23,1280/(right-left+56),720/(bottom-top+42))
    if zoom<=1.005:
        return "cairo_save(c);"
    cx=min(1280-640/zoom,max(640/zoom,(left+right)*.5))
    cy=min(720-360/zoom,max(360/zoom,(top+bottom)*.5))
    return f"""cairo_save(c);
    D blend=eased((t-{settle})/3.0)*(1-eased((u-.81)/.19));
    D zoom=1+blend*{zoom-1};
    cairo_translate(c,blend*{640-zoom*cx},blend*{360-zoom*cy});
    cairo_scale(c,zoom,zoom);"""
