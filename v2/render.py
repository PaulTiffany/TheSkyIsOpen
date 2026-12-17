import moderngl as gl, numpy as np, cv2 as cv, os,sys,subprocess as sp,time,glob,csv,json,shutil
from PIL import Image,ImageDraw,ImageFont
from math import *
from pathlib import Path
from functools import lru_cache
from survey import sheet
W=int(os.getenv('WIDTH','960'));H=W*9//16
FPS=30
ctx=gl.create_standalone_context()
print(ctx.info['GL_RENDERER'],W,flush=True)
verts="""#version 330
out vec2 uv;
uniform vec4 rect;
void main(){
 uv=vec2(gl_VertexID%2,gl_VertexID/2);
 gl_Position=vec4((rect.xy+uv*rect.zw)*2.-1.,0.,1.);
}"""
def program(frag):
 p=ctx.program(vertex_shader=verts,fragment_shader=frag)
 return p,ctx.vertex_array(p,[])
def draw(obj,rect=(0,0,1,1),**kw):
 p,v=obj
 for k,val in dict(rect=rect,**kw).items():
  if k in p:p[k].value=val
 v.render(gl.TRIANGLE_STRIP,vertices=4)
sky=program(Path('v2/sky.glsl').read_text())
film=program(Path('v2/film.glsl').read_text())
ink=program("""#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D sprite;
uniform float opacity;
void main(){color=texture(sprite,uv);color.a*=opacity;}""")
pts=ctx.program(vertex_shader=Path('v2/stars.vert').read_text(),fragment_shader=Path('v2/stars.frag').read_text())
rng=np.random.default_rng(1925)
def points(g):
 n=550000 if g else 150000
 rand=lambda:rng.random(n)
 pos=rng.uniform(-5.,5.,(n,3))
 pos[:,2]=rand()*7.5
 warm=rand()
 if g:
  r=rng.gamma(1.76,.66,n)
  theta=-3.75*np.log(.38+r)-1.8+rng.integers(0,2,n)*pi+rng.normal(0,.30,n)+.16*np.sin(11*r)
  theta[:95000]=rand()[:95000]*tau
  pos[:,0]=r*np.cos(theta);pos[:,2]=r*np.sin(theta)
  pos[:,1]=rng.normal(size=n)*(.041+.15*np.exp(-r*3))
  warm=np.clip(warm-.26+.88*np.exp(-r*1.65),0,1)
 rgb=np.array([.32,.57,1])+(np.array([1.,.56,.21])-[.32,.57,1])*warm[:,None]
 rgb+=.48*(1-abs(2*warm-1))[:,None]
 size=.15+.53*rand()**5+1.7*rand()**85+4*rand()**1300
 if g:size*=.59
 data=np.c_[pos,size,rgb*(.15+.85*rand()[:,None])*(.8 if g else 1.4)]
 return ctx.vertex_array(pts,[(ctx.buffer(data.astype('f4')),'4f 3f','pt','rgb')])
def web():
 from scipy.spatial import Delaunay
 # Scatter knots and irregular filaments in a three-dimensional volume
 nodes=rng.uniform(-4,4,(410,3))
 edges=set()
 for simplex in Delaunay(nodes).simplices:
  for a in simplex:
   for b in simplex:
    if a<b and np.linalg.norm(nodes[b]-nodes[a])<1.68:edges.add((a,b))
 arrays=[]
 for a,b in sorted(edges):
  n=rng.integers(65,390)
  u=rng.beta(.62,.62,(n,1))
  x=nodes[a]+(nodes[b]-nodes[a])*u+rng.normal(0,.115,(1,3))*np.sin(u*pi)
  x+=rng.normal(size=(n,3))*rng.exponential(.045,(n,1))
  col=np.array([.12,.38,1.])+np.abs(u-.5)**6*94*np.array([1.,.43,.12])
  arrays.append(np.c_[x,.36+2.3*rng.random(n)**12,col*rng.uniform(.18,.87,(n,1))])
 data=np.concatenate(arrays)
 return ctx.vertex_array(pts,[(ctx.buffer(data.astype('f4')),'4f 3f','pt','rgb')]),len(data)
