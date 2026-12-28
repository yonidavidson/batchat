// Static summaries from data/v41/results.json. Each row is an observed context.
'use strict'
;(()=>{
 const reports={"1":{"C10":{"matrix":[[76,84,59,174],[8,89,1,4],[0,0,0,0],[24,9,23,209]],"ba":0.6182041629364791},"N":{"matrix":[[162,59,45,127],[11,72,12,7],[0,0,0,0],[44,15,27,179]],"ba":0.5978559305041332},"Q":{"matrix":[[176,23,164,30],[5,75,12,10],[0,0,0,0],[6,11,37,211]],"ba":0.6597858942895417},"T":{"matrix":[[37,30,3,323],[8,63,0,31],[0,0,0,0],[17,6,5,237]],"ba":0.53537808805408},"R":{"matrix":[[245,43,95,10],[10,81,4,7],[0,0,0,0],[17,24,26,198]],"ba":0.7215657091969246},"U":{"matrix":[[168,70,88,67],[5,88,3,6],[0,0,0,0],[10,7,8,240]],"ba":0.7319621304760803},"F":{"matrix":[[230,58,46,59],[8,86,1,7],[0,0,0,0],[13,8,4,240]],"ba":0.7780131208467832},"M":{"matrix":[[372,7,1,13],[9,83,3,7],[0,0,0,0],[23,7,9,226]],"ba":0.8710401881238358},"D":{"matrix":[[302,33,17,41],[9,83,1,9],[0,0,0,0],[4,8,5,248]],"ba":0.8393407946499932}},"2":{"C10":{"matrix":[[154,81,141,159],[13,179,27,106],[0,0,0,0],[214,135,66,698]],"ba":0.48858452349194725},"N":{"matrix":[[269,61,57,148],[33,182,21,89],[0,0,0,0],[271,94,82,666]],"ba":0.5537288292146342},"Q":{"matrix":[[107,65,294,69],[72,112,82,59],[0,0,0,0],[147,31,227,708]],"ba":0.39357799433271135},"T":{"matrix":[[87,37,3,408],[2,141,0,182],[0,0,0,0],[161,54,2,896]],"ba":0.467164807605647},"R":{"matrix":[[146,71,262,56],[84,167,20,54],[0,0,0,0],[170,115,205,623]],"ba":0.44883059259359737},"U":{"matrix":[[190,64,139,142],[31,199,7,88],[0,0,0,0],[149,65,58,841]],"ba":0.5743544443174138},"F":{"matrix":[[247,53,86,149],[64,172,3,86],[0,0,0,0],[217,62,31,803]],"ba":0.5707955024266081},"M":{"matrix":[[465,23,18,29],[0,218,10,97],[0,0,0,0],[10,83,78,942]],"ba":0.7954297650859105},"D":{"matrix":[[406,30,37,62],[36,198,2,89],[0,0,0,0],[262,65,27,759]],"ba":0.6833499915707639}}}
 const get=id=>document.getElementById('v41-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const sum=a=>a.reduce((x,y)=>x+y,0)
 const fmt=x=>x.toLocaleString('en-US')
 const ltr=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const pct=x=>(x*100).toFixed(2)+'%'
 const names={
  C10:tr('v40 reference','גרסה 40'),
  N:tr('Within-call network','רשת לניתוח קריאה'),
  T:tr('Decision trees','עצי החלטה'),
  R:tr('Adult call classifiers','מסווגים לבוגרים'),
  Q:tr('Call sequence network','רשת לניתוח רצף'),
  U:tr('Unadjusted blend','שילוב ללא התאמה'),
  F:tr('Blend favoring feeding','שילוב עם דגש על אכילה'),
  D:tr('Channel at setup','ערוץ בכיול'),
  M:tr('Channel on each call','ערוץ בכל קריאה')}
 const describe={
 C10:tr('The best combination from v40 gave equal weight on a log scale to two models. One used local changes in sound and activity, the other measured energy across frequencies.',
 'השילוב המוביל בגרסה 40 נתן משקל שווה בסולם לוגריתמי לשני מודלים. האחד למד משינויים בצליל ובפעילות הסמוכה לקריאה והשני מעוצמת הצליל בתדרים שונים.'),
 N:tr('We divided each call into 64 time slices. A small neural network tracked changes across 28 frequency bands and compared the call with the previous 4 and 24 calls. We combined two training runs.',
 'חילקנו כל קריאה ל־64 מקטעים. רשת עצבית קטנה עקבה אחרי השינויים ב־28 פסי תדר והשוותה את הקריאה ל־4 ול־24 הקריאות שקדמו לה. שילבנו שתי ריצות אימון.'),
 T:tr('Decision trees learned to distinguish calls using syllable lengths, the distribution of sound across frequencies and how fast its intensity changed.',
 'עצי החלטה למדו להבחין בין קריאות לפי אורכי ההברות, התפלגות הצליל בין התדרים וקצב השינוי בעוצמתו.'),
 Q:tr('A recurrent network with 50,836 parameters learned how a call relates to the 12 preceding recordings. We trained it twice on adult groups 9 and 10 and combined the outputs.',
 'רשת מסוג GRU בעלת 50,836 פרמטרים למדה איך הקריאה קשורה ל־12 ההקלטות שקדמו לה. אימנו אותה פעמיים על קבוצות הבוגרים 9 ו־10 ושילבנו את התוצאות.'),
 R:tr('We trained separate linear classifiers on adult groups 9 and 10. They compared sound and recent activity over short and long windows. We averaged their probabilities.',
 'אימנו מסווגים ליניאריים בנפרד על קבוצות הבוגרים 9 ו־10. הם השוו צליל ופעילות בחלונות קצרים וארוכים. חישבנו ממוצע של ההסתברויות שלהם.'),
 U:tr('We combined the predictions from the four new models and v40, averaging their scores on a log scale. The decision trees received half as much weight as each of the other models.',
 'שילבנו את התחזיות של ארבעת המודלים החדשים ושל גרסה 40 בסולם לוגריתמי. נתנו לעצי ההחלטה חצי מהמשקל של כל אחד מהמודלים האחרים.'),
 F:tr('Our primary model combines two neural networks with the adult call classifiers, the trees and v40. To address missed feeding calls, we multiplied the feeding score by 1.6 and the threat score by 0.75 before normalizing.',
 'המודל הראשי משלב שתי רשתות עצביות עם המסווגים לבוגרים, עצי ההחלטה וגרסה 40. כדי לצמצם החמצות כפלנו את ציון האכילה ב־1.6 ואת ציון האיום ב־0.75 לפני נרמול.'),
 D:tr('During calibration we taught a classifier to infer the recording channel from sound and activity. We used its estimate to adjust the feeding score in model F. After calibration it received no channel labels.',
 'בכיול לימדנו מסווג להסיק מהצליל ומהפעילות באיזה ערוץ הוקלטה הקריאה. לפי ההערכה שלו עדכנו את ציון האכילה במודל F. אחרי הכיול הוא לא קיבל את פרטי הערוץ.'),
 M:tr('This model reads the channel of each recording. It raises the feeding score of model U on the channel the convolutional network associated most with feeding in week one, and lowers it on the other.',
 'המודל מקבל את ערוץ ההקלטה בכל קריאה. הוא מעלה את ציון האכילה של מודל U בערוץ שרשת הקונבולוציה קישרה יותר לאכילה בשבוע הראשון ומוריד אותו בערוץ האחר.')}
 const labels=[tr('Feeding','אכילה'),tr('Mating protest','מחאה בעת הזדווגות'),null,tr('Sleep cluster','קבוצת שינה')]
 let group='all',key='F'
 const keys=["F", "U", "Q", "N", "T", "R", "C10", "D", "M"]
 const ids=['all','1','2']
 function scores(k){
  const parts=(group==='all'?['1','2']:[group]).map(g=>reports[g][k])
  const m=parts[0].matrix.map((row,i)=>row.map((_,j)=>sum(parts.map(x=>x.matrix[i][j]))))
  return {m,ba:sum(parts.map(x=>x.ba))/parts.length,total:sum(m.map(sum)),correct:sum(m.map((row,i)=>row[i]))}
 }
 function setup(where,k){
  const b=document.createElement('button')
  b.id='v41-'+where+'-'+k
  b.type='button'
  b.setAttribute('aria-controls',where==='groups'?'v41-models v41-calls v41-missed':'v41-calls v41-missed')
  b.onclick=()=>{if(where==='groups')group=k;else key=k;render()}
  get(where).appendChild(b)
  return b
 }
 for(const g of ids)setup('groups',g).textContent=g==='all'?tr('Both','שתיהן'):tr('Colony ','מושבה ')+g
 for(const k of keys){
  if(k==='D'){
   const separator=document.createElement('p')
   separator.textContent=tr('Also uses recording channel','כולל מידע על ערוץ ההקלטה')
   get('models').appendChild(separator)
  }
  setup('models',k)
 }
 function render(){
  const old=scores('C10'),x=scores(key)
  for(const g of ids)get('groups-'+g).setAttribute('aria-pressed',g===group)
  for(const k of keys){
   const b=get('models-'+k),score=scores(k).ba,diff=(score-old.ba)*100
   b.setAttribute('aria-pressed',k===key)
   b.innerHTML='<span>'+names[k]+'</span><b dir="ltr">'+pct(score)+'</b><small class="'+(diff>0?'positive':diff<0?'negative':'')+'" dir="ltr">'+(k==='C10'?'—':(diff>0?'+':diff<0?'−':'')+Math.abs(diff).toFixed(2))+'</small>'
  }
  get('picked').innerHTML=names[key]+(key==='C10'?'':' · '+ltr(key))
  get('explain').textContent=describe[key]
  get('bars').innerHTML=[0,1,3].map(i=>{
   const row=x.m[i],total=sum(row),rate=row[i]/total
   return '<div data-context="'+i+'"><span>'+labels[i]+'</span><small>'+ltr(fmt(row[i])+' / '+fmt(total))+'</small><b dir="ltr">'+pct(rate)+'</b><i aria-hidden="true"><u style="width:'+pct(rate)+'"></u><em style="inset-inline-start:'+pct(old.m[i][i]/total)+'"></em></i></div>'
  }).join('')+'<p>'+tr('White markers show the previous model. Counts and bars pool calls in the selected colonies.','הסימן הלבן מציין את ביצועי המודל הקודם. הפסים והספירות מסכמים את הקריאות במושבות שנבחרו.')+'</p>'
  get('sleep').innerHTML=[x.m[3][3],sum(x.m.slice(0,3).map(r=>r[3]))].map((n,i)=>'<div><strong>'+ltr(fmt(n))+'</strong><span>'+[tr('Sleep hits','זיהויי שינה נכונים'),tr('False sleep alerts','התרעות שווא על שינה')][i]+'</span></div>').join('')
  const feeding=x.m[0]
  const [missed,sleep,protest,threat]=[sum(feeding)-feeding[0],feeding[3],feeding[1],feeding[2]].map(n=>ltr(fmt(n)))
  get('missed').innerHTML='<b>'+tr(missed+' missed feeding calls',missed+' קריאות אכילה שהוחמצו')+'</b><p>'+tr(
   'The model labeled '+sleep+' as sleep interactions, '+protest+' as mating protests and '+threat+' as threat displays.',
   'המודל סיווג '+sleep+' מהן כאינטראקציות בקבוצת השינה, '+protest+' כמחאה בעת הזדווגות ו־'+threat+' כתצוגות איום.')+'</p>'
  get('count').innerHTML=tr(ltr(fmt(x.correct))+' of '+ltr(fmt(x.total))+' calls classified correctly.',ltr(fmt(x.correct))+' מתוך '+ltr(fmt(x.total))+' קריאות סווגו נכון.')
 }
 render()
 if(I18N.he){
  document.title='BatChat · זיהוי קריאות אכילה'
  get('title').innerHTML='אכילה <em>או מנוחה?</em>'
  get('film-title').textContent='קריאה בזמן הארוחה'
  get('intro').textContent='שילבנו שתי רשתות עצביות קטנות עם שלושה מודלים נוספים וזיהינו 477 מתוך 928 קריאות אכילה, לעומת 230 בעבר. שיעור הזיהוי הממוצע עלה ל־67.44% בלי שעת היום ובלי פרטי ערוץ ההקלטה. בבדיקה נפרדת עם הערוץ בכל קריאה הגענו ל־83.32%.'
  get('scoreTitle').textContent='שיעור זיהוי ממוצע בלי פרטי הערוץ'
  get('gain').textContent='2,733 קריאות · 55.34% בגרסה 40'
  get('jump').textContent='איך זה עובד? ↓'
  get('plan').textContent='תוכנית הניסוי'
 }
 get('k1').textContent=tr('01   /   MODEL COMPARISON','01   /   השוואת המודלים')
 get('results').innerHTML=tr('Which calls did we <em>recognize?</em>','אילו קריאות <em>זיהינו?</em>')
 get('where').textContent=tr('Our primary model improved from 61.82% to 77.80% in colony 1 and from 48.86% to 57.08% in colony 2. It recognized 136 more sleep interactions and made 142 fewer false sleep predictions, but missed 10 more mating protests.','המודל הראשי השתפר מ־61.82% ל־77.80% במושבה 1 ומ־48.86% ל־57.08% במושבה 2. הוא זיהה עוד 136 אינטראקציות בקבוצת השינה וחסך 142 התרעות שווא על שינה, אך החמיץ עוד 10 קריאות מחאה בעת הזדווגות.')
 get('control').innerHTML='<strong dir="ltr">60.65%</strong><div><h3 id="v41-robust">'+tr('What if we exclude group 9 entirely?', 'מה קורה כשמוציאים את כל קבוצה 9?')+'</h3><p>'+tr(
  'Two test bats once lived in that room. As an extra check, we repeated training without any of its recordings. The primary model still beat v40 in both colonies (66.72% and 54.58%) and recognized 331 feeding calls. Model M fell to 57.72% after choosing the opposite channel in colony 1.',
  'שני עטלפים ממושבות הבדיקה חיו בעבר בחדר הזה. בבדיקה נוספת חזרנו על האימון בלי אף הקלטה מהחדר. המודל הראשי עדיין עבר את גרסה 40 בשתי המושבות (66.72% ו־54.58%) וזיהה 331 קריאות אכילה. מודל M בחר בערוץ השני במושבה 1 והתוצאה שלו ירדה ל־57.72%.')+'</p></div>'
 get('choose').textContent=tr('Compare models by colony','השוואת המודלים לפי מושבה')
 get('models').setAttribute('aria-label',tr('Model comparison','השוואת מודלים'))
 get('groups').setAttribute('aria-label',tr('Choose colony','בחירת מושבה'))
 get('head').innerHTML=[tr('Model','מודל'),tr('Recall','זיהוי'),tr('Change','שינוי')].map(v=>'<span>'+v+'</span>').join('')
 get('note').textContent=tr('Change in percentage points from v40. We average recall across the three observed contexts and then weight the colonies equally.','השינוי מוצג בנקודות אחוז לעומת גרסה 40. חישבנו ממוצע של שיעורי הזיהוי בשלושת המצבים שנצפו, ואז נתנו משקל שווה לשתי המושבות.')
 get('definition').textContent=tr('All four predictions remained possible. Neither colony had labeled threat displays, so every such prediction counted as an error. “Sleep” means an interaction among resting bats.','המודל עדיין יכול לבחור בין ארבע תשובות. בשתי המושבות לא היו דוגמאות שתויגו כתצוגת איום, ולכן כל חיזוי כזה נחשב לטעות. ״שינה״ מציינת אינטראקציה בין עטלפים במנוחה.')
 get('k2').textContent=tr('02   /   STUDY DESIGN','02   /   איך בדקנו')
 get('method').innerHTML=tr('How the models <em>learned.</em>','איך המודלים <em>למדו?</em>')
 get('context').textContent=tr('One network tracked changes within each call and reached 57.58% on its own. The other followed a sequence of 12 earlier calls and reached 52.67%. Combining both with decision trees, adult call models and v40 gave us 65.32%. Giving feeding more weight and threat displays less brought that to 67.44%.','רשת אחת עקבה אחרי שינויים בתוך הקריאה והגיעה לבדה ל־57.58%. השנייה למדה מרצף של 12 קריאות קודמות והגיעה ל־52.67%. כששילבנו אותן עם עצי החלטה, מודלים של קריאות בוגרים וגרסה 40 הגענו ל־65.32%. הגדלת המשקל לאכילה והקטנתו לתצוגות איום העלו את התוצאה ל־67.44%.')
 get('steps').innerHTML=[
 [tr('Filter the calls','סינון הקריאות'),tr('We added recordings from group 9. We excluded all calls where either participant also belonged to a test colony. Those bats may still be audible in the background.', 'הוספנו הקלטות מקבוצה 9. הסרנו כל קריאה שבה אחד המשתתפים המתועדים השתייך גם למושבת בדיקה. ייתכן שעדיין שומעים את העטלפים האלה ברקע.')],
 [tr('Train a small network','אימון רשת קטנה'),tr('We trained a neural network with 84,932 parameters on 14,389 calls from groups 9, 10, 16 and 17. During training we sampled rare contexts more often.', 'אימנו רשת עצבית בת 84,932 פרמטרים על 14,389 קריאות מקבוצות 9, 10, 16 ו־17. באימון דגמנו בתדירות גבוהה יותר קריאות ממצבים נדירים.')],
 [tr('Replay in order','בדיקה לפי הסדר'),tr('We calibrated on seven days of unlabeled calls. No model received the time of day or bat identity. We then scored 760 calls in colony 1 and 1,973 in colony 2, with access only to the present and past.', 'כיילנו בעזרת שבעה ימי הקלטות ללא תוויות. המודלים לא קיבלו את שעת היום או את זהות העטלפים. אחר כך בדקנו 760 קריאות במושבה 1 ו־1,973 במושבה 2. בכל שלב השתמשנו במידע שהיה זמין עד אותו רגע בלבד.')]]
 .map(([h,t],i)=>'<div><b>0'+(i+1)+'</b><h3>'+h+'</h3><p>'+t+'</p></div>').join('')
 const findings=[
  [tr('What did the networks add?','כמה תרמו הרשתות?'),
   tr('After scoring, we removed both neural networks from the primary model and kept the other settings fixed. Recall fell from 67.44% to 64.22%. The networks contributed 3.23 percentage points, calculated before rounding.',
   'לאחר חישוב התוצאות הסרנו את שתי הרשתות מהמודל הראשי והשארנו את יתר ההגדרות ללא שינוי. שיעור הזיהוי ירד מ־67.44% ל־64.22%. התרומה של שתי הרשתות הייתה 3.23 נקודות אחוז, לפי הנתונים לפני עיגול.')],
  [tr('What did the channel reveal?','מה גילה ערוץ ההקלטה?'),
   tr('The recording setup itself can give away the context. Using channel data only during calibration gave 76.13% mean recall. With channel data on every call, it reached 83.32% and the model identified 837 of 928 feeding calls.','כשסיפקנו את ערוץ ההקלטה רק בשבוע הכיול, שיעור הזיהוי הממוצע הגיע ל־76.13%. כשהערוץ היה זמין בכל קריאה, הוא הגיע ל־83.32% והמודל זיהה 837 מתוך 928 קריאות אכילה. מערך ההקלטה עצמו עשוי להסגיר את ההקשר, ולכן משתי התוצאות האלה אי אפשר ללמוד כמה מידע יש בקריאות עצמן.'),
   tr('In colony 2, all 489 scored calls on the channel selected during calibration were feeding interactions. Predicting feeding on the selected channel and sleep on the other scored 62.64% across colonies but missed every mating protest. Swapping channels in model M cut its score from 83.32% to 27.65%.',
   'במושבה 2 כל 489 הקריאות שנבדקו בערוץ שנבחר בכיול היו קריאות אכילה. כלל פשוט שחזה אכילה בערוץ הנבחר ושינה באחר הגיע ל־62.64% בשתי המושבות יחד והחמיץ כל קריאת מחאה בעת הזדווגות. כשהחלפנו בין הערוצים במודל M הציון ירד מ־83.32% ל־27.65%.')],
  [tr('Will this generalize?','האם זה יעבוד במושבות נוספות?'),
   tr('We fixed the comparison before scoring, then ran the extra checks above. Omitting one of 13 weeks at a time, the primary model improved on v40 by 11.21 to 13.54 points. The summer colonies were the same ones we examined in v39 and v40. With only two colonies, the gain was not statistically significant in a two-sided sign-flip test (p = 0.50).',
   'קבענו את ההשוואה מראש וערכנו את הבדיקות הנוספות שלעיל אחרי חישוב הציונים. כשהשמטנו בכל פעם שבוע אחר מתוך 13, השיפור של המודל הראשי לעומת גרסה 40 נע בין 11.21 ל־13.54 נקודות אחוז. אלה אותן שתי מושבות קיץ שבדקנו בגרסאות 39 ו־40. השיפור לא היה מובהק במבחן דו־צדדי של היפוך סימן ברמת המושבה (p = 0.50).')]]
 get('limit').innerHTML=findings.map(([title,...copy])=>'<h3>'+title+'</h3><div>'+copy.map(t=>'<p>'+t+'</p>').join('')+'</div>').join('')
 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 function openMovie(play){
  stop()
  if(!dialog.open)dialog.showModal()
  if(!film.getAttribute('src'))film.src='transfer-v41.mp4?v=4100000001'
  if(track.track)track.track.mode='showing'
  if(play)film.play().catch(()=>{})
 }
 get('watch').onclick=()=>openMovie(true)
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>{
  film.pause()
  if(location.hash==='#v41-cinema')history.replaceState(null,'',location.pathname+location.search)
 }
 film.onerror=()=>{get('film-error').hidden=false}
 // A shared link opens the captioned player on its poster. Sound starts on a tap.
 const fromLink=()=>{if(location.hash==='#v41-cinema')openMovie(false)}
 window.addEventListener('hashchange',fromLink)
 fromLink()
})()
