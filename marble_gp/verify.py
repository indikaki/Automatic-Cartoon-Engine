import subprocess as sp, json
video = 'Marble-GP.mp4'
streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
v, a = streams
assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['nb_frames']) == (1080,1920,'60/1','h264','1258')
assert a['codec_name']=='aac' and abs(float(v['duration'])-float(a['duration']))<1/60
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
print('Decoded 1258 frames at 1080x1920, 60 fps with AAC audio.')
# Encoder builds can produce different bitstreams at the same quality.
reference = 'SHA256=01cad659ea0835d7eec8f3d067d5dc60b99d965d5920d1a8de07440b087902c8'
digest = sp.check_output(['ffmpeg','-v','error','-i',video,'-map','0:v','-c','copy','-f','hash','-'],text=True).strip()
print('Video stream',digest,'matches original:',digest==reference)
