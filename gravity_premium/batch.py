"""Render a daily selection and reject any malformed videos before archiving."""
from pathlib import Path
import json,os,subprocess,sys
from games import batch
seed=int(os.environ['GAME_SEED'])
selection=batch(seed)
assert len(set(selection))==3
dest=Path('output')
dest.mkdir(exist_ok=True)
print('Games',selection,flush=True)
for i,mode in enumerate(selection):
    key=str(seed*10+i)
    subprocess.run([sys.executable,str(Path(__file__).with_name('daily.py')),mode],
                   env=dict(os.environ,GAME_SEED=key),check=True)
    video=Path(f'{mode}-{key}.mp4')
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
    v,a=streams
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'60/1',2160)
    assert a['channels']==2 and abs(float(v['duration'])-float(a['duration']))<.04
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',video,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    for path in [video,video.with_suffix('.txt')]:
        path.replace(dest/path.name)
