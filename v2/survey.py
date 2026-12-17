import cv2 as cv,numpy as np,glob,os
from PIL import Image
def sheet(items,name,w=260,h=146,cols=4):
 out=np.zeros(((len(items)+cols-1)//cols*h,w*cols,3),np.uint8)
 for i,(im,tag) in enumerate(items):
  if im is None:continue
  s=min(w/im.shape[1],h/im.shape[0])
  pic=cv.resize(im,None,fx=s,fy=s,interpolation=cv.INTER_AREA)
  y=i//cols*h;x=i%cols*w
  out[y:y+pic.shape[0],x:x+pic.shape[1]]=pic
  for col,d in [(0,3),(255,1)]:cv.putText(out,tag,(x+3,y+h-5),0,.44,(col,)*3,d,cv.LINE_AA)
 cv.imwrite('qa/v2/'+name+'.jpg',out,[1,92])
if __name__=='__main__':
 ims=[]
 for p in sorted(glob.glob('media/*')):
  n=os.path.basename(p)
  if p.endswith('.mp4'):
   cap=cv.VideoCapture(p)
   fps=cap.get(5);d=cap.get(7)/fps
   print(n,cap.get(3),cap.get(4),fps,d)
   for s in np.arange(.25,d,max(1,int(d/16))):
    cap.set(0,s*1000);ok,im=cap.read()
    if ok:ims.append((cv.resize(im,(256,144)),n[:-4]+str(int(s))))
  elif n!='logo.png':
   im=Image.open(p); print(n,im.size); im.thumbnail((380,220));ims.append((cv.cvtColor(np.array(im.convert('RGB')),cv.COLOR_RGB2BGR),n))
 sheet(ims,'survey',205,116,6)
