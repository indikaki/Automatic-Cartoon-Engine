"""Read every story changed by this push, or a manually submitted script."""
import os, pathlib, subprocess, json
from plan import parse,plan
from generate import render

def jobs():
    if os.environ.get("SCRIPT","").strip():
        return [("manual",os.environ["SCRIPT"])]
    before=os.environ.get("BEFORE")
    paths=[]
    if before and before.strip("0"):
        changed=subprocess.check_output(["git","diff","--name-only","-z","--diff-filter=ACMRT",before,"HEAD","--","lotus/stories/"])
        paths=[pathlib.Path(os.fsdecode(x)) for x in changed.split(b'\0') if x]
        paths=[p for p in paths if p.suffix.lower() in (".json",".txt",".md")]
        if not paths and changed:return []
    if not paths:paths=[pathlib.Path("lotus/stories/forest-friends.json")]
    return [(p.name,p.read_text(encoding="utf-8-sig")) for p in paths if p.resolve().is_relative_to(pathlib.Path("lotus/stories").resolve())]

if __name__=="__main__":
    out=pathlib.Path("videos")
    out.mkdir(exist_ok=True)
    queue=jobs()
    for i,(name,raw) in enumerate(queue,1):
        script=plan(parse(raw))
        stem="output" if len(queue)==1 else f"story-{i}"
        print(stem,name,flush=True)
        (out/(stem+".json")).write_text(json.dumps(script,indent=2,ensure_ascii=False))
        movie=out/(stem+".mp4")
        render(script,movie)
        subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(movie),"-f","null","-"],check=True)
        subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_name,width,height,r_frame_rate,duration,nb_frames",str(movie)],check=True)
