from pathlib import Path
import subprocess as sp, json, shutil
def probe(p):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,duration,nb_frames,width,height','-of','json',str(p)]))['streams']
folder=Path('deliver-v2')
master=folder/'The Sky Is Open.mov'
copy=folder/'The Sky Is Open - 1080p.mp4'
assert probe(master)[0]['nb_frames']=='7896'
assert shutil.disk_usage('.').free>12e9 and sum(p.stat().st_size for p in Path('.').rglob('*') if p.is_file())<10.5e9
sp.run(['ffmpeg','-y','-v','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',master,'-vf','scale_cuda=1920:1080:interp_algo=lanczos','-c:v','h264_nvenc','-preset','p5','-cq','18','-b:v','13M','-maxrate','24M','-bufsize','36M','-c:a','aac','-b:a','320k','-movflags','+faststart',copy],check=True)
streams=probe(copy)
print(streams)
assert all(float(x['duration'])==263.2 for x in streams) and int(streams[0]['nb_frames'])==7896
print(sum(p.stat().st_size for p in Path('.').rglob('*') if p.is_file()),shutil.disk_usage('.').free)
