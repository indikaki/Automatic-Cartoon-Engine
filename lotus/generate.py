"""Script-driven adapter for the original Lotus Lake renderer. No replacement artwork."""
import json, pathlib, subprocess, tempfile, sys, math
from voice import audio
from direction import direction
from mix import envelope, atmosphere
from plan import plan
from staging import drawing_source, stage, attention_track, camera, preview_dialogue
ROOT=pathlib.Path(__file__).resolve().parent
def number(v,lo,hi):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi: raise ValueError("Invalid numeric parameter")
    return str(float(v))
def render(script,out,frames=False):
    scenes=plan(script)["scenes"]
    if not isinstance(scenes,list) or not scenes: raise ValueError("scenes must be a nonempty list")
    original=(ROOT/"lake.cpp").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        tmp=pathlib.Path(tmp)
        clips=[]
        for i,scene in enumerate(scenes):
            background=scene.get("background","lotus_lake")
            modes={"forest_waterfall":0,"waterfall_rocks":1,"forest_mud_pit":2,"forest_sunset":3,"village":4,"city":5,"park":6}
            if background!="lotus_lake" and background not in modes: raise ValueError("Unsupported background")
            speech, seconds, cues=(None,0,[]) if frames else audio(scene,tmp,i)
            duration=max(float(number(scene["duration"],1,120)),seconds+0.5)
            if duration>120: raise ValueError("Scene exceeds 120 seconds")
            source=original.replace("i<300","i<"+str(round(duration*30)))
            if background=="lotus_lake" and "actors" in scene:
                source=source.replace("for(int j=0;j<2;j++){D v=t-.32-.89*j;bird(-145+215*v,157+55*sin(v*1.12)+j*47+12*sin(v*3),j?.77:1.03,v+j*.3,j);}","")
                source=source.replace("jump(t-1.85,295,516,.84);jump(t-5.68,524,578,1.16);","")
                birds=[]; fish=[]
                for a in scene["actors"]:
                    x=number(a["x"],-200,1480); y=number(a["y"],0,720); s=number(a.get("scale",1),.1,3)
                    start=number(a.get("start",0),0,duration)
                    if a["type"]=="bird" and a.get("action","fly")=="fly":
                        speed=number(a.get("speed",100),-500,500)
                        birds.append(f"if(t>={start}) bird({x}+{speed}*(t-{start}),{y}+12*sin(3*(t-{start})),{s},t-{start},{str(bool(a.get('pink',False))).lower()});")
                    elif a["type"]=="fish" and a.get("action","jump")=="jump":
                        fish.append(f"jump(t-{start},{x},{y},{s});")
                    else: raise ValueError("Unsupported actor or action")
                source=source.replace("cairo_surface_flush(surf);auto data=", "".join(birds)+"cairo_surface_flush(surf);auto data=")
                source=source.replace("lotus(244,563", "".join(fish)+"lotus(244,563")
            if background in modes:
                mode=modes[background]
                prefix=drawing_source(original)
                perches=[]
                rescue="true" if scene.get("rescue") else "false"
                if frames:
                    cues=preview_dialogue(scene,duration)
                framing,track,objects=direction(scene,mode,cues)
                prefix+=(ROOT/"direction.hpp").read_text()
                levels=envelope(speech,round(duration*30))
                if frames:
                    levels=[.58]*len(levels)
                prefix+="\nD levels[]={"+",".join(map(str,levels))+"};\n"
                cast={"bear":0,"rabbit":1,"lion":2,"parrot":3,"deer":4,"human":5,"car":6}
                actors=[]
                for a in scene.get("actors",[]):
                    kind=cast[a["type"]]
                    action={"idle":0,"hop":1,"pull":2,"clap":3,"walk":4,"drive":4}[a.get("action","idle")]
                    active="||".join(f"(t>={start}&&t<{end})" for speaker,start,end in cues if speaker in (a.get("speaker"),"හැමෝම")) or "false"
                    mouth=f"(({active})?levels[i]:0)"
                    perch, actor = stage(a,kind,action,mouth,mode,rescue=="true",number)
                    perches.append(perch)
                    focus=""
                    if track and kind!=3 and scene["beat"] in (1,2,5,6):
                        focus="acting.targetX=ox;acting.targetY=oy;acting.weight=1;"
                        if scene["beat"]==2:focus+="acting.alarm=eased(t/.48);"
                        if scene["beat"] in (5,6):focus+="acting.joy=.68*eased(t/1.9);"
                        if kind!=4 and ((scene["beat"]==1 and scene["prop"]=="kite") or (scene["beat"] in (5,6) and a.get("face")==-1)):
                            height=583 if scene["prop"]=="ball" else 541 if scene["prop"]=="kite" else 514
                            focus+=f"propReach=eased(t/.48);propHeight={height};"
                    actors.append(attention_track(a, scene, cues) + "propReach=0;" + focus + actor)
                source=prefix+f"int main(){{P surf=cairo_image_surface_create(1,1920,1080);c=cairo_create(surf);cairo_scale(c,1.5,1.5);for(int i=0;i<{round(duration*30)};i++){{D t=i/30.,u=min(1.,t/{duration});rescue={rescue};{framing}world_background(t,{mode});forest_props({mode},t,u);{track}"+"".join(perches+actors)+objects+"vine();foreground(t);cairo_restore(c);cairo_surface_flush(surf);fwrite(cairo_image_surface_get_data(surf),4,1920*1080,stdout);}}"
            if frames:
                source=source.replace("int i=0;i<"+str(round(duration*30))+";i++","int i:{"+",".join(str(int(v*duration*30)) for v in [.09,.49,.72,.92])+"}")
            cpp=tmp/"scene.cpp"; cpp.write_text(source)
            exe=tmp/"lake"; clip=tmp/f"{i}.mp4"
            subprocess.run(["g++","-O0" if frames else "-O3",str(cpp),"-l:libcairo.so.2","-o",str(exe)],check=True)
            with subprocess.Popen([str(exe)],stdout=subprocess.PIPE) as p:
                if frames:
                    subprocess.run(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgra","-s","1920x1080","-i","pipe:0","-vf","scale=640:360,tile=2x2",str(out/f"{i}.png")],stdin=p.stdout,check=True)
                    if p.wait(): raise RuntimeError("Renderer failed")
                    continue
                subprocess.run(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgra","-s","1920x1080","-r","30","-i","pipe:0","-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-preset","veryfast",str(clip)],stdin=p.stdout,check=True)
                if p.wait(): raise RuntimeError("Renderer failed")
            speech=atmosphere(scene,speech,duration,tmp,i)
            mixed=tmp/f"mixed-{i}.mp4"
            audio_input=["-i",str(speech)] if speech else ["-f","lavfi","-i","anullsrc=r=48000:cl=mono"]
            subprocess.run(["ffmpeg","-v","error","-y","-i",str(clip),*audio_input,"-map","0:v","-map","1:a","-af","apad","-c:v","copy","-c:a","aac","-ar","48000","-ac","1","-shortest",str(mixed)],check=True)
            clips.append(mixed)
        if frames:return
        manifest=tmp/"clips.txt"; manifest.write_text("".join("file '"+str(p)+"'\n" for p in clips))
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",str(manifest),"-c","copy","-movflags","faststart",str(out)],check=True)
if __name__=="__main__":
    from plan import parse
    render(parse(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig")),pathlib.Path(sys.argv[2]).resolve(),"--frames" in sys.argv)
