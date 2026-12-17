white='#fff9ee';gold='#ffcd88';blue='#5ce5fb';muted='#b4cede'
ser='constan';italic='constani';sans='seguisb';bold='segoeuib';light='GOTHIC'
url='github.com/PaulTiffany/PhoneScience'
@lru_cache(110)
def typeface(f,z):
 return ImageFont.truetype('C:/Windows/Fonts/'+f+'.ttf',z)
@lru_cache(130)
def label(s,z,font,col,tracking):
 f=typeface(font,z*2)
 lengths=[f.getlength(i)+tracking*2 for i in s] if tracking else [f.getlength(s)]
 im=Image.new('RGBA',(ceil(sum(lengths))+12,z*4))
 d=ImageDraw.Draw(im);x=6
 for i,amt in zip(s if tracking else [s],lengths):
  d.text((x,z*2),i,font=f,fill=col,anchor='lm');x+=amt
 return tex(im)
def show(tx,x,y,w,h,a=1.):
 if a>.002:
  tx.use(3);draw(ink,(x/1920,y/1080,w/1920,h/1080),opacity=min(1.,a),sprite=3)
def title(s,x,y,z=50,f=ser,col=white,a=1.,tracking=0,align=0.,scale=1.):
 if a<=.002:return
 tx=label(s,z,f,col,tracking)
 w=tx.width/2*scale;h=tx.height/2*scale
 show(tx,x-align*w,y-h/2,w,h,a)
def center(s,y,z,f=ser,col=white,a=1.,tr=0,scale=1.):
 title(s,960,y,z,f,col,a,tr,.5,scale)
@lru_cache(1)
def logo():
 a=np.array(Image.open('media/PhoneScienceLogo.png').convert('RGBA'))
 a[:,:,3]=np.clip((a[:,:,:3].max(2).astype(float)-24)*4,0,255)
 return tex(Image.fromarray(a))
@lru_cache(6)
def phone(state):
 im=Image.new('RGBA',(912,1700));d=ImageDraw.Draw(im)
 d.rounded_rectangle((6,6,905,1693),124,fill='#060d19',outline='#a1bac7',width=9)
 d.rounded_rectangle((23,23,888,1676),110,outline='#36465a',width=4)
 d.rounded_rectangle((330,60,580,92),22,fill='#1c293b')
 def txt(s,x,y,z=50,col=white,f=sans):
  d.text((x,y),s,font=typeface(f,z),anchor='lm',fill=col)
 def rule(y):d.line((65,y,846,y),fill='#394756',width=3)
 if state==0:
  txt('GALILEO',75,226,48,gold);txt('Rolling downhill',75,340,80,white,ser)
  rule(450)
  for i,(a,b) in enumerate(zip(['Ticks','1','2','3','4','5','6','7','8'],['Distance','33','130','298','526','824','1192','1620','2104'])):
   col=blue if i in (1,2) else white
   txt(a,85,550+110*i,58,col);txt(b,480,550+110*i,58,col)
  txt('Distance in points',85,1560,47,muted)
 elif state in [1,2]:
  txt('GitHub',75,220,64);txt('PhoneScienceTest',75,330,71,blue)
  txt('Code     Issues     Actions',75,495,55)
  d.line((562,560,762,560),gold,9);rule(565)
  txt('First Phone Science',75,710,68);txt('experiment',75,805,68)
  if state==1:
   txt('Branch    main',75,1040,58,muted)
   d.rounded_rectangle((72,1180,837,1345),34,fill='#238636')
   txt('Run workflow',229,1260,65)
  else:
   txt('Run #1',75,996,60,muted)
   txt('Success',75,1122,82,'#56d364')
   rule(1265);txt('Analyze recorded distances',75,1370,50)
   txt('Upload evidence',75,1480,50)
 else:
  txt('DISTANCE',80,228,52,gold)
  txt('Galileo’s ball',76,362,95,white,ser)
  for i,q in enumerate([33,130,298,526,824,1192,1620,2104]):
   x=100+97*i;y=1300-q*.34
   d.ellipse((x-18,y-18,x+18,y+18),fill=blue)
   if i:d.line((last,(x,y)),blue,7)
   last=(x,y)
   txt(str(i+1),x-14,1400,47)
  rule(1342);txt('TIME IN TICKS',248,1530,48,muted)
 return tex(im)
