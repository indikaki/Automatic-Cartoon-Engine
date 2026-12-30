"""Lotus adapter for Voice Studio V4. The public runner carries no private sources."""
import importlib.util
import os
import subprocess
import unicodedata
import wave
from pathlib import Path

# (voice, semitones, rate, delivery) from the reviewed cartoon cast.
CAST = {
    'son': ('ashoka', 4.5, 1.05, 'happy'),
    'rabbit': ('dilu', 3.1, 1.03, 'happy'),
    'bear': ('ashoka', -3.6, .88, 'calm'),
    'narrator': ('dilu', -1.8, 1.06, 'storytelling'),
    'villager': ('ashoka', .1, 1.01, 'neutral'),
}
TIMING = {'happy':(.92,.16),'question':(1.04,.25),'storytelling':(.96,.20),
          'neutral':(1.,.23),'calm':(1.08,.28),'fear':(1.08,.30),'excited':(.92,.16)}

def settings(role, text, mood):
    model, shift, speed, style = CAST[role]
    style = {'worried':'fear','gentle':'calm','excited':'excited'}.get(mood,style)
    if text.rstrip().endswith('?'):
        style='question'
    return model,shift,speed,style

def render_line(line, path):
    role=line['studio_role']
    text=unicodedata.normalize('NFC',line['text']).strip()
    model,shift,speed,style=settings(role,text,line.get('mood'))
    models=Path(os.environ.get('CARTOON_VOICE_STUDIO_MODELS','models')).resolve()
    source=models/f'si_LK-{model}-medium.onnx'
    # Load only an operator-specified installation, never a path from a story.
    core=os.environ.get('LOTUS_V4_CORE')
    if os.environ.get('LOTUS_REQUIRE_NATIVE_V4') == '1' and not core:
        raise RuntimeError('Native V4 required: configure LOTUS_V4_CORE before rendering')
    if core:
        spec=importlib.util.spec_from_file_location('voice_studio_v4',core)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.PRESETS.update(TIMING)
        module.synthesize(text,source,path,style,speed,shift,role)
    else:
        # Portable inference using V4 timing before pitch conversion. Do not
        # apply a second tempo or mood filter in the final dialogue mixer.
        if any(c.isdigit() for c in text):
            raise ValueError('Write numbers as spoken Sinhala for portable V4')
        length,pause=TIMING[style]
        ratio=2**(shift/12)
        raw=path.with_suffix('.raw.wav')
        from piper.voice import PiperVoice
        from piper.config import SynthesisConfig
        voice=PiperVoice.load(str(source))
        rate=voice.config.sample_rate
        config=SynthesisConfig(length_scale=length*ratio/speed)
        # Pause lengths must be whole mono s16 samples. A single odd byte
        # between sentences shifts every following sample into static.
        clean=raw
        write_chunks(clean,voice.synthesize(text,syn_config=config),rate,pause*ratio)
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(clean),'-af',
                        f'asetrate={round(rate*ratio)},aresample={rate}:osf=flt,volume=0.65,alimiter=limit=0.85:level=false','-c:a','pcm_s16le',str(path)],check=True)
    import array, math
    with wave.open(str(path)) as w:
        pcm=array.array('h',w.readframes(w.getnframes()))
        if w.getsampwidth()!=2 or w.getnchannels()!=1 or len(pcm)<.15*w.getframerate():
            raise ValueError('Expected audible mono V4 speech')
        rms=math.sqrt(sum(x*x for x in pcm)/len(pcm))
        if rms<12 or sum(abs(x)>=32760 for x in pcm)>=.02*len(pcm):
            raise ValueError(f'Silent or clipped V4 speech: role={role}, rms={rms:.1f}, clipped={sum(abs(x)>=32760 for x in pcm)/len(pcm):.3%}')
    print('V4', 'native' if core else 'portable', role, model, style, round(rms),flush=True)


def write_chunks(path,chunks,rate,pause):
    gap=b'\x00\x00'*round(rate*pause)
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,rate,0,'NONE','NONE'))
        written=False
        for chunk in chunks:
            pcm=chunk.audio_int16_bytes
            if (chunk.sample_rate,chunk.sample_width,chunk.sample_channels)!=(rate,2,1) or len(pcm)%2:
                raise ValueError('Invalid Piper sentence format or partial PCM sample')
            if not pcm:
                continue
            if written:
                out.writeframesraw(gap)
            out.writeframesraw(pcm)
            written=True
        if not written:
            raise ValueError('No speech from Piper')
