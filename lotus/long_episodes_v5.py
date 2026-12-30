"""V5: expand original episodes into longer, continuous story journeys."""
import copy, json, argparse
from pathlib import Path
from episodes import episode
from plan import plan

def build(index):
    if 1 <= index <= 5:
        from real_stories_v5 import build_real
        return plan(build_real(index))
    story=episode(index)
    scenes=[]
    for i,s in enumerate(story["scenes"]):
        if i in (0,4,7):
            for j in range(3):
                actors=[]
                for k,a in enumerate(s["actors"]):
                    if a["type"] not in ("bear","rabbit","lion","deer","human"): continue
                    actors.append(dict(type=a["type"],speaker=a["speaker"],x=160+k*180,y=628,scale=a.get("scale",1),face=1,action="walk",dx=850-k*180))
                if actors:
                    scenes.append(dict(background=["forest_waterfall","park","forest_waterfall"][j],visual="යාළුවෝ මඟ දිගේ ඇවිද යති.",duration=12,lead=0,actors=actors,dialogue=[],directed=True,shot="wide"))
        scenes.append(copy.deepcopy(s))
    story["scenes"]=scenes
    return plan(story)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--count",type=int,default=5,choices=range(1,17))
    p.add_argument("--output",default="v5-stories")
    args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    for i in range(1,args.count+1):
        story=build(i)
        (out/f"episode-{i:03}.json").write_text(json.dumps(story,ensure_ascii=False,indent=2),encoding="utf8")
        print(i,len(story["scenes"]),sum(s["duration"] for s in story["scenes"]))
