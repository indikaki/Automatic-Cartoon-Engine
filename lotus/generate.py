from lips import poses
from artwork import plate, CPP as ARTWORK_CPP
"""Script-driven adapter for the original Lotus Lake renderer. No replacement artwork."""
import json, pathlib, subprocess, tempfile, sys, math, wave, shutil
from voice import audio
from direction import direction
from mix import stereo_atmosphere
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
        review=out.parent/(out.stem+'-voice-review')
        if not frames: review.mkdir(parents=True,exist_ok=True)
        clips=[]
        elapsed_frames=0
        pcm=tmp/"dialogue.pcm"
        pcm.touch()
        for i,scene in enumerate(scenes):
            background=scene.get("background","lotus_lake")
            modes={"forest_waterfall":0,"waterfall_rocks":1,"forest_mud_pit":2,"forest_sunset":3,"village":4,"city":5,"park":6,"coast":7,"castle":8,"moon":9}
            if background!="lotus_lake" and background not in modes: raise ValueError("Unsupported background")
            speech, seconds, cues=(None,0,[]) if frames else audio(scene,tmp,i)
            if not frames:
                for j,line in enumerate(scene.get('dialogue',[])):
                    q=tmp/f'normalized-{i}-{j}.wav'
                    if q.exists(): shutil.copyfile(q,review/q.name)
                (review/f'scene-{i}.json').write_text(json.dumps({'dialogue':scene.get('dialogue',[]),'cues':cues},ensure_ascii=False,indent=2),encoding='utf-8')
                if speech: shutil.copyfile(speech,review/f'speech-{i}.wav')
            duration=max(float(number(scene["duration"],1,120)),seconds+0.5)
            if duration>120: raise ValueError("Scene exceeds 120 seconds")
            duration=round(duration*30)/30
            source=original.replace("i<300","i<"+str(round(duration*30)))
            if background=="lotus_lake" and "actors" in scene:
                source=source.replace("for(int j=0;j<2;j++){D v=t-.32-.89*j;bird(-145+215*v,157+55*sin(v*1.12)+j*47+12*sin(v*3),j?.77:1.03,v+j*.3,j);}","")
                source=source.replace("jump(t-1.85,295,516,.84);jump(t-5.68,524,578,1.16);","")
                # Preserve the original silent lake. Animate only named, speaking actors.
                if frames:cues=preview_dialogue(scene,duration)
                levels,shapes=poses(speech,round(duration*30),cues,scene.get("dialogue",[]))
                if frames:levels=[.5]*len(levels)
                source="double talking=0,lip=0,jaw[]={"+",".join(map(str,levels))+"},shape[]={"+",".join(map(str,shapes))+"};\n"+source
                source=source.replace("14+4*w,30,17","14+4*w+8*talking,30,17+6*talking")
                source=source.replace("B(39,19,33,17,31,9)","B(39+lip,19+7*talking,33-lip,17+7*talking,31,9)")
                birds=[]; fish=[]
                for a in scene["actors"]:
                    x=number(a["x"],-200,1480); y=number(a["y"],0,720); s=number(a.get("scale",1),.1,3)
                    start=number(a.get("start",0),0,duration)
                    active="||".join(f"(t>={begin}&&t<{end})" for name,begin,end in cues if name in (a.get("speaker"),"හැමෝම")) or "false"
                    face=f"talking=({active})?jaw[i]:0;lip=({active})?shape[i]:0;"
                    if a["type"]=="bird" and a.get("action","fly")=="fly":
                        speed=number(a.get("speed",100),-500,500)
                        birds.append(face+f"if(t>={start}) bird({x}+{speed}*(t-{start}),{y}+12*sin(3*(t-{start})),{s},t-{start},{str(bool(a.get('pink',False))).lower()});")
                    elif a["type"]=="fish" and a.get("action","jump")=="jump":
                        fish.append(face+f"jump(t-{start},{x},{y},{s});")
                    else: raise ValueError("Unsupported actor or action")
                source=source.replace("cairo_surface_flush(surf);auto data=", "".join(birds)+"cairo_surface_flush(surf);auto data=")
                source=source.replace("lotus(244,563", "".join(fish)+"lotus(244,563")
            if background in modes:
                mode=modes[background]
                prefix=drawing_source(original)
                art=plate(scene)
                live=mode in (5,7) and not art
                background_draw=f"world_background(clockTime,{mode});"
                if live:
                    prefix+=(ROOT/"tide.hpp").read_text()
                    background_draw="tide::shore(clockTime,"+("true" if mode==5 else "false")+");"
                if art:
                    prefix+=ARTWORK_CPP
                    # Pass the path as a C++ escaped string, never executable script text.
                    background_draw=f"setting={mode};painted_world("+json.dumps(str(art),ensure_ascii=True)+");"
                perches=[]
                rescue="true" if scene.get("rescue") else "false"
                if frames:
                    cues=preview_dialogue(scene,duration)
                framing,track,objects=direction(scene,mode,cues)
                prefix+=(ROOT/"direction.hpp").read_text()+(ROOT/"kite.hpp").read_text()
                moon=bool(track and scene.get("prop")=="firefly")
                if moon:prefix+=(ROOT/"moon.hpp").read_text()
                levels,shapes=poses(speech,round(duration*30),cues,scene.get("dialogue",[]))
                prefix+="\nD shapes[]={"+",".join(map(str,shapes))+"};\n"
                if frames:
                    levels=[.58]*len(levels)
                prefix+="\nD levels[]={"+",".join(map(str,levels))+"};\n"
                cast={"bear":0,"rabbit":1,"lion":2,"parrot":3,"deer":4,"human":5,"car":6,"hermit":7}
                prefix+=(ROOT/"shore.hpp").read_text()
                actors=[]
                target=next((a for a in scene.get("actors",[]) if a["type"]=="hermit"),None)
                if target:
                    x,y,dx,dy=[float(target.get(k,0)) for k in ("x","y","dx","dy")]
                    start=float(target.get("start",0))
                    span=max(.8,math.hypot(dx,dy)/145)
                    background_draw+=f"D run=eased((t-{start})/{span}),cx={x}+({dx})*run,cy={y}+({dy})*run;"
                for a in scene.get("actors",[]):
                    kind=cast[a["type"]]
                    if kind==7:
                        reveal={"hide":"0","peek":"eased((t-.38)/.62)","wave":"1","walk":"1"}[a.get("action","hide")]
                        claw_wave=".5+.5*sin(t*11)" if a.get("action")=="wave" else "0"
                        actors.append(f"hermit(cx,cy,{float(a.get('scale',1))},clockTime,{reveal},4*run*(1-run)*{int(bool(dx or dy))},{claw_wave});")
                        continue
                    action={"idle":0,"hop":1,"pull":2,"clap":3,"walk":4,"drive":4}[a.get("action","idle")]
                    active="||".join(f"(t>={start}&&t<{end})" for speaker,start,end in cues if speaker in (a.get("speaker"),"හැමෝම")) or "false"
                    mouth=f"(({active})?levels[i]:0)"
                    perch, actor = stage(a,kind,action,mouth,mode,rescue=="true",number)
                    kite_scene=bool(track and scene.get("prop")=="kite")
                    if kite_scene and kind==3:
                        perch=""
                        age="t" if scene["beat"]==3 else "2."
                        actor=f"forest_bird(1280,241,930,143,1.03,clockTime,{age},1.38,{mouth});"
                    if moon and kind==3:
                        perch=""
                        age="t" if scene["beat"]==4 else "2."
                        actor=f"forest_bird(1351,296,961,208,1.02,clockTime,{age},1.35,{mouth});"
                    perches.append(perch)
                    focus=""
                    if track and not kite_scene and kind!=3 and scene["beat"] in (1,2,5,6):
                        focus="acting.targetX=ox;acting.targetY=oy;acting.weight=1;"
                        if scene["beat"]==2:focus+="acting.alarm=eased(t/.48);"
                        if scene["beat"] in (5,6):focus+="acting.joy=.68*eased(t/1.9);"
                        b=scene["beat"]
                        right=a.get("face")==-1
                        if b in (5,6) and kind!=4:
                            if scene["prop"]=="mango":
                                reach="eased(t/1.2)" if b==5 else "1"
                                focus+=f"propReach={reach};propHeight=oy;"
                            if scene["prop"]=="ball":
                                reach=("eased(t/1.4)" if right else "0") if b==5 else ("1-eased(t/.62)" if right else "eased(t/1.65)")
                                height="604-38*eased((t-1.62)/.78)" if b==5 else "566"
                                focus+=f"propReach={reach};propHeight={height};"
                            if scene["prop"]=="wings" and right:
                                reach="eased(t/1.4)" if b==5 else "1"
                                focus+=f"propReach={reach};propHeight=514;"
                    if kite_scene and kind!=3:
                        b=scene["beat"]
                        if b in (0,1):
                            focus="acting.targetX=ox;acting.targetY=oy;acting.weight=1;propReach=1;propHeight=522;acting.joy=.55;holdReel=true;"
                        elif b==2:
                            focus+="propReach=1-eased(t/.23);propHeight=522;"
                        elif b>=5:
                            focus="acting.weight=1;acting.targetX=kite.hx;acting.targetY=kite.hy;acting.joy=.74*kite.catchWeight;"
                            if a.get("face")==-1:
                                focus+="propReach=kite.catchWeight;propHeight=524+9*kite.sway*kite.share;"
                            else:
                                focus+="propReach=kite.share;propHeight=503+10*kite.sway;"
                            if b>=6:focus+="acting.targetX=ox;acting.targetY=oy;"
                    if moon and kind!=3:
                        b=scene["beat"]
                        if b not in (4,):
                            focus="acting.targetX=ox;acting.targetY=oy;acting.weight=1;"
                        if b==3 and kind==1:focus+="propReach=eased(t/.48);propHeight=460;"
                        if b==3 and kind==0:focus+="acting.alarm=.68*eased(t/1.8);"
                        if b==6 or b==7:focus+="acting.targetX=610;acting.targetY=194;acting.joy=.72;acting.weight=1;"
                        if b==8:focus+="acting.joy=.76+.22*sin(clockTime*8);"
                    if target:
                        focus+="acting.targetX=cx;acting.targetY=cy-40;acting.weight=1;"
                    actors.append(f"lipForm=({active})?shapes[i]:0;" + attention_track(a, scene, cues) + "holdReel=false;propReach=0;" + focus + actor)
                source=prefix+f"int main(){{P surf=cairo_image_surface_create(1,1920,1080);c=cairo_create(surf);cairo_scale(c,1.5,1.5);for(int i=0;i<{round(duration*30)};i++){{D t=i/30.,u=min(1.,t/{duration});clockTime=({elapsed_frames}+i)/30.;playing={str(bool(track)).lower()};rescue={rescue};{framing}{background_draw}forest_props({mode},clockTime,u);{track}"+"".join(perches+actors)+objects+"vine();foreground(clockTime);cairo_restore(c);cairo_surface_flush(surf);fwrite(cairo_image_surface_get_data(surf),4,1920*1080,stdout);}}"
                if art or live:
                    source=source.replace("vine();foreground(clockTime);","vine();")
            elapsed_frames+=round(duration*30)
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
            speech=stereo_atmosphere(scene,speech,duration,tmp,i)
            # Exactly 1600 samples per frame, with only one AAC priming delay.
            wanted=round(duration*30)*1600
            with wave.open(str(speech),"rb") as audio_file:
                if (audio_file.getframerate(),audio_file.getnchannels(),audio_file.getsampwidth())!=(48000,2,2):
                    raise ValueError("Unexpected mix format")
                samples=audio_file.readframes(wanted)
            with pcm.open("ab") as track_file:
                track_file.write(samples.ljust(wanted*4,b"\0"))
            clips.append(clip)
        if frames:return
        manifest=tmp/"clips.txt"; manifest.write_text("".join("file '"+str(p)+"'\n" for p in clips))
        subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i",str(manifest),"-f","s16le","-ar","48000","-ac","2","-i",str(pcm),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","faststart",str(out)],check=True)
if __name__=="__main__":
    from plan import parse
    render(parse(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8-sig")),pathlib.Path(sys.argv[2]).resolve(),"--frames" in sys.argv)
