import json,subprocess
from pathlib import Path
path=Path(__file__).with_name('Lotus-Lake.mp4')
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
v,a=streams
assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==('h264',1920,1080,'30/1','300')
assert a['codec_name']=='aac' and all(abs(float(s['duration'])-10)<.05 for s in streams)
pixels=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',path,'-vf','fps=2,scale=160:90','-f','rawvideo','-pix_fmt','gray','-'])
frames=[pixels[i:i+14400] for i in range(0,len(pixels),14400)]
assert len(frames)==20 and all(sum(abs(x-y) for x,y in zip(l,r))>1440 for l,r in zip(frames,frames[1:]))
audio=subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',path,'-ar','8000','-ac','1','-f','u8','-'])
assert max(audio)-min(audio)>15
print('PASS: 300 frames, 1080p30, motion and 10 seconds of non-silent AAC')
