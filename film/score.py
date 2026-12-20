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
'Both replies were made by a computer. But listen to what happened when researchers watched the same two bats on two different days.',
'On the first day, the flying bat called twenty five times in five minutes. From the leaf, silence.',
'Three days later, the same pair. Twenty five inquiries again. This time, the researchers counted four hundred and seventy four response calls.',
'Those numbers are totals for each trial. We cannot tell which whistle, if any, prompted a particular response.',
'Look at all four hundred and forty six trials. Each dot is one trial. In gold, the hundred and ninety one with no recorded answer.',
'Now make a prediction. Would you expect this particular bat to answer? You can only see its earlier days.',
'In three hundred and thirty four repeat trials, individual history reduced our average squared prediction error by about fourteen percent.',
'Here is the catch. The trial records tell us how many calls there were. Our sound library comes from a different study.',
'We can learn patterns in the pitch and rhythm of those sounds. We still cannot say what a particular bat would say back.',
'Try a whistle of your own. Its pitch and length steer a simulated response. Your microphone stays on your device.',
'And what about echoes? Imagine sending out a pulse in the dark. A tree, five meters away, reflects it back.',
'The sound travels ten meters in all. That takes about twenty nine milliseconds. Listen to the round trip, slowed down.',
'That second sound is a reflection. A social call from another animal is a completely different event.',
'In Israel, scientists linked recordings of Egyptian fruit bats with observations of which bat was calling, and which was listening.',
'In some recordings, the listener becomes the next caller. Even when both bats switch roles, the order alone cannot prove an answer.',
'Back in the forest, one question remains. Would the bat turn towards a voice that we created?',
'We have never tested these sounds with live bats. For now, put on your headphones, and discover how much you can hear in the silence.'
]
he=[
'דמיינו שאתם צריכים למצוא בית חדש כמעט בכל לילה.',
'ביערות קוסטה ריקה העטלף הזעיר הזה ישן בתוך עלה מגולגל. כשהעלה נפרש, הקבוצה צריכה לעבור.',
'איך עטלף במעוף מוצא את האחרים?',
'הוא שורק. ומתוך העלה, עטלף אחר עשוי להשיב.',
'במחקר שדה אחד, התגובה החלה בממוצע 178 אלפיות שנייה אחרי תחילת השריקה.',
'האם נוכל ליצור תגובה משלנו?',
'מדדנו את גובה הצליל ואת הקצב בקריאות מוקלטות ושילבנו את הדפוסים לצליל חדש.',
'הקשיבו היטב. האטנו את שני החלקים פי עשרים. תחילה שריקה יורדת ואחריה רצף צלילים גבוהים יותר.',
'עכשיו נשמע את אותה שריקה עם תגובה ארוכה יותר.',
'המחשב יצר את שתי התגובות. אבל הקשיבו למה שקרה כשהחוקרים צפו באותו זוג עטלפים בשני ימים שונים.',
'ביום הראשון העטלף המעופף קרא 25 פעמים בחמש דקות. מהעלה נשמע רק שקט.',
'כעבור שלושה ימים, אותו זוג ושוב 25 קריאות. הפעם ספרו החוקרים 474 קריאות תגובה.',
'אלה הסכומים בניסוי כולו. אי אפשר לדעת איזו שריקה, אם בכלל, הובילה לתגובה מסוימת.',
'בכל 446 הניסויים, כל נקודה מייצגת ניסוי. בזהב מסומנים 191 הניסויים שבהם לא תועדה תגובה.',
'נסו לחזות אם העטלף הזה ישיב. אפשר לראות רק מה קרה בימים קודמים.',
'ב־334 ניסויים חוזרים, ההיסטוריה של הפרט הפחיתה את שגיאת החיזוי הריבועית הממוצעת שלנו בכ־14 אחוזים.',
'אבל נתוני הניסויים כוללים רק את מספר הקריאות. ספריית הצלילים שלנו מגיעה ממחקר אחר.',
'אפשר ללמוד דפוסי גובה וקצב מהצלילים האלה. עדיין איננו יודעים מה ישיב עטלף מסוים.',
'נסו לשרוק בעצמכם. גובה השריקה ואורכה משפיעים על התגובה המדומה. הצליל מהמיקרופון נשאר במכשיר.',
'ומה לגבי הדים? דמיינו שאתם משמיעים צליל קצר בחושך. עץ במרחק חמישה מטרים מחזיר אותו.',
'הקול עובר עשרה מטרים בסך הכול. זה לוקח כ־29 אלפיות שנייה. האזינו למסע הלוך ושוב בהילוך איטי.',
'הצליל השני הוא השתקפות. קריאה חברתית של בעל חיים אחר היא אירוע שונה לגמרי.',
'בישראל, חוקרים קישרו הקלטות של עטלפי פירות מצויים לתצפיות שזיהו מי קרא ומי הקשיב.',
'בחלק מההקלטות המאזין הופך לקורא הבא. גם כששני העטלפים מחליפים תפקידים, הסדר לבדו אינו מוכיח שזו תשובה.',
'בחזרה ביער נשארה שאלה אחת. האם העטלף יפנה אל קול שיצרנו?',
'מעולם לא בדקנו את הצלילים האלה עם עטלפים חיים. בינתיים הרכיבו אוזניות וגלו כמה אפשר לשמוע בשקט.'
]
assert len(he)==len(parts)
json.dump(parts,open('narration.json','w'))
for i,t in enumerate(parts):
 x,s=k.create(t,voice='bf_emma',speed=.965,lang='en-gb')
 loc=np.where(abs(x)>.003)[0]
 x=x[max(0,loc[0]-2200):loc[-1]+2600]
 assert 0<len(x)<s*18 and s==24000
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
A=np.zeros((sr*340,2))
def add(y,t,pan=.5):
 j=round(sr*t)
 A[j:j+len(y)]+=y[:,None]*np.array([(1-pan)**.5,pan**.5])
