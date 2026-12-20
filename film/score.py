"""Film audio and precise spectral data for the listening sequences."""
import os
os.environ["OMP_NUM_THREADS"]="3"
from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np,json
from scipy.signal import stft
k=Kokoro('model.onnx','voices.bin')
parts=[
'Imagine having to find a new home almost every night.',
"In the forests of Costa Rica, this tiny bat sleeps inside a curled leaf. When the leaf opens, the group has to move.",
'So how does a bat in flight find the others?',
'It whistles. And from inside a leaf, another bat can answer.',
'In one field study, the reply began, on average, just a hundred and seventy-eight milliseconds after the whistle began.',
'Could we make a reply of our own?',
'We measured the pitch and rhythm of recorded bat calls, then blended those patterns to create a new sound.',
'Listen closely. We’ve slowed both parts down twenty times. First, a falling whistle. Then, a ripple of higher notes.',
'Now listen to the same whistle, with a longer reply.',
'Both answers are synthetic. Neither has been tested with a bat.',
'The real question is whether a flying bat would follow that sound, and find its way home.'
]
json.dump(parts,open('narration.json','w'))
for i,t in enumerate(parts):
 x,s=k.create(t,voice='bf_emma',speed=.965,lang='en-gb')
 loc=np.where(abs(x)>.003)[0]
 x=x[max(0,loc[0]-2200):loc[-1]+2600]
 assert 0<len(x)<s*12 and s==24000
 sf.write(str(i)+'.wav',x,s)
for i in (7,8):
 x=np.fromfile(f'ex{i}.f32',dtype='<f4')
 f,tm,z=stft(x,48000,nperseg=512,noverlap=416,nfft=1024)
 mag=abs(z[:91])
 db=np.clip(20*np.log10(mag/mag.max()+1e-8)+55,0,55)
 np.round(db*255/55).astype('uint8').tofile(f'power{i}.bin')
import numpy as np,soundfile as sf,json,subprocess
from scipy.signal import resample_poly,butter,sosfilt
from pathlib import Path
p=Path('.')
sr=48000
rng=np.random.default_rng(317)
A=np.zeros((sr*120,2))
def add(y,t,pan=.5):
 j=round(sr*t)
 A[j:j+len(y)]+=y[:,None]*np.array([(1-pan)**.5,pan**.5])
def stamp(t):
 m,s=divmod(round(t*1000),60000)
 return f'00:{m:02}:{s//1000:02}.{s%1000:03}'
vtt='WEBVTT\n\n'
cues=json.load(open(p/'narration.json'))
t=1.2
spans=[]
for i,words in enumerate(cues):
 y,fs=sf.read(p/f'{i}.wav')
 y=resample_poly(y,2,1)
 y=sosfilt(butter(2,75,'highpass',fs=sr,output='sos'),y)
 y=y/np.sqrt(np.mean(y**2))*.133
 y=np.tanh(1.25*y)
 add(y,t)
 dur=len(y)/sr
 vtt+=stamp(t)+' --> '+stamp(t+dur)+'\n'+words+'\n\n'
 spans.append([i,t,t+dur]);t+=dur+[.7,.8,.55,.8,.85,.65,.7,.5,.5,.75,2.6][i]
 if i in [7,8]:
  x=np.fromfile(f'ex{i}.f32',dtype='<f4')
  split=round(.178*20*sr)
  add(x[:split]*.57,t,.34)
  add(x[split:]*.78,t+3.56,.66)
  vtt+=stamp(t)+' --> '+stamp(t+1.5)+'\n[Descending whistle]\n\n'+stamp(t+3.56)+' --> '+stamp(t+5.55)+'\n[Generated reply, '+('nine' if i==7 else 'seventeen')+' syllables]\n\n'
  spans.append([i+10,t,t+6.0]);t+=6.32
print(spans,t)
Path('../dist/film.vtt').write_text(vtt)
json.dump([spans,t],open('timing.json','w'))
# Original stereo score. Mute the bed for both listening trials.
n=round(t*sr)
s=np.arange(n)/sr
bed=np.full(n,1.)
for i,start,stop in spans:
 if i>=17:bed*=np.clip((np.abs(s-(start+2.97))-3.02)/.35,0.,1.)
bed*=np.clip(s/1.5,0,1)*np.clip((t-s)/2.7,0,1)
for ch in range(2):
 noise=sosfilt(butter(2,[100,1200],'bandpass',fs=sr,output='sos'),rng.normal(size=n))
 A[:n,ch]+=bed*noise*.016
 for i,hz in enumerate([110,164.814,220,261.626,329.63,493.88]):
  phase=2*np.pi*hz*s+np.sin(s*(.31+i*.06)+ch)*.55
  A[:n,ch]+=bed*(.55+.42*np.cos(s*.45+i*1.7+ch*.4))*np.sin(phase)*(.016 if i<3 else .008)
for k,(start,pitch) in enumerate([(0.1,659.25),(1,493.88),(4.6,329.63),(6.4,392),(11.6,493.88),(12.5,440),(17.8,523.25),(20,659.25),(22,587.33),(25,329.63),(29,440),(32,493.88),(36,392),(t-10,440),(t-7,329.63),(t-4.6,659.25),(t-3.8,493.88),(t-3,440)]):
 i=int(sr*start);u=s[i:i+sr*5]-start
 tone=(np.sin(2*np.pi*u*pitch)+.34*np.sin(2*np.pi*u*pitch*2.009)+.11*np.sin(2*np.pi*u*pitch*3.02))
 add(.036*tone*(1-np.exp(-60*u))*np.exp(-1.05*u)*bed[i:i+len(u)],start,.22 if k%2==0 else .78)
sf.write('sound.wav',A[:n],sr)
