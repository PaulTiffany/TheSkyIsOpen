from pathlib import Path
import hashlib,subprocess as sp,glob,json,wave,re,shutil
from survey import *
master=glob.glob('deliver-v2/*.mov')[0]
sound=glob.glob('audio/*.wav')[0]
read=lambda *a:sp.check_output(a)
meta=json.loads(read('ffprobe','-v','error','-show_streams','-show_format','-of','json',master))
Path('qa/v2/probe.json').write_text(json.dumps(meta,indent=2))
v,a=meta['streams']
print([(k,s['duration'],s['nb_frames']) for k,s in enumerate((v,a))])
assert (int(v['nb_frames']),v['width'],v['height'])==(7896,3840,2160)
assert a['codec_name']=='pcm_s16le' and int(a['sample_rate'])==48000 and int(a['channels'])==2
assert float(a['duration'])==float(v['duration'])==263.2
w=wave.open(sound)
pcm=read('ffmpeg','-v','error','-i',master,'-map','0:a','-f','s16le','-')
assert pcm==w.readframes(w.getnframes())
print('Verified identical PCM',len(pcm)//4,hashlib.sha256(pcm).hexdigest(),flush=True)
assert shutil.disk_usage('.').free>14e9
p=sp.Popen(['ffmpeg','-v','error','-xerror','-hwaccel','cuda','-hwaccel_output_format','cuda','-i',master,'-vf','scale_cuda=320:180,hwdownload,format=nv12','-pix_fmt','bgr24','-an','-f','rawvideo','-'],stdout=sp.PIPE)
frames=[];stat=[];prev=None
for i in range(7896):
 im=np.frombuffer(p.stdout.read(320*180*3),np.uint8).reshape(180,320,3)
 dif=0 if prev is None else cv.absdiff(prev,im).mean()
 prev=im
 stat.append([i,round(i/30,4),im.mean(),im.max(),dif])
 if i%30==15 or i==7895:
  frames.append((im,'%03d'%int(i/30)))
  if len(frames)==30 or i==7895:
   sheet(frames,'review%d'%(i//900),192,108,5)
   frames=[]
 if i%900==0:print(i,flush=True)
assert p.stdout.read()==b'' and p.wait()==0
np.savetxt('qa/v2/metrics.csv',stat,delimiter=',',fmt='%.5f')
print('Black frames away from fades',[i for i,t,y,m,d in stat if 1<t<262 and m<40])
print('Cuts',[(t,int(d)) for i,t,y,m,d in stat if d>24])
print('Repeated frames',sum(d==0 for i,t,y,m,d in stat if .6<t<262))
print(shutil.disk_usage('.'))
