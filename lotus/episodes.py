"""Build original Sinhala shorts or pick the matching numbered inbox script."""
from pathlib import Path
import json, os, sys
from plan import parse, plan

ROOT = Path(__file__).resolve().parent
NAMES = {"rabbit":"ටිකිරි", "bear":"බූබූ", "lion":"රාජා", "deer":"සුදු තිත්", "parrot":"කිකී"}
ROLES = [("rabbit","bear"),("bear","lion"),("rabbit","lion"),("bear","rabbit")]
# Each entry defines a different physical problem and solution.
PLOTS = [
 ("හුළඟට ගිය සරුංගලය","kite",
  "මගේ සරුංගලේ වලාකුළටත් උඩින් යයිද බලමු!",
  "අයියෝ! නූල අතෑරුණා!",
  "කලබල වෙන්න එපා. මට උඩින් ඒක පේනවා!",
  "ඔයා නූල පහළට ගේන්න. මම අල්ලගන්නම්!",
  "මෙන්න නූල! දැන් අපි දෙන්නම අල්ලගෙන යවමු."),
 ("පුංචි බෝලේ ලොකු පිම්ම","ball",
  "මේ බෝලෙ මටත් වඩා උඩ පනිනවා!",
  "අන්න! ඒක වතුරට යනවා!",
  "ගල් දෙක මැද්දෙන් බලන්න. රතු පාටට දිලිසෙන්නේ ඒකයි!",
  "ඔන්න මම මේ පැත්තෙන් නවත්තන්නම්!",
  "හරි! දැන් ඔයාගේ වාරේ. මටත් පාස් කරන්න!"),
 ("අන්තිම අඹ ගෙඩිය","mango",
  "අද ඉදුණු අඹ ගෙඩියක් දැක්කොත් මම තනියම කනවා!",
  "ඕං වැටුණා! ඒත් අර යාළුවත් බඩගින්නේ නේද?",
  "ගහේ තවත් අඹ නෑ. ඔය එක විතරයි.",
  "ඔයා කන්න යාළුවේ. මං හෙට එන්නම්.",
  "ඉන්න! බාගෙ බාගෙ කෑවොත් අපි දෙන්නටම ඇති!"),
 ("පියාඹන මල","wings",
  "අර බලන්න! මලක් පියාඹනවා!",
  "අල්ලන්න ගියාම තවත් ඈතට යනවනේ!",
  "ඒ මලක් නෙවෙයි. සමනලයෙක්! ටිකක් නිශ්ශබ්ද වෙන්න.",
  "හෙමින් අත දික් කරලා බලමුද?",
  "ෂ්! මෙන්න එයා තනියම ළඟට ආවා!"),
]

def episode(index):
    if not 1 <= index <= len(PLOTS)*len(ROLES):
        raise ValueError("No unused built-in episode at this number")
    title,prop,a,b,c,d,e=PLOTS[(index-1)%len(PLOTS)]
    hero,friend=ROLES[(index-1)//len(PLOTS)]
    def actor(k,x,dx=0,face=1,act=None):
        return dict(type=k,speaker=NAMES[k],x=x,y=628,dx=dx,scale=1.13,face=face,
                    action=act or ("hop" if k=="rabbit" and dx else "walk" if dx else "idle"))
    def scout():
        return dict(type="parrot",speaker=NAMES["parrot"],x=1250,y=255,dx=-320,scale=1.03,face=-1)
    scenes=[]
    def beat(label,cast,seconds,speaker=None,text=None,lead=.5,place="forest_waterfall"):
        lines=[] if not speaker else [dict(speaker=NAMES[speaker],text=text,voice="ashoka" if speaker in ("bear","lion") else "dilu")]
        scenes.append(dict(visual=label,actors=cast,duration=seconds,dialogue=lines,lead=lead,
                           background=place,prop=prop,beat=len(scenes),directed=True))
    beat("කැලෑවට පැමිණීම",[actor(hero,131,309)],3.45)
    beat("සෙල්ලම",[actor(hero,440)],4,hero,a)
    beat("අනපේක්ෂිත සිදුවීම",[actor(hero,440,138)],3.2,hero,b,1.25)
    beat("කිකී අත්තට පැමිණ හෝඩුවාවක් දෙයි",[actor(hero,578),scout()],4.6,"parrot",c,1.64)
    beat("යාළුවා උදව්වට එයි",[actor(hero,578),actor(friend,1173,-259,-1)],4.3,friend,d,2.3)
    beat("එකට විසඳුම සොයති",[actor(hero,578),actor(friend,914,0,-1)],3.2)
    beat("සතුට බෙදාගනිති",[actor(hero,578),actor(friend,914,0,-1)],4,hero,e)
    beat("හිරු බැස යද්දී යාළුවෝ සතුට සමරති",[actor(hero,465,0,1,"clap"),actor(friend,795,0,-1,"clap"),scout()],3.8,place="forest_sunset")
    if prop=="kite":
        scenes[5]["duration"]=5.8
        scenes[6]["actors"][0]=actor(hero,578,110)
        scenes[6]["lead"]=1.93
        scenes[7]["actors"]=[actor(hero,688),actor(friend,914,0,-1)]
        for i in (4,5,6,7):
            if i!=5:
                scenes[i]["actors"].append(dict(scout(),x=930,dx=0))
        scenes[5]["visual"]="කිකී නූල පාදවලින් අල්ලා පහළට ගෙනෙයි. යාළුවා එය අල්ලයි."
    return plan(dict(title=title,episode=index,scenes=scenes))

def select(index, folder):
    files=sorted(p for p in folder.glob(f"{index:03d}.*") if p.suffix.lower() in {".txt",".md",".json"})
    if len(files)>1: raise ValueError("Use one script per episode number")
    if files:
        if files[0].is_symlink(): raise ValueError("No symlinks in inbox")
        script=plan(parse(files[0].read_text(encoding="utf-8-sig")))
        for s in script["scenes"]:s["directed"]=True
        return script
    return episode(index) if index<=len(PLOTS)*len(ROLES) else None

if __name__=="__main__":
    index=int(sys.argv[1])
    if not 1<=index<=999:raise ValueError("Episode must be 1 to 999")
    script=select(index,ROOT/"inbox")
    if script:
        Path("episode.json").write_text(json.dumps(script,ensure_ascii=False,indent=2),encoding="utf8")
        print(index,script.get("title"),len(script["scenes"]))
    else: print("No new script. Skipping the render.")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:print("ready="+str(int(bool(script))),file=f)
