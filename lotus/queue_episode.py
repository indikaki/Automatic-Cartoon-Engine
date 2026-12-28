"""Select the first unrendered script. Receipt IDs are content hashes."""
from pathlib import Path
from hashlib import sha256
import json, os, sys, subprocess
from episodes import ROOT, PLOTS, episode, select

def encode(story):
    return json.dumps(story,sort_keys=True,indent=2,ensure_ascii=False)

def candidates(folder):
    numbers=sorted({int(p.stem) for p in folder.glob("*") if len(p.stem)==3 and p.stem.isascii() and p.stem.isdigit() and p.suffix.lower() in (".txt",".md",".json")})
    for n in numbers:
        yield select(n,folder)
    for i in range(1,len(PLOTS)+1):
        yield episode(i)

def choose(folder,done):
    for story in candidates(folder):
        data=encode(story)
        key=sha256(data.encode()).hexdigest()[:20]
        if key not in done:return key,data
    return None

def main():
    manual=os.getenv("EPISODE","").strip()
    folder=ROOT/"inbox"
    if manual:
        if not manual.isascii() or not manual.isdigit() or not 1<=int(manual)<=999:raise ValueError("Use episode 1..999")
        story=select(int(manual),folder)
        if not story:raise ValueError("No script for this number")
        data=encode(story)
        result=(sha256(data.encode()).hexdigest()[:20],data)
    else:
        done=set()
        if os.environ.get("GITHUB_ACTIONS"):
            # One lightweight tag per completed story persists past artifact expiry.
            tags=subprocess.check_output(["git","tag","--list","lotus-done-*"],text=True)
            done={s.removeprefix("lotus-done-") for s in tags.splitlines()}
        result=choose(folder,done)
    if result:
        key,data=result
        Path("episode.json").write_text(data,encoding="utf8")
        print(json.loads(data).get("title"),key)
    else:print("No new story. Rendering skipped.")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"],"a") as f:
            print("ready="+str(int(bool(result))),file=f)
            if result:print("key="+result[0],file=f)
if __name__=="__main__":main()