def stamp(t):
 m,s=divmod(round(t*1000),60000)
 return f'00:{m:02}:{s//1000:02}.{s%1000:03}'
vtt='WEBVTT\n\n'
cues=json.load(open(p/'narration.json'))
he_vtt=vtt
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
 he_vtt+=stamp(t)+' --> '+stamp(t+dur)+'\n'+he[i]+'\n\n'
 spans.append([i,t,t+dur]);t+=dur+([.7,.8,.55,.8,.85,.65,.7,.5,.5][i] if i<=8 else 3.2 if i==len(cues)-1 else .85)
 if i==20:
  a=np.arange(round(sr*.13))/sr
  ping=.18*np.sin(2*np.pi*(3300*a-7500*a*a))*np.sin(np.pi*a/.13)**2
  add(ping,t,.5)
  add(ping*.5,t+200/343,.8)
  for tag,caption in [('en','[Pulse and echo, slowed 20 times]'),('he','[פעימה והד בהאטה פי 20]')]:
   line=stamp(t)+' --> '+stamp(t+1.25)+'\n'+caption+'\n\n'
   if tag=='en':vtt+=line
   else:he_vtt+=line
  spans.append([120,t,t+1.5]);t+=1.65
 if i in [7,8]:
  x=np.fromfile(f'ex{i}.f32',dtype='<f4')
  split=round(.178*20*sr)
  add(x[:split]*.57,t,.34)
  add(x[split:]*.78,t+3.56,.66)
  vtt+=stamp(t)+' --> '+stamp(t+1.5)+'\n[Descending whistle]\n\n'+stamp(t+3.56)+' --> '+stamp(t+5.55)+'\n[Generated reply, '+('nine' if i==7 else 'seventeen')+' syllables]\n\n'
  he_vtt+=stamp(t)+' --> '+stamp(t+1.5)+'\n[שריקה יורדת]\n\n'+stamp(t+3.56)+' --> '+stamp(t+5.55)+'\n[תגובה סינתטית עם '+('תשע' if i==7 else 'שבע עשרה')+' הברות]\n\n'
  spans.append([i+100,t,t+6.0]);t+=6.32
print(spans,t)
Path('../dist/film.vtt').write_text(vtt)
Path('../dist/film-he.vtt').write_text(he_vtt)
Path('../dist/scenes.json').write_text(json.dumps({i:round(a,3) for i,a,b in spans}))
json.dump([spans,t],open('timing.json','w'))
# Original stereo score. Mute the bed for both listening trials.
n=round(t*sr)
s=np.arange(n)/sr
bed=np.full(n,1.)
for i,start,stop in spans:
 if i>=100:bed*=np.clip((np.abs(s-(start+2.97))-3.02)/.35,0.,1.)
bed*=np.clip(s/1.5,0,1)*np.clip((t-s)/2.7,0,1)
for ch in range(2):
 noise=sosfilt(butter(2,[100,1200],'bandpass',fs=sr,output='sos'),rng.normal(size=n))
 A[:n,ch]+=bed*noise*.016
 for i,hz in enumerate([110,164.814,220,261.626,329.63,493.88]):
  phase=2*np.pi*hz*s+np.sin(s*(.31+i*.06)+ch)*.55
  A[:n,ch]+=bed*(.55+.42*np.cos(s*.45+i*1.7+ch*.4))*np.sin(phase)*(.016 if i<3 else .008)
for k,(start,pitch) in enumerate([(tm,[329.63,493.88,440,246.94,392,587.33,293.66][j%7]) for j,tm in enumerate(np.arange(62,t-12,3.45))]+[(0.1,659.25),(1,493.88),(4.6,329.63),(6.4,392),(11.6,493.88),(12.5,440),(17.8,523.25),(20,659.25),(22,587.33),(25,329.63),(29,440),(32,493.88),(36,392),(t-10,440),(t-7,329.63),(t-4.6,659.25),(t-3.8,493.88),(t-3,440)]):
 i=int(sr*start);u=s[i:i+sr*5]-start
 tone=(np.sin(2*np.pi*u*pitch)+.34*np.sin(2*np.pi*u*pitch*2.009)+.11*np.sin(2*np.pi*u*pitch*3.02))
 add(.036*tone*(1-np.exp(-60*u))*np.exp(-1.05*u)*bed[i:i+len(u)],start,.22 if k%2==0 else .78)
sf.write('sound.wav',A[:n],sr)
