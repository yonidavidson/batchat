// Aggregate counts from data/v34/{call,caller}.json. Rows are the recorded context, columns the predicted one.
// The two scenarios use the same calls and the same order of contexts (3, 9, 10, 12).
'use strict'
;(()=>{
 const cases = [
  {gmm:[[187,15,29,25],[12,155,24,56],[54,16,153,80],[156,131,156,881]],
   model:[[230,2,15,9],[4,215,11,17],[19,17,226,41],[32,64,180,1048]],
   earlier:67.1526492, flat:82.7448868, hierarchy:80.1351571, ci:[15.3925104, 24.9542776]},
  {gmm:[[138,21,23,74],[54,94,5,94],[86,22,80,115],[210,112,114,888]],
   model:[[204,10,26,16],[29,123,25,70],[65,27,155,56],[102,61,185,976]],
   earlier:52.3147071, flat:63.4395057, hierarchy:60.4967793, ci:[12.3015799, 20.9968053]},
 ]
 const get=id=>document.getElementById('v34-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const n=x=>x.toLocaleString('en-US')
 const pct=x=>x.toFixed(1)+'%'
 const signed=x=>(x>0?'+':'')+x.toFixed(1)
 const sum=row=>row.reduce((a,b)=>a+b,0)
 const ba=matrix=>matrix.reduce((a,row,i)=>a+25*row[i]/sum(row),0)
 const base=tr('Reconstructed study method','שחזור שיטת המחקר')
 const model=tr('BatChat v34 · Fusion','המודל המשולב שלנו')
 const settings=['Feeding','Mating protest','Perch display','Sleep cluster'].map(I18N.t)
 const accent='var(--mint)',gold='var(--gold)'
 let test=0,setting=3
 function metric(label,value,color){
  return '<div style="--tone:'+color+'"><div class="v34-label"><span>'+label+'</span><bdi dir="ltr">'+pct(value)+'</bdi></div>'+
   '<div class="v34-track" aria-hidden="true"><i style="width:'+value+'%"></i></div></div>'
 }
 function breakdown(name,row,color){
  const total=sum(row)
  const rate=pct(100*row[setting]/total)
  const cls=i=>i===setting?'hit':''
  const numbers=row.map((value,i)=>'<div class="'+cls(i)+'">'+
   '<div class="v34-distribution" aria-hidden="true"><i style="width:'+100*value/total+'%"></i></div>'+
   '<bdi>'+n(value)+'</bdi>'+settings[i]+'</div>').join('')
  return '<div style="--tone:'+color+'"><div class="v34-label"><span>'+name+'</span><bdi dir="ltr">'+n(row[setting])+' / '+n(total)+' · '+rate+'</bdi></div>'+
   '<div class="v34-counts">'+numbers+'</div></div>'
 }
 function explain(){
  const a=cases[test].model[setting],b=cases[test].gmm[setting],change=a[setting]-b[setting]
  get('matrix').innerHTML=breakdown(model,a,accent)+breakdown(base,b,gold)+
   '<p>'+tr('Change in correct predictions','שינוי במספר הזיהויים הנכונים')+' <strong><bdi dir="ltr">'+(change>0?'+':'')+n(change)+'</bdi></strong> · '+
   '<bdi dir="ltr">'+signed(100*change/sum(a))+'</bdi> '+tr('percentage points in recall','נקודות אחוז בשיעור הזיהוי')+'</p>'
  Array.from(get('settings').children).forEach((button,i)=>button.setAttribute('aria-pressed',i===setting))
 }
 function compare(which){
  test=which
  const m=cases[test]
  get('call').setAttribute('aria-pressed',!test)
  get('caller').setAttribute('aria-pressed',!!test)
  get('test').textContent=test?
   tr('What if we hear a new voice? We held out one of the nine females at a time. We excluded every training interaction in which she was an identified caller or listener.',
      'מה קורה כשהמודל שומע קול חדש? בכל פעם השארנו עטלפה אחת מתשע למבחן. הוצאנו מהאימון כל מפגש שבו זוהתה כמי שקראה או הקשיבה.'):
   tr('We tested 2,130 calls from nine adult females. Each turn we hid one call, trained on the other 2,129 and compared predictions for the hidden call. The same bat could appear in training.',
      'בדקנו 2,130 קריאות של תשע עטלפות בוגרות. בכל סבב שמרנו קריאה אחת למבחן, אימנו על 2,129 האחרות והשווינו את התחזיות לקריאה שהשארנו בחוץ. המודל יכול היה להכיר את העטלפה מהאימון.')
  get('bars').innerHTML=metric(model,ba(m.model),accent)+
   metric(tr('Previous best · v32','התוצאה הטובה בגרסה 32'),m.earlier,'#95b5cb')+metric(base,ba(m.gmm),gold)
  const diff=signed(ba(m.model)-ba(m.gmm))
  get('uncertainty').innerHTML='<strong><bdi dir="ltr">'+diff+'</bdi> '+tr('points vs. reconstruction.','נקודות אחוז לעומת השחזור.')+'</strong> '+
   tr('Paired 95% interval resampling bats, using unrounded scores','רווח סמך של 95% בדגימה מזווגת חוזרת של עטלפות, לפי הציונים לפני עיגול')+' <bdi dir="ltr">['+m.ci.map(signed).join(', ')+']</bdi>. '+
   (m.ci[0]<=0&&m.ci[1]>=0?tr('The interval includes zero, so the lead is uncertain.','הטווח כולל אפס, ולכן אין ודאות ביתרון.'):'')
  const hits=matrix=>sum(matrix.map((row,i)=>row[i]))
  get('uncertainty').innerHTML+='<br>'+tr('Correct predictions','זיהויים נכונים')+' <bdi dir="ltr">'+n(hits(m.model))+'</bdi> '+tr('vs.','לעומת')+' <bdi dir="ltr">'+n(hits(m.gmm))+'</bdi>.'
  explain()
 }
 get('call').onclick=()=>compare(0)
 get('caller').onclick=()=>compare(1)
 settings.forEach((label,i)=>{
  const b=document.createElement('button')
  b.textContent=label
  b.onclick=()=>{setting=i;explain()}
  get('settings').append(b)
 })
 compare(0)

 // Schematics of the acoustic views, nested training and two decision paths.
 function step(icon,title,body){
  return '<div><svg viewBox="0 0 226 58" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+icon+
   '</svg><h3>'+title+'</h3><p>'+body+'</p></div>'
 }
 const signal=[2,3,2,6,14,24,9,16,5,12,7,2,5,2,1,2,3,7,6,8,19,13,21,24,14,8,16,8,3,2,1,3,2,1,3,7,11,9,16,9,6,4,7,3,2].map((a,i)=>
  '<path d="M'+(i*5+2)+' '+(29-a)+'v'+(2*a)+'" opacity="'+(.35+a/36)+'"/>').join('')
 const ensemble=Array.from({length:9},(_,i)=>{
  const x=5+i%3*19,y=9+Math.floor(i/3)*20
  return '<circle cx="'+x+'" cy="'+y+'" r="4"/>'
 }).join('')+'<path d="M59 9L113 29 59 49M59 29H161" opacity=".7"/><circle cx="175" cy="29" r="10" fill="var(--gold)" stroke="none"/>'
 const tree='<path d="M6 29H35L68 8H144L177 29H208M35 29L68 50H105M105 50L120 38H144L177 29M105 50H144L177 29"/><g fill="var(--gold)" stroke="none"><circle cx="6" cy="29" r="5"/><circle cx="208" cy="29" r="7"/></g>'
 get('steps').innerHTML=step(signal,tr('Measure the call','מודדים את הקריאה'),
  tr('We measured the sound’s timbre, how it changed over time and the length of each syllable. The classifier received no caller IDs, dates or video.',
     'מדדנו את גוון הקול, את השינויים בו לאורך הקריאה ואת משך ההברות. המודל לא קיבל את זהות העטלפה, את התאריך או את הווידאו.'))+
  step(ensemble,tr('Combine nine models','משלבים תשעה מודלים'),
  tr('Each model compares calls using different sound features. To learn how to combine them, we used only predictions on training examples the individual models had held out.',
     'כל מודל משווה בין קריאות לפי מאפייני קול אחרים. כדי ללמוד איך לשקלל את התחזיות השתמשנו רק בדוגמאות מקבוצת האימון שהמודלים עצמם לא ראו בזמן הלמידה.'))+
  step(tree,tr('Use two decisions','מחליטים בשתי דרכים'),
  tr('One model scores all four contexts directly. A second estimates sleep first, then divides the remaining probability among the other three. We average their scores and choose the highest.',
     'מודל אחד נותן ציון לכל ארבעת המצבים בבת אחת. השני מעריך קודם את הסיכוי למנוחה בקבוצה ומחלק את שאר ההסתברות בין שלושת המצבים האחרים. בוחרים במצב שקיבל את הממוצע הגבוה ביותר.'))
 // Comparisons on identical calls. The direct and combined models are nearly tied.
 const variants=[
  [base,m=>ba(m.gmm)],
  [tr('Sleep first · hard decision','הכרעה על שינה תחילה'),m=>m.hierarchy],
  [tr('Direct four-way model','סיווג ישיר'),m=>m.flat],
  [model,m=>ba(m.model)]
 ]
 const row=([name,read])=>'<tr><th scope="row">'+name+'</th>'+cases.map(m=>'<td dir="ltr">'+read(m).toFixed(2)+'%</td>').join('')+'</tr>'
 get('evidence').innerHTML='<div><p>'+tr('What helped most? In a follow-up we kept the fusion rule fixed and changed the sound features. Syllable counts and lengths alone gave 44.01% on new calls. Frequency patterns alone gave 75.67%, five sets of features 79.91% and all nine models 82.66%.',
  'מה תרם לשיפור? בבדיקה נוספת שמרנו על אותה שיטת שילוב ושינינו את מאפייני הקול. מספר ההברות ואורכן לבדם הניבו 44.01% בקריאות חדשות. דפוסי תדר בלבד הניבו 75.67%, חמש קבוצות מאפיינים הניבו 79.91% וכל תשעת המודלים יחד הניבו 82.66%.')+
  '</p><p class="v34-fine">'+tr('The direct model led by 0.09 points on new calls. Fusion led by 0.15 on unfamiliar callers. With just nine bats, those gaps are too small to establish a winner. The labels describe observed situations. We cannot infer what a bat meant.',
  'הסיווג הישיר הוביל ב־0.09 נקודות אחוז בקריאות חדשות. המודל המשולב הוביל ב־0.15 אצל עטלפות לא מוכרות. במדגם של תשע עטלפות הפערים האלה קטנים מכדי לקבוע מי עדיף. התוויות מתארות את המצב שנצפה, ואין דרך להסיק מהן מה העטלפה התכוונה לומר.')+
  '</p></div><table><thead><tr><th scope="col">'+tr('Balanced accuracy','דיוק מאוזן')+'</th><th scope="col">'+I18N.t('New call')+'</th><th scope="col">'+I18N.t('New caller')+'</th></tr></thead><tbody>'+variants.map(row).join('')+'</tbody></table>'
 get('month').textContent=tr('Calls in the same exchange may sound alike. To separate training and testing in time, we held out October, November and December 2012 in turn, with a one-day gap on either side. Fusion scored 67.44% against 52.59% for the reconstruction. Across adult colonies it trailed the best v33 models. From group 9 to 10 it scored 37.05% vs. 40.02%, and in reverse 28.73% vs. 37.95%.',
  'קריאות מאותו מפגש יכולות להישמע דומות. כדי להפריד בין האימון למבחן בזמן, השארנו בכל פעם חודש אחר למבחן מבין אוקטובר, נובמבר ודצמבר 2012, עם מרווח של יום מכל צד. המודל המשולב השיג 67.44% לעומת 52.59% בשחזור. במעבר בין מושבות בוגרות הוא השיג פחות מהמודלים המובילים בגרסה 33. באימון על קבוצה 9 ובמבחן על 10 התקבלו 37.05% לעומת 40.02%, ובכיוון ההפוך 28.73% לעומת 37.95%.')
 const line=(label,value)=>'<div class="v34-label"><span>'+label+'</span><bdi dir="ltr">'+value+'</bdi></div>'
 get('transfer-text').innerHTML='<p>'+tr('A second experiment tested 4,727 calls from group 16. The original v33 model trained on group 17. We added groups 1 and 2, then tested a different model that decides on sleep first.',
  'בניסוי נפרד בדקנו 4,727 קריאות מקבוצה 16. המודל המקורי בגרסה 33 התאמן על קבוצה 17. הוספנו את קבוצות 1 ו־2 ובדקנו מודל אחר שמכריע קודם אם הקריאה קשורה לשינה.')+'</p><p class="v34-fine">'+
  tr('Compared with v33, the new model found 665 more sleep interactions overall. All five bats improved on sleep, but false alarms rose from 21 to 43. The model caught only 3 of 25 perch displays, down from 7.',
  'המודל החדש זיהה בסך הכול עוד 665 קריאות מקבוצת השינה בהשוואה לגרסה 33. הזיהוי השתפר אצל כל חמשת העטלפים, אבל מספר זיהויי השווא עלה מ־21 ל־43. המודל זיהה רק 3 מתוך 25 איומים ללא מגע, לעומת 7 קודם.')+'</p>'
 get('transfer-scores').innerHTML=line(tr('v33 · One training group','גרסה 33 · קבוצת אימון אחת'),'427 / 4,259')+
  line(tr('Three groups · Direct','שלוש קבוצות · סיווג ישיר'),'735 / 4,259')+
  line(tr('Three groups · Hierarchical','שלוש קבוצות · סיווג היררכי'),'1,092 / 4,259')+
  '<p class="v34-fine">'+tr('Using the same three groups, the new hierarchy identified 357 more sleep calls than the direct model. Balanced accuracy rose from 35.22% to 42.03%. The original v33 score was 38.06%.',
  'באימון על אותן שלוש קבוצות זיהה המודל ההיררכי 357 קריאות שינה יותר מהמודל הישיר. הדיוק המאוזן עלה מ־35.22% ל־42.03%. בגרסה 33 הוא היה 38.06%.')+
  '</p><p class="v34-fine">'+tr('An exploratory rule that preserved an earlier model’s perch predictions scored 44.02% with group 17 alone, but identified only 691 sleep calls.',
  'כלל נוסף שנבדק בדיעבד שמר על תחזיות האיום של מודל קודם. הוא השיג 44.02% באימון על קבוצה 17 בלבד, אבל זיהה רק 691 קריאות שינה.')+'</p>'
 const dialog=get('cinema'),film=get('film')
 const captions=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 captions.default=true
 get('watch').onclick=()=>{
  stop()
  dialog.showModal()
  if(!film.getAttribute('src'))film.src='context-v34.mp4?v=3400000001'
  if(captions.track)captions.track.mode='showing'
  film.play().catch(()=>{})
 }
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>film.pause()
 film.onerror=()=>{get('film-error').hidden=false}
})()
