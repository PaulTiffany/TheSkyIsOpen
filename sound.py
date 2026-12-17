import numpy as np,glob,wave,json,csv
from scipy.signal import butter,sosfilt
from pathlib import Path
w=wave.open(glob.glob('audio/*.wav')[0])
assert w.getframerate()==48000 and w.getnframes()==12633600
x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768
def rms(x):return np.sqrt(np.mean(x.reshape(-1,480)**2,1))
a=rms(x);b=rms(sosfilt(butter(4,105,fs=48000,output='sos'),x));h=rms(np.diff(x,prepend=0))
np.save('qa/sound.npy',np.array([a,b,h]))
beat=np.array([float(i['time_s']) for i in csv.DictReader(open('sync/beats.csv'))])
for k in [53.67,76.98,98.92,133.21,178.46,199.035,220.976,232.291,237.812]:
 i=np.argmin(abs(beat-k))
 print(k,'beat, rms, bass, high')
 for t in beat[i-2:i+6]:
  j=round(t*100)
  print('%.3f'%t,*[round(1000*np.mean(y[j:j+20])) for y in (a,b,h)])
s=np.maximum(0,np.diff(h));scores=[np.mean(s[(beat[4:-4]*100).astype(int)+i]) for i in range(-15,16)]
print('treble onset offset ms',(np.argmax(scores)-15)*10)
lines=json.load(open('sync/karaoke_words.json',encoding='utf8'))['lines']
def ts(ms):
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
# Sustain lengths and quieter response vocals from the local recording.
tails={3:26120,12:53990,13:56820,16:64820,17:67770,
       20:76170,32:133520,33:136440,36:144350,37:147360,
       40:155460,48:181920,49:202160,52:210080,53:213130,
       57:222950,58:225710,60:232190}
cues=[]
for i,l in enumerate(lines):
 t=l['start_ms'] if i!=61 else 237812
 end=min(l['end_ms']+520,lines[i+1]['start_ms']-35) if i<60 else [237740,240650][i-60]
 cues.append((t,tails.get(i+1,end),l['text']))
cues.extend([(223000,224280,'(A little wider)'),(225760,226990,'(A little deeper)')])
with open('deliver/The Sky Is Open.en.srt','w',encoding='utf8') as f:
 last=0
 for i,(t,end,line) in enumerate(sorted(cues),1):
  assert last<=t<end<=263200
  f.write(f"{i}\n{ts(t)} --> {ts(end)}\n{line}\n\n")
  last=end
