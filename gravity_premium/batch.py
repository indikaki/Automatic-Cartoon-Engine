"""Render a daily selection and reject any malformed videos before archiving."""
from pathlib import Path
import json,os,subprocess,sys,time,hashlib
from games import batch
seed=int(os.environ['GAME_SEED'])
selection=batch(seed)
assert len(set(selection))==3
dest=Path('output')
dest.mkdir(exist_ok=True)
print('Games',selection,flush=True)
for i,mode in enumerate(selection):
    key=str(seed*10+i)
    video=Path(f'{mode}-{key}.mp4')
    for attempt in range(1,4):
        try:
            for path in (video,video.with_suffix('.txt')):
                path.unlink(missing_ok=True)
            subprocess.run([sys.executable,str(Path(__file__).with_name('daily.py')),mode],
                           env=dict(os.environ,GAME_SEED=key),check=True)
            video=Path(f'{mode}-{key}.mp4')
            streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
            v,a=streams
            assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1080,1920,'60/1',2160)
            assert a['channels']==2 and abs(float(v['duration'])-float(a['duration']))<.04
            subprocess.run(['ffmpeg','-v','error','-xerror','-i',video,'-map','0:v','-map','0:a','-f','null','-'],check=True)
            if not video.with_suffix('.txt').is_file():
                raise ValueError('Missing caption')
            with video.open('rb') as stream:
                digest=hashlib.file_digest(stream,'sha256').hexdigest()
            for previous in dest.glob('*.mp4'):
                with previous.open('rb') as stream:
                    if hashlib.file_digest(stream,'sha256').hexdigest()==digest:
                        raise ValueError('Duplicate video in batch')
            break
        except (OSError,ValueError,AssertionError,KeyError,subprocess.SubprocessError) as exc:
            print(f'{mode}: attempt {attempt}/3 failed: {exc}',flush=True)
            if attempt==3:
                raise
            time.sleep(5*attempt)
    for path in [video,video.with_suffix('.txt')]:
        path.replace(dest/path.name)