stars=[points(False),points(True)]
noise=ctx.texture3d((128,)*3,1,rng.integers(0,256,(128,)*3,dtype='u1'));noise.use(5)
net,net_n=web()
def cluster():
 # Plummer sphere with a denser core of older gold stars
 n=510000
 u=rng.uniform(.0001,.99999,n)
 r=.62/np.sqrt(u**(-2/3)-1)
 v=rng.normal(size=(n,3));v*= (r/np.linalg.norm(v,axis=1))[:,None]
 tint=np.clip(rng.random(n)+.48*np.exp(-2*r)-.2,0,1)[:,None]
 rgb=np.array([.20,.52,1.4])+(np.array([1.54,.64,.21])-[.20,.52,1.4])*tint
 rgb+=.37*(1-abs(2*tint-1))
 power=rng.random(n)
 size=.12+.22*power**3+.45*power**28+2.5*power**600
 data=np.c_[v,size,rgb*(.22+.72*power[:,None])]
 return ctx.vertex_array(pts,[(ctx.buffer(data.astype('f4')),'4f 3f','pt','rgb')]),n
swarm,swarm_n=cluster()
def tex(im,mip=True):
 tx=ctx.texture(im.size,len(im.getbands()),im.tobytes(),alignment=1)
 if mip:tx.build_mipmaps()
 tx.repeat_x=tx.repeat_y=False
 return tx
@lru_cache(6)
def photo(k):
 im=Image.open('media/'+k)
 im.thumbnail((6400,5000) if W>1200 else (2000,1800))
 return tex(im.convert('RGBA').getchannel('A') if k=='clouds' else im.convert('RGB'))
earths=[photo(k) for k in ('earth','night','clouds')]
for i,x in enumerate(earths):x.repeat_x=True;x.use(i+6)
bg=ctx.texture((W,H),4,dtype='f2');buf=ctx.framebuffer([bg]);out=ctx.simple_framebuffer((W,H))
ctx.enable(gl.PROGRAM_POINT_SIZE)
beats=np.array([float(r['time_s']) for r in csv.DictReader(open('sync/beats.csv'))])
bars=beats[::4]
lines=json.load(open('sync/karaoke_words.json',encoding='utf8'))['lines']
L=lambda n:lines[n-1]['start_ms']/1000
def bar(x):return float(bars[np.argmin(abs(bars-x))])
def word(n,i):return lines[n-1]['words'][i]['start_ms']/1000
def beat(x):return float(beats[np.argmin(abs(beats-x))])
def at(x):return round(FPS*x)/FPS
sound=np.load('qa/sound.npy')
def sat(x):return min(1.,max(0.,x))
def S(x,y,t):
 a=sat((t-x)/(y-x));return a*a*(3.-2.*a)
def win(a,b,t,w=.42):return S(a,a+w,t)*S(b,b-w,t)
def peak(t,t0,w=.45):return exp(-abs((t-t0)/w)**1.6)
def crop(tx,z=1.,x=.5,y=.5):
 ratio=16/9*tx.height/tx.width
 a=min(1.,ratio)/z;b=min(1.,1/ratio)/z
 return (max(a/2,min(1-a/2,x)),max(b/2,min(1-b/2,y)),a,b)
