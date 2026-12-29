from voiceset import filters
import pathlib, subprocess, wave, unicodedata, math
def speech(text, model, dest):
    if model not in ("ashoka","dilu"): raise ValueError("Unknown voice")
    subprocess.run(["python","-m","piper","-m",f"models/si_LK-{model}-medium.onnx","-f",str(dest)],input=unicodedata.normalize("NFC",text)+"\n",text=True,check=True)
    with wave.open(str(dest)) as w:
        if not w.getnframes(): raise ValueError("Empty speech")
        return w.getnframes()/w.getframerate()
def audio(scene,tmp,i):
    lines=scene.get("dialogue",[])
    parts=[]
    cues=[]
    offset=float(scene.get("lead",0))
    if not 0<=offset<=30: raise ValueError("Invalid lead")
    for j,line in enumerate(lines):
        p=tmp/f"voice-{i}-{j}.wav"
        model,fx=filters(scene,line)
        speech(line["text"],model,p)
        q=tmp/f"normalized-{i}-{j}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(p),"-af",f"{fx},adelay={round(offset*1000) if j==0 else 0},apad=pad_dur=0.28","-ar","48000","-ac","1",str(q)],check=True)
        parts.append(q)
        with wave.open(str(q)) as w: length=w.getnframes()/w.getframerate()
        if j==0: length-=offset
        cues.append((line.get("speaker",""),offset,offset+max(0,length-.28)))
        offset+=length
    if not parts: return None,0,[]
    manifest=tmp/f"audio-{i}.txt"
    manifest.write_text("".join("file '"+str(p)+"'\n" for p in parts))
    dest=tmp/f"speech-{i}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(manifest),"-c","copy",str(dest)],check=True)
    with wave.open(str(dest)) as w: return dest,w.getnframes()/w.getframerate(),cues