def vector(im,x,y,w,a=1):
 tx=tex(im,False);show(tx,x,y,w,w*im.height/im.width,a);tx.release()
def chart(t,a,b,typ):
 u=sat((t-a)/(b-a))
 im=Image.new('RGBA',(1180,480));d=ImageDraw.Draw(im)
 def fn(q):
  if typ==0:
   r=hypot((a+q*(b-a)-111.)*.372,.055)
   return .76-.41*S(.406,.304,r)
  if typ==1:
   k=hypot((a+q*(b-a)-114.008)*.58,.22)
   return .15+.20*((k*k+2)/(k*sqrt(k*k+4))-1)
  return .5+.35*sin((a+q*(b-a)-120.19)*2.44)
 d.line((30,22,30,440,1150,440),fill='#7c9caf',width=3)
 pts=[(32+1090*q,430-400*fn(q)) for q in np.linspace(0,u,140)]
 d.line(pts,fill=blue,width=7)
 for q in np.arange(0.,u,.04 if typ==2 else .09):
  x,y=32+1090*q,430-400*fn(q);d.ellipse((x-8,y-8,x+8,y+8),fill=white)
 x,y=pts[-1];d.ellipse((x-16,y-16,x+16,y+16),fill=gold)
 vector(im,1190,475,590,win(a,b,t,.15))
def bridge(t):
 u=t-155.959
 if t<172.978:
  ph=0 if t<161.812 else 1 if t<164.259 else 2 if t<166.12 else 3
  a=win(155.959,172.978,t,.46)
  w=388+15*sin(.39*u);x=472-w/2
  show(phone(ph),x,504-w*850/912,w,w*1700/912,a)
  if t<158.921:
   # Ball accelerates from rest along the ramp
   v=sat((t-156.12)/2.74)**2
   im=Image.new('RGBA',(1560,292));d=ImageDraw.Draw(im)
   d.line((20,83,1540,270),muted,4)
   for j in range(9):
    r=(j/8)**2;xx=58+1440*r;yy=88+178*r
    d.line((xx,yy,xx-4,yy+18),gold,5)
   xx=65+1440*v;yy=47+178*v
   for i in range(40,0,-1):
    c=round(245-i*3);d.ellipse((xx-i,yy-i,xx+i,yy+i),fill=(c,183+int(c*.25),110))
   vector(im,848,650,800,win(155.96,158.93,t))
  for start,end,tag,l1,l2 in [
   (155.959,158.921,'ASK A QUESTION','Does the ball','speed up?'),
   (158.921,161.812,'FIND EVIDENCE','Read Galileo’s','measurements.'),
   (161.812,166.12,'GITHUB ACTIONS','Run the test on','a remote computer.'),
   (166.12,169.762,'READ THE RESULTS','From 1 tick to 2.','Nearly 4× as far.'),
   (169.762,172.978,'WHAT DOES IT MEAN?','It speeds up.','Share what you find.')]:
   a=win(start,end,t,.23)
   title(tag,838,311,36,sans,blue,a,5)
   title(l1,834,460,90,ser,white,a)
   title(l2,834,568,90,italic,gold,a)
  if 163.79<t<164.26:
   im=Image.new('RGBA',(280,280));r=20+110*sat((t-163.79)/.47)
   ImageDraw.Draw(im).ellipse((140-r,140-r,140+r,140+r),outline=white,width=7)
   vector(im,408,620,140,win(163.79,164.26,t,.19))
 else:
  a=win(172.978,178.463,t,.36)
  show(logo(),666,48,588,294,a)
  center('FREE   /   OPEN SOURCE',365,34,sans,blue,a,7)
  center('Do science from your phone.',480,88,ser,white,a)
  center('No coding skills needed.',590,57,sans,white,a)
  center(url,746,64,sans,blue,a)
