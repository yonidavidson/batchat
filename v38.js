// Published aggregates, ordered by observed context then predicted context.
// No per-call inference happens in this viewer.
'use strict'
;(()=>{
 const data={"D":{"16":[[614,65,95,492],[3,53,13,53],[15,1,18,40],[176,828,414,4271]],"17":[[681,66,87,685],[1,44,8,78],[2,8,17,62],[108,609,231,4348]]},"S":{"16":[[725,70,60,411],[5,56,7,54],[19,1,12,42],[217,844,292,4336]],"17":[[823,74,75,547],[2,46,6,77],[3,8,19,59],[129,615,187,4365]]},"E":{"16":[[990,40,61,175],[9,56,5,52],[22,2,20,30],[490,615,378,4206]],"17":[[1124,43,98,254],[10,47,5,69],[9,6,24,50],[284,476,218,4318]]}}, tests={"S":[0.0071506500244140625,0.0390625],"E":[1.9073486328125e-05,0.00390625]}, weeks={"S":[0.06051666164708824,0.02029284885155986,0.08295026732311597,0.07417555576775268,0.28363254445027714,0.16595680541266383,0.0729984248960147,0.14974125740861777,0.3099162522554151,0.019568600430615035,0.38587850638945775,0.08372307507561694,-0.3730473309588983,-0.10700502175541202,0.049658248719108435,0.28313841385541805,0.17153904279266866,0.16370374988933126,0.1962037875019251,0.120006241460306,-0.000498233264608499],"E":[0.2386808102882114,0.06361488265220663,0.5420087193151611,0.17122267919765644,1.1359213559715728,0.7449527185172284,0.08657435029988189,0.557763356114745,0.682967360351607,0.7498517859727261,0.3816236134712775,0.3756373347306244,0.9463749448434737,0.13338804627717332,0.12194092131447362,-0.16752166137109567,0.7011180204207259,0.8301249109140334,0.5668991481237302,0.10757934535601577,0.0882409273862256]}
 const get=id=>document.getElementById('v38-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const sum=xs=>xs.reduce((v,x)=>v+x,0)
 const n=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const num=x=>n(x.toLocaleString('en-US'))
 const pct=x=>n(x.toFixed(2)+'%')
 const sign=x=>n((x>0?'+':x<0?'−':'')+Math.abs(x).toLocaleString('en-US'))
 const ba=m=>25*sum(m.map((r,i)=>r[i]/sum(r)))
 const labels=['Feeding','Mating protest','Perch display','Sleep cluster'].map(I18N.t)
 const name={S:tr('Same training labels','אותן תוויות אימון'),E:tr('More training labels','תוויות אימון נוספות')}
 if(I18N.he){
  document.title='BatChat · אכילה או מנוחה?'
  get('title').innerHTML='אכילה <em>או מנוחה?</em>'
  get('intro').textContent='רבות מהקריאות שסווגו בטעות כקריאות שינה נשמעו בזמן אכילה. עם דוגמאות מתויגות נוספות ממושבת האימון, המודל החדש נתן 780 התרעות שווא פחות, אך החמיץ עוד 95 קריאות שינה.'
  get('scoreTitle').textContent='ממוצע הדיוק המאוזן'
  get('gain').innerHTML='14,186 קריאות · '+pct(46.37)+' בגרסה 37'
  get('jump').textContent='לתוצאות לאורך 21 שבועות ↓'
  get('film-title').textContent='אכילה או מנוחה?'
  get('all').textContent='שתיהן'
 }
 get('k1').textContent=tr('01   /   THE TRADE-OFF','01   /   מה הרווחנו ומה המחיר')
 get('errors').innerHTML=tr('Which errors <em>changed?</em>','אילו טעויות <em>השתנו?</em>')
 get('cohort').innerHTML=tr('We revisited 14,186 calls from groups 16 and 17. Observers knew the situation but could not identify the caller. Each model learned from labels in the opposite colony. Here, “sleep” means an interaction in a resting group.',
  'חזרנו ל־14,186 קריאות מקבוצות 16 ו־17. החוקרים זיהו את ההקשר אך לא יכלו לקבוע מי קרא. כל מודל למד מתוויות של המושבה האחרת. ״שינה״ מציינת כאן אינטראקציה בקבוצת עטלפים במנוחה.')
 get('more').textContent=tr('Compare recall in all four situations','השוואת שיעורי הזיהוי בכל ארבעת המצבים')
 const gs=['all','16','17']
 let group='all', model='E'
 function stats(k){
  const G=group==='all'?['16','17']:[group]
  const a=G.map(g=>data[k][g])
  const m=a[0].map((r,i)=>r.map((v,j)=>sum(a.map(x=>x[i][j]))))
  return {score:sum(a.map(ba))/a.length,fp:sum(m.slice(0,3).map(r=>r[3])),feed:m[0][3],tp:m[3][3],m}
 }
 function render(){
  const base=stats('D'), curr=stats(model)
  for(const g of gs)get(g).setAttribute('aria-pressed',g===group)
  for(const k of ['E','S']){
   const b=get(k)
   b.setAttribute('aria-pressed',k===model)
   b.innerHTML='<span>'+name[k]+'</span><strong>'+pct(stats(k).score)+'</strong>'
  }
  const row=(key,label,total)=>{
   const track=(tag,v)=>'<div class="v38-band"><span>'+n(tag)+'</span><i><u style="width:'+100*v/total+'%"></u></i><strong>'+num(v)+'</strong></div>'
   return '<div data-measure="'+key+'"><div class="v38-label"><span>'+label+'</span><b>'+sign(curr[key]-base[key])+'</b></div>'+track('v37',base[key])+track('v38',curr[key])+'</div>'
  }
  const totals=base.m.map(sum)
  get('bars').innerHTML=row('fp',tr('False sleep alerts','התרעות שווא על שינה'),sum(totals.slice(0,3)))+
   row('feed',tr('Of those, calls during feeding','מתוכן, קריאות בזמן אכילה'),totals[0])+
   row('tp',tr('Sleep calls identified','קריאות שינה שזוהו'),totals[3])
  get('bars').innerHTML+='<small>'+tr('Bar lengths show the share of eligible calls for each measure. Numbers are counts.','אורך כל פס מציין את החלק היחסי מתוך הקריאות הרלוונטיות למדד. המספרים מציינים כמה קריאות נספרו.')+'</small>'
  const title=group==='all'?tr('Both groups · Mean balanced accuracy','שתי הקבוצות · ממוצע הדיוק המאוזן'):tr('Group '+group+' · Balanced accuracy','קבוצה '+group+' · דיוק מאוזן')
  const strategy=model==='E'?tr('We added training examples where the behavior was known but the speaker was unclear. These calls came from the training colony only.','הוספנו דוגמאות אימון שבהן ההקשר היה ידוע וזהות הקורא לא הייתה ברורה. כל הדוגמאות הנוספות הגיעו ממושבת האימון בלבד.'):tr('We kept the same training labels as in v37. The new model adds a longer acoustic history and a second check on sleep predictions.','שמרנו על אותן תוויות אימון כמו בגרסה 37. המודל החדש נעזר בהיסטוריה ארוכה יותר ובבדיקה נוספת של תחזיות השינה.')
  get('summary').innerHTML='<span>'+title+'</span><strong dir="ltr">'+pct(base.score)+' <i>→</i> '+pct(curr.score)+'</strong>'+
   '<b>'+n('+'+(curr.score-base.score).toFixed(2))+' '+tr('percentage points','נקודות אחוז')+'</b><p>'+strategy+'</p><p>'+tr('Balanced accuracy gives equal weight to each situation. For both groups we average the two scores and add up the counts.','בדיוק מאוזן לכל מצב משקל שווה. בתצוגה המשותפת חישבנו ממוצע של שני הציונים וסכמנו את מספרי הקריאות.')+'</p>'
  get('table').innerHTML='<table><thead><tr><th scope="col">'+tr('Situation','מצב')+'</th><th scope="col">v37</th><th scope="col">v38</th></tr></thead><tbody>'+labels.map((label,i)=>'<tr><th scope="row">'+label+'</th>'+[base,curr].map(r=>'<td>'+pct(100*r.m[i][i]/totals[i])+'<small>'+n(r.m[i][i].toLocaleString('en-US')+' / '+totals[i].toLocaleString('en-US'))+'</small></td>').join('')+'</tr>').join('')+'</tbody></table><small>'+tr('The joint view pools the calls in each row. The balanced score above averages the two groups separately.','בתצוגה המשותפת כל שורה מסכמת את הקריאות משתי הקבוצות יחד. ציון הדיוק המאוזן למעלה נותן לכל קבוצה משקל שווה.')+'</small>'
 }
 for(const g of gs)get(g).onclick=()=>{group=g;render()}
 for(const k of ['E','S'])get(k).onclick=()=>{model=k;render()}
 render()
 get('k2').textContent=tr('02   /   A PAIRED TEST','02   /   בדיקה מזווגת')
 get('repeat').innerHTML=tr('Did it hold <em>week to week?</em>','האם השיפור <em>נשמר לאורך זמן?</em>')
 get('testnote').textContent=tr('Both groups contribute to each week. A mint bar above the line means that week helped the new model. Gold below the line favors v37. Each chart uses its own scale.','כל שבוע כולל את שתי הקבוצות. פס ירוק מעל הקו מציין תרומה לשיפור במודל החדש. פס זהוב מתחת לקו מציין יתרון לגרסה 37. לכל תרשים קנה מידה משלו.')
 get('test').innerHTML=['E','S'].map(k=>{
  const a=weeks[k], cap=Math.max(...a.map(Math.abs)), wins=a.filter(x=>x>0).length
  const b=a.map(x=>'<i class="'+(x>0?'up':'down')+'" style="height:'+Math.max(2,Math.abs(x)*56/cap)+'px"></i>').join('')
  return '<div><h3>'+name[k]+'</h3><p>'+tr(wins+' of 21 weeks favored v38',wins+' מתוך 21 שבועות לטובת גרסה 38')+'</p><div class="v38-chart" aria-hidden="true" dir="ltr">'+b+'</div><div class="v38-ticks" dir="ltr"><span>1</span><span>11</span><span>21</span></div><strong>'+n('p = '+tests[k][0].toFixed(k==='E'?6:4))+'</strong><p>'+tr('Two-week blocks','בחלוקה לשבועיים')+' · '+n('p = '+tests[k][1].toFixed(4))+'</p></div>'
 }).join('')
 get('limit').innerHTML=tr('We fixed two comparisons against v37 before scoring this round. We tested every combination of signs for the 21 weekly differences, keeping both groups together, and adjusted for two tests with Holm’s method. These results assume the weekly signs can vary independently. The same bats recur across weeks and both colonies were studied before. We need new colonies to test generalization.',
 'קבענו מראש שתי השוואות לגרסה 37 לפני חישוב הציונים בסבב הזה. בדקנו את כל הצירופים של היפוך סימני ההפרשים השבועיים, תוך שמירה על שתי הקבוצות יחד, ותיקנו לשתי השוואות בשיטת הולם. המבחן מניח שסימני ההפרשים יכולים להשתנות באופן בלתי תלוי משבוע לשבוע. אותם עטלפים חוזרים לאורך התקופה ושתי המושבות כבר נבדקו בעבר. כדי לבחון הכללה דרושות מושבות חדשות.')
 get('k3').textContent=tr('03   /   MODEL DESIGN','03   /   איך המודל עובד')
 get('method').innerHTML=tr('A second look at <em>sleep calls.</em>','בדיקה נוספת <em>לקריאות שינה.</em>')
 get('steps').innerHTML=[
  [tr('Learn the sound','ללמוד את הצליל'),tr('We hid parts of the acoustic features and trained a Transformer to reconstruct them using up to 64 earlier calls. It learned from both colonies without behavior labels or the time of day.','הסתרנו חלק ממאפייני הצליל ואימנו מודל Transformer לשחזר אותם בעזרת עד 64 קריאות קודמות. הוא למד מהקלטות שתי המושבות בלי תוויות התנהגות ובלי שעת ההקלטה.')],
  [tr('Adapt to a colony','להתאים למושבה'),tr('We ranked features within each colony using the full batch of unlabeled recordings. This calibration needs a collection from the new group before classification.','דירגנו את המאפיינים בכל מושבה בנפרד לפי כל ההקלטות, ללא תוויות. כדי לכייל כך את המודל נדרש אוסף הקלטות ממושבת היעד לפני הסיווג.')],
  [tr('Check for feeding','לבדוק אם זו אכילה'),tr('A second network checks every sleep prediction. It changes the label to feeding only if its feeding score reaches 0.70. We fixed this threshold before scoring.','רשת נוירונים נוספת בודקת כל תחזית שינה. היא משנה אותה לאכילה רק אם ציון האכילה מגיע ל־0.70. קבענו את הסף לפני בדיקת התוצאות.')]
 ].map(([h,t],i)=>'<div><b>0'+(i+1)+'</b><h3>'+h+'</h3><p>'+t+'</p></div>').join('')
 get('controls').innerHTML='<h3>'+tr('What helped most?','מה תרם לשיפור?')+'</h3><p>'+tr('The larger gain came with extra training labels. For a standalone Transformer, calibration raised the mean from 48.36% to 51.65%. Adding masked pretraining yielded 48.05%. The specialist also had a cost. In the expanded model it prevented 126 false alerts but lost 225 correct sleep predictions compared with the same model without the extra check.',
 'השיפור הגדול יותר התקבל עם תוויות האימון הנוספות. במודל Transformer לבדו, הכיול העלה את הממוצע מ־48.36% ל־51.65%. לאחר הוספת אימון מקדים בשחזור צלילים הגענו ל־48.05%. גם לבדיקת האכילה היה מחיר. במודל המורחב היא מנעה 126 התרעות שווא, אך בגללה אבדו 225 זיהויי שינה נכונים בהשוואה לאותו מודל ללא הבדיקה.')+'</p>'
 get('benchmark').innerHTML='<h3>'+tr('What about group 16 in the full archive?','ומה קרה בקבוצה 16 בארכיון המלא?')+'</h3><div><p>'+tr('In a separate exploratory search across 3,600 settings, we used the original 12,096 calls with known speakers. The archive model could use earlier and later sounds, their spacing and context transitions. It also used a Transformer trained on labeled examples. We withheld the hour of day.',
 'בניסוי נפרד בדקנו 3,600 הגדרות על 12,096 הקריאות המקוריות שבהן זהות הקורא ידועה. מודל הארכיון נעזר בקריאות קודמות ומאוחרות, במרווחים ביניהן ובמעברים בין מצבים. הוא שילב גם מודל Transformer שאומן על דוגמאות מתויגות, ללא שעת ההקלטה.')+'</p><p>'+tr('In group 16, balanced accuracy rose from 70.71% to <strong>74.57%</strong>. We identified 3,327 of 4,259 sleep calls, up from 3,101, with 64 false alerts instead of 65. In group 17, the score barely changed, from 62.59% to 62.61%. We found 5,022 sleep calls, up from 4,982, and false alerts fell from 237 to 233.',
 'בקבוצה 16 הדיוק המאוזן עלה מ־70.71% ל־<strong>74.57%</strong>. זיהינו 3,327 מתוך 4,259 קריאות שינה לעומת 3,101 בגרסה הקודמת, עם 64 התרעות שווא לעומת 65. בקבוצה 17 הדיוק כמעט לא השתנה ועלה מ־62.59% ל־62.61%. זיהינו 5,022 קריאות שינה לעומת 4,982, והתרעות השווא ירדו מ־237 ל־233.')+'</p><p>'+tr('One setting reached 75.04% in group 16 but fell to 61.06% in group 17. We selected a model that found more sleep calls with fewer false alarms in both groups. The weekly tests above apply only to the separate 14,186-call comparison.',
 'הגדרה אחת הגיעה ל־75.04% בקבוצה 16 אך ירדה ל־61.06% בקבוצה 17. בחרנו במודל שזיהה יותר קריאות שינה עם פחות התרעות שווא בשתי הקבוצות. מבחני המובהקות למעלה מתייחסים רק לבדיקה הנפרדת על 14,186 הקריאות.')+'</p></div>'
 get('controls').innerHTML+='<p>'+tr('An exploratory model using only the matched training examples and a specialist reached 56.45%, but lost 1,015 correct sleep predictions versus v37. We report the two planned comparisons above.', 'בבדיקת המשך, מודל שהתבסס רק על דוגמאות אימון מאותו סוג ועל רשת לבדיקת אכילה הגיע ל־56.45%, אך איבד 1,015 זיהויי שינה נכונים בהשוואה לגרסה 37. למעלה מוצגות שתי ההשוואות שתוכננו מראש.')+'</p>'
 get('controls').innerHTML+='<p>'+tr('With calibration frozen after just seven days, mean balanced accuracy on the remaining 13,996 calls rose from 38.02% to 40.86% with extra labels. But false sleep alerts increased from 1,722 to 1,940.', 'כשהגבלנו את הכיול לשבוע הראשון, הדיוק המאוזן הממוצע ב־13,996 הקריאות הבאות עלה מ־38.02% ל־40.86% במודל עם התוויות הנוספות. עם זאת התרעות השווא על שינה עלו מ־1,722 ל־1,940.')+'</p>'
 get('controls').innerHTML+='<h3>'+tr('Can we keep learning without future calls?', 'מה קורה אם מעדכנים את הכיול תוך כדי ההקלטה?')+'</h3><p>'+tr('We replayed those same 13,996 calls in order. After the first week we adjusted the sound reference using only earlier calls, without their labels. With that update in both models, balanced accuracy went from 46.27% to <strong>54.97%</strong> with the extra training labels. False alerts fell from 1,315 to 698. We recovered 138 more sleep calls in group 16 and lost 65 in group 17. This was a follow-up simulation on archived calls.', 'השמענו למודל את אותן 13,996 קריאות לפי הסדר. אחרי שבוע הכיול עדכנו את טווחי הצליל לפי קריאות קודמות בלבד, בלי לדעת את התוויות שלהן. כששני המודלים השתמשו בכיול מתעדכן, הדיוק המאוזן עלה מ־46.27% במודל הקודם ל־<strong>54.97%</strong> במודל עם תוויות האימון הנוספות. התרעות השווא ירדו מ־1,315 ל־698. בקבוצה 16 זיהינו עוד 138 קריאות שינה ובקבוצה 17 החמצנו עוד 65. זו הדמיה על הקלטות מהארכיון.')+'</p>'
 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 get('watch').onclick=()=>{
  stop()
  dialog.showModal()
  if(!film.getAttribute('src'))film.src='context-v38.mp4?v=3800000001'
  if(track.track)track.track.mode='showing'
  film.play().catch(()=>{})
 }
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>film.pause()
 film.onerror=()=>{get('film-error').hidden=false}
})()
