from render import *
start=time.monotonic()
prod=W==3840
dest='deliver-v2/The Sky Is Open.mov' if prod else 'qa/v2/proxy.mp4'
part=sys.argv[1:]
if part:dest='qa/v2/bridge.mov'
def check():
 size=sum(p.stat().st_size for p in Path('.').rglob('*') if p.is_file())
 free=shutil.disk_usage('.').free
 print('GB',round(size/1e9,3),'free',round(free/1e9,3),flush=True)
 assert size<11e9 and free>11e9
check()
p=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-i',glob.glob('audio/*.wav')[0],'-map','0:v','-map','1:a','-c:a','copy' if prod else 'aac','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','h264_nvenc','-preset','p5' if prod else 'p2','-rc','vbr','-cq','16' if prod else '21','-b:v','52M' if prod else '5M','-maxrate','100M' if prod else '8M','-bufsize','150M' if prod else '12M','-g','60','-bf','2','-movflags','+faststart','-metadata','title=The Sky Is Open (Nancy Grace Roman)',dest],stdin=sp.PIPE)
try:
 for n in (range(*map(int,part)) if part else range(7896)):
  p.stdin.write(scene(n/FPS))
  if n%300==0:
   print(n//30,round(time.monotonic()-start,1),flush=True)
   check()
finally:
 p.stdin.close();assert p.wait()==0
print('complete',time.monotonic()-start);check()
