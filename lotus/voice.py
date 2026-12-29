from voiceset import filters
import sys
import pathlib, subprocess, wave, unicodedata, math
def speech(text, model, dest):
    if model not in ("ashoka","dilu"): raise ValueError("Unknown voice")
    subprocess.run([sys.executable,"-m","piper","-m",f"models/si_LK-{model}-medium.onnx","-f",str(dest)],input=unicodedata.normalize("NFC",text)+"\n",text=True,check=True)
    with wave.open(str(dest)) as w:
        if not w.getnframes(): raise ValueError("Empty speech")
        return w.getnframes()/w.getframerate()
RECORDINGS=pathlib.Path(__file__).resolve().parent/"recordings"
def recording(filename):
    if not isinstance(filename,str) or not filename.endswith(".wav") or pathlib.Path(filename).name!=filename or "\\" in filename:
        raise ValueError("Use a single WAV filename")
    path=RECORDINGS/filename
    if RECORDINGS.is_symlink() or path.is_symlink() or not path.is_file():
        raise ValueError("Missing recording in lotus/recordings")
    with wave.open(str(path)) as f:
        if not 0<f.getnframes()/f.getframerate()<=120 or f.getnchannels() not in (1,2):
            raise ValueError("Use a mono or stereo WAV under two minutes")
    return path

def audio(scene,tmp,i):
    lines=scene.get("dialogue",[])
    parts=[]
    cues=[]
    offset=float(scene.get("lead",0))
    if not 0<=offset<=30: raise ValueError("Invalid lead")
    for j,line in enumerate(lines):
        p=tmp/f"voice-{i}-{j}.wav"
        model,fx=filters(scene,line)
        if "recording" in line:
            p=recording(line["recording"])
            fx="aresample=48000,highpass=f=65,alimiter=limit=0.85:level=0:latency=1"
        else:
            if "studio_role" in line:
                from studio import render_line
                render_line(line,p)
                fx="aresample=48000,highpass=f=65,alimiter=limit=0.85:level=0:latency=1"
            else:
                speech(line["text"],model,p)
            # Trim synth padding, preserving internal pauses and quiet consonants.
            fx="silenceremove=start_periods=1:start_duration=0.016:start_threshold=-54dB:start_silence=0.055,areverse,silenceremove=start_periods=1:start_duration=0.016:start_threshold=-54dB:start_silence=0.09,areverse,"+fx
        q=tmp/f"normalized-{i}-{j}.wav"
        subprocess.run(["ffmpeg","-v","error","-y","-f","wav","-i",str(p),"-af",f"{fx},adelay={round(offset*1000) if j==0 else 0},apad=pad_dur=0.28","-ar","48000","-ac","1",str(q)],check=True)
        parts.append(q)
        with wave.open(str(q)) as w: length=w.getnframes()/w.getframerate()
        if j==0: length-=offset
        if length<=.30: raise ValueError("No audible dialogue after trimming")
        cues.append((line.get("speaker",""),offset,offset+max(0,length-.28)))
        offset+=length
    if not parts: return None,0,[]
    manifest=tmp/f"audio-{i}.txt"
    manifest.write_text("".join("file '"+str(p)+"'\n" for p in parts))
    dest=tmp/f"speech-{i}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",str(manifest),"-c","copy",str(dest)],check=True)
    with wave.open(str(dest)) as w: return dest,w.getnframes()/w.getframerate(),cues
