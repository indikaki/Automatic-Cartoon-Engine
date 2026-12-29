import subprocess as sp, json
video = 'Spin-Zone.mp4'
streams = json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
v, a = streams
assert (v['width'],v['height'],v['r_frame_rate'],v['codec_name'],v['nb_frames']) == (1080,1920,'60/1','h264','1122')
assert a['codec_name']=='aac' and abs(float(v['duration'])-float(a['duration']))<1/60
sp.run(['ffmpeg','-v','error','-xerror','-i',video,'-f','null','-'],check=True)
print('Decoded 1122 frames at 1080x1920, 60 fps with AAC audio.')