def insert(t):
 im=Image.new('RGBA',(720,1344));d=ImageDraw.Draw(im)
 def txt(s,y,z=56,col=white,f=ser):d.text((360,y),s,font=typeface(f,z),fill=col,anchor='mm')
 txt('MY SKY NOTES',92,49,blue,sans);txt('Does this star',245,78);txt('get brighter?',337,78)
 for j in range(3):
  y=540+j*150;d.line((55,y,665,y),'#38628b',3)
 for j in range(1+int(24*sat((t-234.85)/3.18))):
  x=68+24*j;y=692-141*sin(j*.55)
  if j:d.line((last,(x,y)),blue,6)
  d.ellipse((x-9,y-9,x+9,y+9),fill=gold);last=x,y
 txt('BRIGHTNESS OVER TIME',956,43,muted,sans)
 if t>=236.06:txt('Look again',1126,74,gold,italic);txt('tomorrow.',1218,74,gold,italic)
 vector(im,795,123,395)
def overlay(t,fade):
 def tag(start,end,s1,s2):
  if start<t<end:
   a=win(start,end,t,.34)
   title(s1,116,133,38,sans,gold,a,5)
   title(s2,111,213,74,ser,white,a)
 if t<at(bar(5.67)):
  a=win(.18,5.63,t,.75)
  title('1925    –    2018',940,344,34,sans,gold,a,6)
  title('Nancy Grace',930,484,107,ser,white,a)
  title('Roman',925,614,136,italic,white,a)
  title('NASA’s first chief of astronomy',938,761,50,sans,gold,a)
 elif t<11.16:
  a=win(5.67,11.16,t,.55)
  title('THE SKY',1014,415,113,light,white,a,13)
  title('IS OPEN',1004,585,140,ser,gold,a,5)
 elif at(L(3))<=t<at(L(4)):
  a=S(26.906,26.58,t)
  title('She brought scientists',1030,387,71,ser,white,a)
  title('together to make',1030,486,71,ser,white,a)
  title('Hubble possible.',1028,609,86,italic,gold,a)
 elif at(L(29))<=t<at(L(31)):
  title('VARIABLE STAR   /   ILLUSTRATION',960,126,36,sans,gold,win(120.17,126.15,t,.24),5,.5)
  for x,stamp,start in [(960-480*S(122.62,123.26,t),'Night one',120.18),(1440,'Night two',123.25)]:
   title(stamp,x,786,65,italic,white,win(start,126.16,t,.31),0,.5)
 elif at(L(25))<=t<at(word(33,3)):
  typ=int(t>=at(L(26)))+int(t>=at(L(29)))
  a,b=[(109.753,112.308),(112.308,120.189),(126.162,134.437)][typ]
  f=win(a,b,t,.21)
  title('ILLUSTRATION',1190,231,32,sans,gold,f,6)
  title(['Transit','Microlensing','Variable star'][typ],1188,327,76,ser,white,f)
  title('Brightness over time',1190,428,41,sans,muted,f)
  chart(t,a,b,typ)
  if typ==2:title('Same sky. Different nights.',1188,788,44,italic,gold,win(128.469,133.93,t))
 elif 155.959<=t<178.463:bridge(t)
 elif at(bar(234.69))<=t<at(word(62,3)):insert(t)
 elif t>=at(bar(244.29)):
  a=S(244.75,245.662,t)*fade
  center('THE SKY IS OPEN',207,111,ser,white,a,13)
  center('Do science from your phone.',351,65,italic,gold,a)
  center(url,482,69,sans,white,a)
  show(logo(),1598,882,275,137,a)
 tag(42.7,47.92,'ARTIST’S CONCEPT','Roman Space Telescope')
 tag(50.12,54.66,'ARTIST’S CONCEPT','Into the Milky Way')
 tag(59.39,65.08,'ROMAN   /   INFRARED','Galactic Center')
 tag(72.47,76.84,'OPEN DATA   /   MAST','archive.stsci.edu')
 tag(78.2,82.26,'ILLUSTRATION','A spiral galaxy')
 tag(98.758,104.16,'ROMAN   /   INFRARED','Carina Nebula Complex')
 tag(104.17,109.74,'ROMAN   /   INFRARED','Fornax A')
 tag(134.72,138.71,'ARTIST’S CONCEPT','Between galaxies')
 tag(145.76,155.72,'ILLUSTRATION','The cosmic web')
 tag(178.60,183.60,'ROMAN   /   INFRARED','Orion Nebula')
 tag(184.11,188.07,'ARTIST’S CONCEPT','A ringed world')
 tag(200.74,204.68,'ILLUSTRATION','A star cluster')
