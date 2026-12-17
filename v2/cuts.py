"""Check the edit against the decoded master, using frame numbers from the master metrics."""
from pathlib import Path
import csv,json,glob,re
import numpy as np
p=Path('qa/v2')
metrics=np.loadtxt(p/'metrics.csv',delimiter=',')
words=json.loads(Path('sync/karaoke_words.json').read_text(encoding='utf8'))['lines']
beat=[int(i['time_ms']) for i in csv.DictReader(open('sync/beats.csv'))]
def word(n,i=1):return words[n-1]['words'][i-1]['start_ms']
def B(bar,b=1):return beat[(bar-1)*4+b-1]
events=[
 ('Title',B(5)),('Star chart',B(9)),('Roman and Cameron',B(13,2)),
 ('Hubble split',word(3)),('Instrument still',word(4)),('Engineer still',word(4,5)),
 ('First moving mirror frame',word(5,4)),('Ignition',word(6)),('Launch wide',word(7)),
 ('Ascent',word(8)),('Spacecraft',B(32)),('Spiral',B(57)),
 ('Carina',word(21)),('Fornax A',word(23)),('Transit',word(25)),('Microlensing',word(26)),
 ('Night one',word(29)),('Variable star curve',word(31)),
 ('Between galaxies',word(33,4)),('Cosmic web',word(37,4)),('Phone Science',word(41)),
 ('Orion',B(131)),('Ringed planet',B(135)),('Eclipse',B(143)),('Star cluster',word(49,4)),
 ('Earth',word(53,4)),('New observer',word(60,6)),('Phone',B(172)),('Parents',word(62,4)),('Hillside',B(179))]
assert len(metrics)==7896
with open(p/'timing.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['shot','anchor_ms','frame_0_based','observed_seconds','delta_ms','frame_change'])
 for label,ms in events:
  at=round(ms*30/1000)
  i=at-2+np.argmax(metrics[at-2:at+3,4])
  w.writerow([label,ms,i,round(i/30,4),round(i*1000/30-ms,2),round(metrics[i,4],1)])
  if i!=at or metrics[i,4]<1:print('inspect',label,at,i,metrics[at-2:at+3,4])
print('mean frame change by interval')
for lo,hi in [(17.25,22.4),(22.58,26.8),(27.1,29.5),(29.7,32.85),(32.96,35.48)]:
 sel=metrics[(metrics[:,1]>lo)&(metrics[:,1]<hi),4]
 print(lo,hi,sel.mean(),sel.max())
captions=Path(glob.glob('deliver-v2/*.srt')[0]).read_text(encoding='utf8')
def times():
 for h,m,s,ms in re.findall(r'(\d\d):(\d\d):(\d\d),(\d{3})',captions):
  yield int(h)*3600000+int(m)*60000+int(s)*1000+int(ms)
c=list(times())
assert len(c)==128 and sorted(c)==c and c[-1]<263200
assert all(w['text'] in captions for w in words)
assert 'github.com/PaulTiffany/PhoneScience' in Path('deliver-v2/YouTube.txt').read_text(encoding='utf8')
print('All lyric lines present, all 64 captions ordered.')
