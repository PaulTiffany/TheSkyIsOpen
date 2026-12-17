"""Replace only the closed groups containing the launch cut."""
from pathlib import Path
import av,sys,subprocess,os,hashlib
from fractions import Fraction
path=Path('deliver-v2/The Sky Is Open.mov')
def groups():
 with av.open(str(path)) as f:
  for i,p in enumerate(f.demux(video=0)):
   if p.is_keyframe:
    assert i==p.pts*p.time_base*30
    yield i
cuts=list(groups())
lo=max(i for i in cuts if i<=int(37.9*30))
hi=min(i for i in cuts if i>=int(40.63*30))
print('Replacement frames',lo,hi,flush=True)
assert hi-lo<=240
if '--check' not in sys.argv:subprocess.run([sys.executable,'v2/encode.py',str(lo),str(hi)],check=True,env=dict(os.environ,WIDTH='3840'))
dest='qa/v2/conformed.mov'
with av.open(str(path)) as old,av.open('qa/v2/bridge.mov') as new,av.open(dest,'w',options={'movflags':'+faststart'}) as out:
 a=old.streams.video[0];b=new.streams.video[0]
 assert a.codec_context.extradata==b.codec_context.extradata and a.time_base==b.time_base
 v=out.add_stream_from_template(a)
 audio=out.add_stream_from_template(old.streams.audio[0])
 out.metadata['title']='The Sky Is Open (Nancy Grace Roman)'
 take=iter(new.demux(video=0));i=0;pts=[]
 for pkt in old.demux():
  if pkt.dts is None:continue
  if pkt.stream.type=='video':
   if lo<=i<hi:
    dts=pkt.dts
    pkt=next(take);pkt.dts+=int(lo/30/a.time_base+.5);pkt.pts+=int(lo/30/a.time_base+.5)
    assert pkt.dts==dts
   pts.append(pkt.pts*pkt.time_base*30)
   i+=1;pkt.stream=v
  else:pkt.stream=audio
  out.mux(pkt)
 assert sorted(pts)==list(range(7896))
# Confirm compressed video packets outside the change are byte-identical
def hashes(n):
 with av.open(str(n)) as f:return [hashlib.sha256(bytes(p)).digest() for p in f.demux(video=0) if p.size]
a,b=map(hashes,(path,dest))
assert len(a)==len(b)==7896 and a[:lo]==b[:lo] and a[hi:]==b[hi:] and b[lo:hi]==hashes('qa/v2/bridge.mov')
os.replace(dest,path)
print('Conformed')