class Player:
 key=''
 def get(self,k,t):
  if k!=self.key or t<self.time-.02 or t>self.time+.35:
   if self.key:
    self.p.stdout.close();self.p.terminate();self.p.wait();self.tx.release()
   self.key=k;self.time=t
   self.rate=60 if k=='lift' and 69.45<t<71.54 else 30
   w=min(W,1920 if k in ('fly','lift') else 3840);h=w*9//16
   self.tx=ctx.texture((w,h),3)
   path='media/'+k+('.webm' if k=='tips' else '.mp4')
   self.p=sp.Popen(['ffmpeg','-loglevel','error','-ss',str(t),'-i',path,'-vf',f'fps={self.rate},scale={w}:{h}:flags=bicubic','-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE,stderr=sp.DEVNULL)
   self.time-=1/self.rate
  while self.time<t-.500001/self.rate:
   self.tx.write(self.p.stdout.read(self.tx.width*self.tx.height*3));self.time+=1/self.rate
  return self.tx
player=Player()
def scene(t):
 bass=float(min(1.,np.mean(sound[1,max(0,round(t*100)-4):round(t*100)+5])*8))
 mode=0;look=0;travel=0.;roll=0.;count=0;blend=1.;contrast=1.;shadow=0.;flash=0.;grain=.013
 fade=S(0,1.5,t)*S(263.19,261.55,t)
 tx=earths[0];c=crop(tx)
 # A single photographic hold for each lyric until the first bass attack.
 if t<at(L(4)):
  look=1;grain=.026
  k,y=next(v for end,v in [(bar(5.67),(14,.43)),(bar(11.16),(15,.405)),(beat(17),(9,.44)),(L(3),(6,.44)),(L(4),(11,.5))] if t<at(end))
  tx=photo(f'n{k}.jpg');c=crop(tx,1,.5,y)
  if k in [6,9]:look=7
  if k==11:look=8;c=(.995,.5,1.98,.895)
 elif t<at(word(5,3)):
  if t<at(word(4,4)):
   tx=player.get('build',39.25);c=crop(tx,1.61,.311,.512)
  else:
   tx=player.get('inspect',55.5);c=crop(tx,1.43,.353,.46)
  look=10;grain=.024
 elif t<at(bar(42.7)):
  if t<at(L(6)):
   u=t-at(word(5,3))
   tx=player.get('tips',3+3*u);c=crop(tx,1.25+.45*S(32.89,35.72,t),.582,.54)
  elif t<at(L(7)):tx=player.get('lift',66.30+t-at(L(6)));c=crop(tx)
  elif t<at(L(8)):tx=player.get('lift',69.51+.73*(t-at(L(7))));c=crop(tx)
  else:tx=player.get('lift',73.48+.95*(t-at(L(8))));c=crop(tx)
  flash=.23*peak(t,33.10,.14)+.37*peak(t,L(7),.16)
 elif t<at(bar(77)):
  mode=1;travel=.36*(t-48)+2.6*S(53.4,57.8,t)+2.4*S(72.,77.,t);roll=.53*sin(t*.28)
  count=110000;blend=0.
  if t<51:
   u=t-42.699
   tx=player.get('space',5+2.53*u);c=crop(tx,1+.8*S(47.,51.,t),.5,.59)
   contrast=1.42;blend=S(50.99,48.48,t);look=2;shadow=.6
  if 59.03<t<65.91:
   tx=photo('g.jpg');c=crop(tx,1.26+.06*(t-59.03)+.48*S(60.92,62.39,t),.47,.60)
   blend=S(59.13,L(15),t)*S(65.88,65.28,t);shadow=.95*win(59.03,65.91,t,.33)
  flash=.72*peak(t,54.898,.21)+.38*peak(t,word(17,3),.23)+.30*peak(t,word(18,2),.34)
  if t<54.9:fade*=1.-.83*S(50.,52.3,t)*S(54.9,54.5,t)
  shadow=max(shadow,win(72.34,76.981,t,.36))
 elif t<at(L(21)):
  mode=2;count=550000;blend=0.
  flash=.9*peak(t,bar(77),.4)+.4*peak(t,L(21),.18)
 elif t<at(L(25)):
  shadow=1.
  if t<at(L(23)):
   u=t-L(21);tx=photo('c.jpg');c=crop(tx,1.235+.07*u+.45*S(101.17,102.72,t),.46+.009*u,.564)
  else:
   u=t-L(23);tx=photo('f.jpg');c=crop(tx,2.17-.075*u-.45*S(106.68,108.04,t),.445,.472)
 elif t<at(word(33,3)):
  mode=5 if t<at(L(26)) else 6 if t<at(L(29)) else 7
  blend=0.;count=52000
  if at(L(29))<=t<at(L(31)):
   look=11;count=114000
  if t>130.8:travel=2.6*S(130.8,134.65,t)
 elif t<at(word(37,3)):
  tx=player.get('fly',5.38+(t-at(word(33,3)))*2.);c=crop(tx,1.06);contrast=1.29
  flash=.72*peak(t,134.434,.19)
 elif t<at(L(41)):
  mode=9;blend=0.;count=net_n
  flash=.35*peak(t,145.406,.22)
 elif t<bar(178.5):
  mode=8;count=5500;travel=.021*t;blend=0.
 elif t<at(bar(183.95)):
  u=t-bar(178.46)
  tx=photo('o.jpg');c=crop(tx,1.28+.09*u+.84*S(181.206,183.949,t),.525,.44)
  shadow=1.;flash=.58*peak(t,178.46,.22)+.55*peak(t,183.949,.21)
 elif t<at(bar(194.92)):
  mode=10;blend=0.;count=65000;travel=.033*t
  flash=.55*peak(t,183.949,.21)+.34*peak(t,194.92,.23)
 elif t<at(word(49,3)):
  mode=3;blend=0.;count=105000;travel=.19*(t-194.92)
  flash=.34*peak(t,194.92,.23)
 elif t<at(word(53,3)):
  mode=11;blend=0.;count=swarm_n
  flash=.17*peak(t,200.24,.52)+1.92*peak(t,211.23,.23)
 elif t<at(word(60,5)):
  mode=4;count=34000;blend=0.;travel=.068*t
  flash=1.7*peak(t,211.234,.28)+.95*peak(t,L(59),.44)
  if t>=226.85:
   tx=photo('glass.png');c=crop(tx,1+2.4*(1-S(226.2,230.95,t)),.495,.48);look=4;blend=S(226.85,227.65,t)
 elif t<at(bar(244.3)):
  if t<at(bar(234.69)):tx=photo('eye.png');c=crop(tx,1.02+.34*(1-S(230.,235.,t)),.556,.39)
  elif t<at(word(62,3)):tx=photo('insert.png');c=crop(tx,1.)
  else:tx=photo('family.png');c=crop(tx,1+.12*S(238.,245.,t),.52,.48)
 else:
  tx=photo('wide.png');c=crop(tx,1+.21*(1-S(244.,254.,t)),.51,.626);look=3
  count=127000;roll=.012*t;travel=.009*t
  fade*=.98
 buf.use();ctx.disable(gl.BLEND);tx.use(0)
 if blend<1. or look in (2,3,4,5):
  draw(sky,t=t,bass=bass,mode=mode,roll=roll,travel=travel,noise3=5,day=6,night=7,clouds=8)
  ctx.enable(gl.BLEND);ctx.blend_func=gl.ONE,gl.ONE
  for k,v in dict(t=t,H=float(H),mode=mode,travel=travel,roll=roll).items():pts[k].value=v
  if count:(swarm if mode==11 else net if mode==9 else stars[mode==2]).render(gl.POINTS,vertices=count)
  ctx.disable(gl.BLEND)
 out.use();bg.use(1)
 draw(film,scene=1,plate=0,t=t,look=look,crop=c,blend=blend,shadow=shadow,grain=grain,contrast=contrast,flash=flash,fade=fade)
 ctx.enable(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
 overlay(t,fade)
 return out.read(components=3,alignment=1)
exec(Path('v2/titles.py').read_text(encoding='utf8'))
def frame(t):return np.frombuffer(scene(t),np.uint8).reshape(H,W,3)[:,:,::-1]
if __name__=='__main__':
 times=[float(s) for s in sys.argv[1:]]
 sheet([(cv.resize(frame(t),(360,203)),str(t)) for t in times],'check',360,203,4)
