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
        '#include "habitat.hpp"', (ROOT / "habitat.hpp").read_text())


def stage(actor, kind, action, mouth, mode, rescue, number):
    x, y = float(number(actor["x"],-200,1480)), float(number(actor["y"],0,720))
    dx, dy = float(number(actor.get("dx",0),-1000,1000)), float(number(actor.get("dy",0),-720,720))
    scale = float(number(actor.get("scale",1),.1,3))
    start = number(actor.get("start",0),0,120)
    face = number(actor.get("face",-1 if dx<0 else 1),-1,1)
    distance = math.hypot(dx,dy)
    # Assemble the rescue party on foot before the vine is cast.
    if rescue and kind in (0, 2) and not distance and action == 2:
        dx = min(x + 100, 270)
        x -= dx
        distance = abs(dx)
    if mode == 1 and kind == 0 and not distance and action == 0 and x > 400:
        dx = -min(172, 1130 - x) if x < 1130 else 0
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
    elif kind in (3,6):
        duration = max(.45,distance/(465 if kind==3 else 245))
    else:
        duration = max(2,1+math.ceil(distance/(35*scale)))*.235
    return "", f"""if(t>={start}){{
        set_motion({kind},{action},t-{start},{duration},{dx},{dy},{scale},{face});
        world_actor({kind},{x}+({dx})*travel,{y}+({dy})*travel,{scale},t,{mouth},{action});
    }}"""
