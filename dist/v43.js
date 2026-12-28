// Public aggregate results only. Tests compare these values with data/v43.
'use strict'
;(()=>{
 const attention={"filtered":{"1":{"events":3596,"warmup":407,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.054578746024139334,0.04114311771825182,0.032707426296632924,0.029238061420913716,0.02698399270265858,0.02443085577057992,0.022843489240852943,0.02318284033711518,0.023528581729512357,0.023699569668971635,0.020822258981270655,0.02044231770666362,0.020422667118702994,0.020045757650659423,0.02089458668036554,0.02119023166133447,0.01943385546268276,0.019630666319332846,0.01909543502570179,0.018140812032193435,0.019658978512830175,0.01926065426478075,0.019475054161882922,0.018467327987994133,0.018719377632462876,0.017748210190418133,0.017808811416294628,0.01747987194022529,0.017576528000392323,0.01758300295897127,0.018865534423698687,0.01693697152027386,0.01713627124521862,0.018280928736636105,0.01697867078254077,0.018075842520660693,0.01743298606472654,0.01766933376421431,0.017200202804868534,0.01663059320729434,0.017947109400950866,0.01803746321212477,0.016592087638798346,0.01615611472062549,0.018195273227305568,0.016296220516885136,0.017889007346971627,0.01744630211198553],"by_age":{"under_1min":{"attention":0.029753828111103817,"share_of_positions":0.01030659065628476},"1_to_10min":{"attention":0.06656594242282672,"share_of_positions":0.0337527808676307},"10_to_60min":{"attention":0.16017845242215437,"share_of_positions":0.13294864664441972},"at_least_1h":{"attention":0.7435017769044834,"share_of_positions":0.8229919818316648}}},"2":{"events":7325,"warmup":213,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.0537073437070305,0.04211718468973179,0.03389659233238918,0.031177508050794007,0.02856932528472307,0.025636898978698426,0.023852095516684182,0.02404265443011354,0.024482623097586715,0.02459195260592249,0.02138114836290891,0.0209687551120096,0.021146214719258982,0.020139893195981917,0.02128160424698417,0.021198451235261616,0.019542556691165145,0.019689681687759426,0.01928290856639133,0.018084278658133807,0.019439839589898693,0.019259724298907106,0.019118395900603595,0.018420697582641584,0.018407691747421275,0.01754612621620508,0.017391745693109105,0.017297196673905942,0.01735730256306548,0.017212837383116623,0.01846542141391823,0.01644637473344829,0.016788389622206037,0.017770143882434336,0.016644223753326824,0.017496187645097937,0.016916272431587435,0.016984262709217247,0.016595195320551648,0.016013150671507912,0.017111861647863522,0.01769023811040601,0.016061163141813505,0.015481166925582383,0.01748883250770438,0.015916774634608045,0.017149553990961294,0.016739557934063478],"by_age":{"under_1min":{"attention":0.03397940265874673,"share_of_positions":0.014072810011376564},"1_to_10min":{"attention":0.10238301175070166,"share_of_positions":0.05883674630261661},"10_to_60min":{"attention":0.21608060916622304,"share_of_positions":0.18254835039817974},"at_least_1h":{"attention":0.6475569763190304,"share_of_positions":0.7445420932878271}}},"8":{"events":268,"warmup":110,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.05933437645304271,0.03806155685329761,0.029344471925366326,0.026090113499780878,0.024642324940097594,0.022445640813111144,0.021638689505124376,0.021825509940413,0.02283118684771519,0.02280647258351873,0.020612909241232154,0.02038973327059344,0.020574770867752015,0.02069055147341342,0.021224039001829134,0.020901966330272255,0.01925893348398806,0.019511735719579464,0.019291276754683024,0.017974052814844044,0.019327048178059893,0.019652443921271197,0.01983353751101414,0.018718028019679474,0.018847066885311903,0.018387117094724775,0.018187938634986626,0.0179543821967205,0.017890299214005395,0.018484507207092205,0.019918960604975985,0.017392622977114757,0.017325089361761175,0.018805318181268457,0.017786210443143654,0.019089182769489323,0.017733964874481596,0.018141366804473535,0.0175250236667466,0.0162408757525954,0.018799937055336557,0.019391739596300615,0.016842269292761558,0.01609534243736626,0.018504442312984908,0.016762431182404617,0.018983227640361238,0.01792931344181064],"by_age":{"under_1min":{"attention":0.028127666581752496,"share_of_positions":0.006452114427860697},"1_to_10min":{"attention":0.04052775211111546,"share_of_positions":0.0160136815920398},"10_to_60min":{"attention":0.05119871889965863,"share_of_positions":0.029773009950248758},"at_least_1h":{"attention":0.8801458619853709,"share_of_positions":0.9477611940298507}}}},"no9":{"1":{"events":3596,"warmup":407,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.049309665137168286,0.03915653209349443,0.028584120154300115,0.027047866463925735,0.022325041254784767,0.022367635941089807,0.02144670598088374,0.02030495096547033,0.02085026492123567,0.02018472591175714,0.019363864652731277,0.020733001473621233,0.019223832059003396,0.020562806936270845,0.019549386102465816,0.021280813541805676,0.020612938798845497,0.020648051688543313,0.019971862005027426,0.018579528546582874,0.01874319705007041,0.020898346427670644,0.0203352316431988,0.019112642717442004,0.01945947435408744,0.01925774049215523,0.019102193744938604,0.01856532218186209,0.018668558434236576,0.018604946471525587,0.019329228253661918,0.019377123019963555,0.01980803690121349,0.017880730594650434,0.018924604368271383,0.01751939669375802,0.018240773492626663,0.019153862450671494,0.018340652831135167,0.01769371611647593,0.018659188008312746,0.01832624764843386,0.017483188728294585,0.018304790912545145,0.019411448072511706,0.018762183637951187,0.019257757252109278,0.018675822820185137],"by_age":{"under_1min":{"attention":0.025130810646619837,"share_of_positions":0.01030659065628476},"1_to_10min":{"attention":0.059626698543890556,"share_of_positions":0.0337527808676307},"10_to_60min":{"attention":0.14843301329414552,"share_of_positions":0.13294864664441972},"at_least_1h":{"attention":0.7668094774643105,"share_of_positions":0.8229919818316648}}},"2":{"events":7325,"warmup":213,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.0464521489344009,0.038725873218331645,0.029196824553124,0.027403251397440057,0.023047715771710275,0.022942223551885892,0.021667471430017838,0.02058865745535625,0.0210994570733275,0.020493631523854368,0.01950290499292872,0.02070432617826791,0.01943675040868255,0.020417884605013627,0.019669488417394302,0.02132719061407666,0.02074206688870556,0.020570049271595125,0.020036559172898743,0.01858088962040999,0.018498492342647086,0.020816664290294516,0.020249813205335983,0.019365183116721505,0.019614352980116156,0.019345064252010602,0.019264825726886474,0.01873510009601426,0.01863972533111573,0.01854816121742642,0.01930584656907409,0.0191491853492838,0.019817114631588556,0.017959111016788713,0.018915498449028085,0.017291352904371674,0.018345679326697673,0.018968755325690836,0.018247467768205045,0.017437214565536034,0.018635705233009156,0.018575939364962085,0.017626770557645846,0.01826883358095293,0.019424907777060938,0.018857249421992687,0.019161161662563455,0.018329458815089045],"by_age":{"under_1min":{"attention":0.027331360795453587,"share_of_positions":0.014072810011376564},"1_to_10min":{"attention":0.08959271957640874,"share_of_positions":0.05883674630261661},"10_to_60min":{"attention":0.19982088711619414,"share_of_positions":0.18254835039817974},"at_least_1h":{"attention":0.6832550324694749,"share_of_positions":0.7445420932878271}}},"8":{"events":268,"warmup":110,"layers":2,"heads_per_layer":4,"seeds":[4301,4327],"mean_attention_by_lag":[0.05135034009862005,0.035081544170821675,0.025832902222821846,0.024203220090792663,0.019955699514590336,0.02070720764993688,0.020184408621353536,0.019643787677363155,0.019606919601202928,0.019499346283093293,0.01872270201206218,0.02039235978578908,0.019222446502381953,0.02106092001872512,0.019585077044850723,0.0218478955424143,0.020497599893732343,0.020693118282153797,0.02021413184831273,0.018497674779795116,0.019055796541106302,0.021896408838115677,0.021082857905267392,0.019601992845733145,0.019555884573445665,0.020297761948966413,0.01951081022979555,0.018622092886535185,0.018975013857159016,0.019273160421950604,0.020609481436601237,0.019940057205997674,0.020931178796277358,0.018398830210541006,0.020129933189202476,0.01779319376516158,0.019039737174166165,0.01968573999348719,0.018689032538163942,0.018081341434000947,0.018869787247659,0.01883306663455472,0.0176848189539648,0.017945158553458077,0.020399974861493447,0.019555485242113882,0.019881703238729048,0.01886039702429204],"by_age":{"under_1min":{"attention":0.019749951052341175,"share_of_positions":0.006452114427860697},"1_to_10min":{"attention":0.03055725578862753,"share_of_positions":0.0160136815920398},"10_to_60min":{"attention":0.045555575773163964,"share_of_positions":0.029773009950248758},"at_least_1h":{"attention":0.9041372165746207,"share_of_positions":0.9477611940298507}}}}}
 const routers={"filtered":{"arms":["C10","N","Q","T","R"],"counts":{"9":[222,85,217,511],"10":[32,169,58,569],"16":[305,132,25,4233],"17":[276,525,50,6422]},"params":1765,"seeds":[4311,4337],"fixed":[0.2222222222222222,0.2222222222222222,0.2222222222222222,0.1111111111111111,0.2222222222222222],"learned_fraction":0.6,"targets":{"1":{"events":3596,"warmup":407,"mean":[0.24160639631387087,0.1864366978267483,0.2497878012762764,0.09097389904008715,0.23119520554301737],"sd":[0.1445288481472958,0.07778330959515128,0.1235059091960889,0.04200380566435765,0.13626092631198986]},"2":{"events":7325,"warmup":213,"mean":[0.22377418748844688,0.1780765459298195,0.25118119163689356,0.08436244500678271,0.2626056299380557],"sd":[0.14039622300134866,0.08093331423433645,0.1341025885155742,0.04095106283717764,0.15980164003538588]},"8":{"events":268,"warmup":110,"mean":[0.20617230602560496,0.1767000755626825,0.25321993661239584,0.08147714270576405,0.2824305390935525],"sd":[0.1120956302064609,0.07757447691126065,0.13079289662305657,0.035832558305855244,0.1570122494669819]}},"method":"35→32→16→5 MLP with GELU and softmax, fit on the post-week intersection of held-out source proxies. Inputs per path are four scaled log probabilities, normalized entropy, peak probability and L1 distance from the mean prediction. AdamW, 12 epochs, equal expected mass per group and class. Cross-entropy on weighted log probabilities plus 0.08 KL(final weights || fixed). Mean of two routers blended with fixed weights. Aggregates cover all post-week events. Population SD. Parameter count per seed."},"no9":{"arms":["C10","N","Q","T","R"],"counts":{"10":[32,169,58,569],"16":[305,132,25,4233],"17":[276,525,50,6422]},"params":1765,"seeds":[4311,4337],"fixed":[0.2222222222222222,0.2222222222222222,0.2222222222222222,0.1111111111111111,0.2222222222222222],"learned_fraction":0.6,"targets":{"1":{"events":3596,"warmup":407,"mean":[0.2340910033568005,0.23445899553814917,0.20948662232368342,0.10700111562222529,0.21496226315914208],"sd":[0.16294274100602743,0.14219088468163782,0.10598157515752787,0.05898567227547569,0.15453281074486386]},"2":{"events":7325,"warmup":213,"mean":[0.22467555321319618,0.22645348840592103,0.21117982642375718,0.10396288406048348,0.23372824789664015],"sd":[0.15871789513744652,0.13820850853171698,0.10837822180041284,0.05915707107731939,0.17018238972451552]},"8":{"events":268,"warmup":110,"mean":[0.233678652095696,0.21026564611221973,0.2075950450992005,0.09854691436641216,0.24991374232647148],"sd":[0.1592546570506316,0.1266724541442637,0.1118973328349936,0.05535168873663763,0.17083490458531886]}},"method":"35→32→16→5 MLP with GELU and softmax, fit on the post-week intersection of held-out source proxies. Inputs per path are four scaled log probabilities, normalized entropy, peak probability and L1 distance from the mean prediction. AdamW, 12 epochs, equal expected mass per group and class. Cross-entropy on weighted log probabilities plus 0.08 KL(final weights || fixed). Mean of two routers blended with fixed weights. Aggregates cover all post-week events. Population SD. Parameter count per seed."}}
 const get=id=>document.getElementById('v43-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const put=(id,en,he)=>{get(id).innerHTML=tr(en,he)}
 const sum=xs=>xs.reduce((a,b)=>a+b,0)
 const fmt=n=>n.toLocaleString('en-US')
 const pct=x=>(100*x).toFixed(2)+'%'
 const ltr=n=>'<bdi dir="ltr">'+n+'</bdi>'
 const count=n=>ltr(fmt(n))
 const rate=x=>ltr(pct(x))
 const groups={
  '1':tr('Colony 1','מושבה 1'),
  '2':tr('Colony 2','מושבה 2'),
  '8':tr('Group 8','קבוצה 8')
 }
 function controls(id,label,options,select){
  const div=get(id)
  div.setAttribute('aria-label',label)
  for(const [k,title] of options){
   const b=document.createElement('button')
   b.id='v43-'+id+'-'+k
   b.type='button'
   b.textContent=title
   b.onclick=()=>select(k)
   div.appendChild(b)
  }
 }
 function press(id,k){
  for(const b of get(id).children)b.setAttribute('aria-pressed',String(b===get(id+'-'+k)))
 }
 if(I18N.he){
  document.title='BatChat · אילו קריאות חשובות?'
  get('title').innerHTML='אילו קריאות <em>חשובות?</em>'
  get('film-title').textContent='אילו קריאות חשובות?'
  get('intro').textContent='זיהינו 788 מתוך 928 קריאות אכילה, לעומת 599 בגרסה הקודמת. המודל המוביל בבדיקת ההמשך למד מצלילים ללא תוויות ומהמרווחים בין קריאות, בלי שעת היום ובלי מזהה המיקרופון.'
  get('scoreTitle').textContent='שיעור זיהוי ממוצע · בדיקת המשך P'
  get('gain').textContent='2,733 קריאות · 72.93% בגרסה 42'
  get('jump').textContent='איך למד מודל P? ↓'
  get('plan').textContent='תוכנית הניסוי'
  get('follow').textContent='תכנון בדיקת ההמשך'
  get('wire').textContent='נסו את חמשת המודלים ↓'
 }
 put('k1','04   /   INSIDE TWO NETWORKS','04   /   בתוך שתי רשתות')
 put('look','How far back does it <em>listen?</em>','כמה רחוק <em>הוא זוכר?</em>')
 put('history','Model H used two networks that P leaves out. A small Transformer compares each new call with up to 48 earlier calls. It gives each one a weight called attention. Move the slider to add up the weights, or choose Five models to see the second network at work.',
 'מודל H נעזר בשתי רשתות שלא נכללו במודל P. טרנספורמר קטן משווה כל קריאה חדשה לעד 48 קריאות קודמות. לכל אחת הוא נותן משקל שנקרא קשב. הזיזו את המחוון כדי לסכום את המשקלים, או בחרו ב״חמישה מודלים״ כדי לראות את הרשת השנייה בפעולה.')
 const regimes=[['filtered',tr('Main training','אימון ראשי')],['no9',tr('Without group 9','ללא קבוצה 9')]]
 const arms=[tr('Earlier model','מודל קודם'),tr('Sound network','רשת צליל'),tr('12 earlier calls','12 קריאות'),tr('Decision trees','עצי החלטה'),tr('Adult calls','קריאות בוגרים')]
 let stream='1',view='lag',fit='filtered'
 const slider=get('window')
 const ageLabels=[tr('Under 1 min','פחות מדקה'),tr('1 to <10 min','דקה עד פחות מ־10'),tr('10 to <60 min','10 דקות עד פחות משעה'),tr('1 hour or more','שעה ומעלה')]
 const bins=['under_1min','1_to_10min','10_to_60min','at_least_1h']
 controls('stream',tr('Recording group','קבוצת הקלטה'),Object.entries(groups),k=>{stream=k;memory()})
 controls('view',tr('Compare calls by','הצגת הקריאות לפי'),[['lag',tr('Call order','סדר הקריאות')],['age',tr('Time gaps','פערי זמן')],['mix',tr('Five models','חמישה מודלים')]],k=>{view=k;memory()})
 controls('fit',tr('Training data for this diagram','נתוני האימון בתרשים הזה'),regimes,k=>{fit=k;memory()})
 get('lagKey').innerHTML='<span>'+tr('Mean attention per call','קשב ממוצע לקריאה')+'</span><span>'+tr('Equal split','חלוקה שווה')+' '+rate(1/48)+'</span>'
 get('axis').innerHTML=['48','36','24','12','1'].map(n=>'<span>'+n+'</span>').join('')
 slider.setAttribute('aria-label',tr('Number of recent calls to highlight','מספר הקריאות האחרונות להדגשה'))
 slider.oninput=readWindow
 get('columns').onclick=event=>{
  const rect=get('columns').getBoundingClientRect()
  slider.value=1+Math.floor(48*(rect.right-event.clientX)/rect.width)
  readWindow()
 }
 function readWindow(){
  const n=Number(slider.value)
  const portion=sum(attention[fit][stream].mean_attention_by_lag.slice(0,n))
  for(const bar of get('columns').children)bar.classList.toggle('recent',Number(bar.dataset.lag)<=n)
  const recent=n===1?tr('The previous call','הקריאה הקודמת'):tr('Last '+n+' calls',n+' הקריאות האחרונות')
  slider.setAttribute('aria-valuetext',recent)
  get('message').innerHTML='<span>'+recent+'</span><strong dir="ltr">'+pct(portion)+'</strong>'
  get('detail').innerHTML=tr('Share of total attention. Equal weighting would give '+rate(n/48)+'.','מתוך הקשב הכולל. בחלוקה שווה היינו מקבלים '+rate(n/48)+'.')
 }
 function showBands(bands,max){
  get('bands').innerHTML=bands.map(([key,label,weight,share])=>
   '<div data-key="'+key+'"><span></span><div aria-hidden="true"><i style="width:'+pct(weight/max)+'"></i><u style="inset-inline-start:'+pct(share/max)+'"></u></div><b dir="ltr">'+pct(weight)+'</b><small dir="ltr">'+pct(share)+'</small></div>'
  ).join('')
  Array.from(get('bands').children).forEach((row,i)=>{row.firstChild.textContent=bands[i][1]})
 }
 function memory(){
  const a=attention[fit][stream]
  press('stream',stream)
  press('view',view)
  press('fit',fit)
  get('lags').hidden=view!=='lag'
  get('ages').hidden=view==='lag'
  if(view==='mix'){
   const r=routers[fit]
   const m=r.targets[stream].mean
   const top=m.indexOf(Math.max(...m))
   get('ageKey').innerHTML='<span>'+tr('Mean weight','משקל ממוצע')+'</span><span>'+tr('Original fixed weight','משקל קבוע במקור')+'</span>'
   showBands(r.arms.map((arm,i)=>[arm,arm+' · '+arms[i],m[i],r.fixed[i]]),.4)
   get('message').innerHTML='<span>'+ltr(r.arms[top])+' · '+arms[top]+'</span><strong dir="ltr">'+pct(m[top])+'</strong>'
   get('detail').innerHTML=tr('Largest average share in '+groups[stream].toLowerCase()+'. The weights change from call to call.', 'המשקל הממוצע הגבוה ביותר ב'+groups[stream]+'. המשקלים משתנים מקריאה לקריאה.')
   get('caution').innerHTML=tr(
    'A small network with '+count(r.params)+' parameters reads the scores, confidence and disagreement of five models. It sets 60% of the mixture and keeps 40% of the original weights. The bars average '+count(a.events)+' calls after the first week. <a href="#circuit42">Try switching a model off in the original mixture ↓</a>',
    'רשת קטנה עם '+count(r.params)+' פרמטרים בוחנת את הציונים של חמישה מודלים, את מידת הביטחון שלהם ועד כמה הם מסכימים. היא קובעת 60% מהמשקל ושומרת על 40% מהמשקלים המקוריים. העמודות מציגות ממוצע על פני '+count(a.events)+' קריאות אחרי השבוע הראשון. <a href="#circuit42">נסו לכבות מודל בשילוב המקורי ↓</a>')
   return
  }
  if(view==='lag'){
   get('columns').innerHTML=a.mean_attention_by_lag.map((w,i)=>'<i data-lag="'+(i+1)+'" style="height:'+(100*w/.065)+'%"></i>').reverse().join('')
   readWindow()
  }else{
   get('ageKey').innerHTML='<span>'+tr('Mean attention','קשב ממוצע')+'</span><span>'+tr('Share of 48 positions','חלק יחסי מתוך 48 המקומות')+'</span>'
   showBands(bins.map((key,i)=>[key,ageLabels[i],a.by_age[key].attention,a.by_age[key].share_of_positions]),1)
   const recent=a.by_age.under_1min
   get('message').innerHTML='<span>'+tr('Under a minute old','קריאות מהדקה האחרונה')+'</span><strong dir="ltr">'+(recent.attention/recent.share_of_positions).toFixed(1)+'×</strong>'
   get('detail').innerHTML=tr('These calls receive '+rate(recent.attention)+' of the attention while occupying '+rate(recent.share_of_positions)+' of the positions.','הקריאות האלה מקבלות '+rate(recent.attention)+' מהקשב ותופסות '+rate(recent.share_of_positions)+' מהמקומות ברצף.')
  }
  get('caution').innerHTML=tr(
   'Averages over '+count(a.events)+' recordings in '+groups[stream].toLowerCase()+' after the first week, including unlabeled calls. We average two runs with four attention heads in each of two layers. These weights describe the model. They cannot tell us which calls caused a correct prediction.',
   'ממוצע של '+count(a.events)+' הקלטות ב'+groups[stream]+' אחרי השבוע הראשון, כולל קריאות ללא תוויות. חישבנו ממוצע על פני שתי ריצות, שתי שכבות וארבעה ראשי קשב בכל שכבה. המשקלים מתארים את פעולת הרשת. אי אפשר להסיק מהם אילו קריאות הובילו לזיהוי נכון.')
 }
 memory()
 put('how','How does the network use the previous calls?','איך הרשת משתמשת בקריאות הקודמות?')
 get('stages').innerHTML=[
  [tr('The current call','הקריאה הנוכחית'),tr('The network turns sound and summaries of activity over longer periods into a 32-number query. This lets it look for related calls.','הרשת מתארת את הצליל ואת סיכומי הפעילות לאורך זמן באמצעות 32 מספרים שעוזרים לה לחפש קריאות קשורות.')],
  [tr('The previous 48','48 הקריאות הקודמות'),tr('Each earlier call carries its sound, position in the sequence and elapsed time. A call at the same timestamp or later is excluded from this memory.','לכל קריאה קודמת מצמידים את מאפייני הצליל, המיקום ברצף והזמן שחלף. הזיכרון הזה אינו כולל קריאות שהוקלטו באותו רגע או אחריו.')],
  [tr('Four scores','ארבעה ציונים'),tr('Two layers of attention update the query. The network combines it with the current call and scores feeding, mating protest, threat and sleep cluster interactions.','שתי שכבות קשב מעדכנות את השאילתה. הרשת משלבת אותה עם הקריאה הנוכחית ומחשבת ציונים לאכילה, מחאה בעת הזדווגות, איום ומפגש בקבוצת שינה.')]
 ].map(([title,body],i)=>'<div><h3><bdi dir="ltr">0'+(i+1)+'</bdi>'+title+'</h3><p>'+body+'</p></div>').join('')

 // Rows are true contexts, columns are predictions. Calculate the displayed
 // rates from each colony separately. Pool only the counts shown on the right.
 const reports={"filtered":{"1":{"X":[[290,59,5,39],[8,88,0,6],[0,0,0,0],[12,9,2,242]],"XR":[[282,66,6,39],[6,90,0,6],[0,0,0,0],[10,8,1,246]],"A":[[221,38,59,75],[13,79,2,8],[0,0,0,0],[30,13,17,205]],"G":[[309,53,7,24],[5,91,1,5],[0,0,0,0],[11,15,2,237]],"S":[[370,10,0,13],[14,82,0,6],[0,0,0,0],[11,8,1,245]],"B":[[380,4,0,9],[16,82,0,4],[0,0,0,0],[15,13,2,235]],"H":[[382,4,0,7],[16,82,0,4],[0,0,0,0],[20,8,1,236]],"D":[[305,57,3,28],[6,90,0,6],[0,0,0,0],[7,8,2,248]],"HD":[[382,4,0,7],[17,80,1,4],[0,0,0,0],[23,7,1,234]],"SD":[[375,10,0,8],[16,81,0,5],[0,0,0,0],[13,8,1,243]],"P":[[375,10,0,8],[16,81,0,5],[0,0,0,0],[13,8,1,243]],"U":[[384,3,0,6],[20,77,0,5],[0,0,0,0],[17,8,1,239]]},"2":{"X":[[309,71,28,127],[79,175,3,68],[0,0,0,0],[184,87,12,830]],"XR":[[289,76,28,142],[75,179,2,69],[0,0,0,0],[172,88,11,842]],"A":[[147,51,106,231],[26,98,36,165],[0,0,0,0],[281,88,83,661]],"G":[[318,77,28,112],[83,181,5,56],[0,0,0,0],[211,106,16,780]],"S":[[414,40,10,71],[73,180,2,70],[0,0,0,0],[117,99,13,884]],"B":[[419,45,14,57],[81,178,7,59],[0,0,0,0],[139,122,19,833]],"H":[[418,39,15,63],[84,165,5,71],[0,0,0,0],[145,101,16,851]],"D":[[307,74,30,124],[50,202,2,71],[0,0,0,0],[160,90,12,851]],"HD":[[416,41,15,63],[41,198,5,81],[0,0,0,0],[125,106,18,864]],"SD":[[411,43,10,71],[44,203,2,76],[0,0,0,0],[107,100,12,894]],"P":[[413,45,10,67],[41,208,2,74],[0,0,0,0],[108,100,13,892]],"U":[[432,38,8,57],[46,203,2,74],[0,0,0,0],[104,101,14,894]]},"8":{"X":[[56,0,0,9],[1,0,0,0],[0,0,0,0],[16,17,3,85]],"XR":[[55,0,1,9],[1,0,0,0],[0,0,0,0],[14,16,2,89]],"A":[[62,0,2,1],[1,0,0,0],[0,0,0,0],[33,7,4,77]],"G":[[54,1,0,10],[1,0,0,0],[0,0,0,0],[20,23,7,71]],"S":[[52,1,1,11],[1,0,0,0],[0,0,0,0],[22,15,2,82]],"B":[[50,3,1,11],[1,0,0,0],[0,0,0,0],[30,18,6,67]],"H":[[53,2,0,10],[1,0,0,0],[0,0,0,0],[32,16,1,72]],"D":[[55,0,0,10],[1,0,0,0],[0,0,0,0],[18,16,2,85]],"HD":[[56,0,0,9],[1,0,0,0],[0,0,0,0],[29,17,2,73]],"SD":[[53,0,2,10],[1,0,0,0],[0,0,0,0],[22,15,1,83]],"P":[[55,0,0,10],[1,0,0,0],[0,0,0,0],[18,16,2,85]],"U":[[55,0,0,10],[1,0,0,0],[0,0,0,0],[18,16,2,85]]}},"no9":{"1":{"X":[[237,63,16,77],[21,75,0,6],[0,0,0,0],[11,13,2,239]],"XR":[[240,62,15,76],[19,78,0,5],[0,0,0,0],[11,16,2,236]],"A":[[100,111,36,146],[10,81,0,11],[0,0,0,0],[25,44,20,176]],"G":[[258,63,12,60],[22,77,0,3],[0,0,0,0],[14,19,2,230]],"S":[[351,19,0,23],[27,72,0,3],[0,0,0,0],[9,15,2,239]],"B":[[360,13,0,20],[33,67,0,2],[0,0,0,0],[13,19,1,232]],"H":[[363,11,0,19],[31,69,0,2],[0,0,0,0],[14,18,2,231]],"D":[[268,58,9,58],[21,76,0,5],[0,0,0,0],[16,13,2,234]],"HD":[[369,9,0,15],[30,72,0,0],[0,0,0,0],[18,17,2,228]],"SD":[[357,15,1,20],[26,72,0,4],[0,0,0,0],[14,15,2,234]],"P":[[357,15,1,20],[26,72,0,4],[0,0,0,0],[14,15,2,234]],"U":[[372,7,0,14],[33,66,0,3],[0,0,0,0],[15,14,2,234]]},"2":{"X":[[266,58,38,173],[71,175,1,78],[0,0,0,0],[189,92,9,823]],"XR":[[265,59,34,177],[71,179,1,74],[0,0,0,0],[186,96,7,824]],"A":[[133,98,57,247],[20,126,27,152],[0,0,0,0],[218,238,62,595]],"G":[[283,67,19,166],[66,188,4,67],[0,0,0,0],[207,103,9,794]],"S":[[361,35,19,120],[77,174,1,73],[0,0,0,0],[144,104,7,858]],"B":[[380,33,13,109],[70,184,3,68],[0,0,0,0],[151,111,10,841]],"H":[[379,36,10,110],[70,177,0,78],[0,0,0,0],[151,125,8,829]],"D":[[270,56,36,173],[62,188,1,74],[0,0,0,0],[151,101,8,853]],"HD":[[377,40,10,108],[56,190,0,79],[0,0,0,0],[120,132,7,854]],"SD":[[358,40,20,117],[57,189,1,78],[0,0,0,0],[109,111,8,885]],"P":[[358,40,20,117],[57,189,1,78],[0,0,0,0],[109,111,8,885]],"U":[[387,33,16,99],[64,183,1,77],[0,0,0,0],[105,117,8,883]]},"8":{"X":[[53,1,1,10],[1,0,0,0],[0,0,0,0],[5,17,1,98]],"XR":[[53,1,1,10],[1,0,0,0],[0,0,0,0],[4,18,0,99]],"A":[[61,0,0,4],[1,0,0,0],[0,0,0,0],[25,6,4,86]],"G":[[53,2,1,9],[1,0,0,0],[0,0,0,0],[7,21,1,92]],"S":[[55,0,1,9],[1,0,0,0],[0,0,0,0],[9,18,0,94]],"B":[[56,0,1,8],[1,0,0,0],[0,0,0,0],[10,19,2,90]],"H":[[56,0,1,8],[1,0,0,0],[0,0,0,0],[13,18,1,89]],"D":[[57,0,0,8],[1,0,0,0],[0,0,0,0],[5,18,0,98]],"HD":[[58,0,0,7],[1,0,0,0],[0,0,0,0],[17,17,1,86]],"SD":[[57,0,0,8],[1,0,0,0],[0,0,0,0],[13,17,0,91]],"P":[[57,0,0,8],[1,0,0,0],[0,0,0,0],[13,18,0,90]],"U":[[57,0,0,8],[1,0,0,0],[0,0,0,0],[15,18,0,88]]}}}
 const paired={"filtered":{"X":{"fixes":0,"losses":0,"lo":0.0,"hi":0.0},"XR":{"fixes":32,"losses":38,"lo":-0.0025541842842938256,"hi":0.001542192552785963},"A":{"fixes":153,"losses":676,"lo":-0.1933387979166,"hi":-0.17510350153551682},"G":{"fixes":85,"losses":103,"lo":0.005771515379870677,"hi":0.011228610996602642},"S":{"fixes":287,"losses":46,"lo":0.06031718077510859,"hi":0.07816322203405697},"B":{"fixes":293,"losses":100,"lo":0.05101646697048101,"hi":0.06878718655085163},"H":{"fixes":300,"losses":100,"lo":0.046581769440266096,"hi":0.06834146181435137},"D":{"fixes":136,"losses":67,"lo":0.021665763332111232,"hi":0.03322682470139451},"HD":{"fixes":333,"losses":93,"lo":0.058013886307207975,"hi":0.08567629949205441},"SD":{"fixes":317,"losses":44,"lo":0.06640142401213735,"hi":0.08994947913284508},"P":{"fixes":317,"losses":39,"lo":0.06962744648077064,"hi":0.09308033742928128},"U":{"fixes":355,"losses":60,"lo":0.06907720893971474,"hi":0.09292782282048745}},"no9":{"X":{"fixes":0,"losses":0,"lo":0.0,"hi":0.0},"XR":{"fixes":27,"losses":20,"lo":0.003725584174919814,"hi":0.011842351573880269},"A":{"fixes":148,"losses":752,"lo":-0.20716242755712763,"hi":-0.1766367938295731},"G":{"fixes":87,"losses":72,"lo":0.008736566524151704,"hi":0.020398570219245588},"S":{"fixes":298,"losses":58,"lo":0.06385276626231458,"hi":0.08669065125790948},"B":{"fixes":344,"losses":95,"lo":0.05978652264946558,"hi":0.08570098524804727},"H":{"fixes":342,"losses":109,"lo":0.057886167721779104,"hi":0.08527269461128308},"D":{"fixes":132,"losses":58,"lo":0.01781148869338393,"hi":0.02957603624705026},"HD":{"fixes":379,"losses":104,"lo":0.0682803917099411,"hi":0.09920925230782394},"SD":{"fixes":327,"losses":47,"lo":0.07133483453730843,"hi":0.09501338888304843},"P":{"fixes":327,"losses":47,"lo":0.07133483453730843,"hi":0.09501338888304843},"U":{"fixes":383,"losses":73,"lo":0.0673572348158157,"hi":0.10116305470370561}}}
 const names={
  P:tr('Adaptive correction','תיקון לפי התאמה'),
  SD:tr('Two corrections','שני תיקונים'),
  U:tr('Stronger correction','תיקון מוגבר'),
  X:tr('v42 reference','גרסה 42'),
  XR:tr('Refitted v42','אימון חוזר לגרסה 42'),
  A:tr('Transformer only','טרנספורמר בלבד'),
  G:tr('Learned weights','משקלים נלמדים'),
  S:tr('Self-supervision','למידה עצמית'),
  B:tr('Weights + self-supervision','משקלים ולמידה עצמית'),
  H:tr('All three changes','שלושת השינויים'),
  D:tr('Earlier feeding sounds','צלילי אכילה קודמים'),
  HD:tr('All three + earlier feeding','שלושתם ואכילה קודמת')
 }
 const descriptions={
  P:tr('Exploratory follow-up. P keeps the five original models. It adjusts for earlier feeding sounds, then adds the self-supervised correction when it agrees with the existing model on earlier recordings.',
   'בדיקת המשך. מודל P שומר על חמשת המודלים המקוריים. הוא מתקן לפי צלילי אכילה קודמים ומוסיף את התיקון מלמידה עצמית בהתאם למידת ההסכמה עם המודל הקיים בהקלטות קודמות.'),
  SD:tr('Exploratory follow-up. We apply both feeding adjustments S and D at full strength to the refitted model XR.',
   'בדיקת המשך. מפעילים את שני התיקונים לציון האכילה, S ו־D, במלואם על המודל שאימנו מחדש, XR.'),
  U:tr('Exploratory follow-up. U makes the self-supervised correction 50% stronger than P. It gave the best mean recall in colony 2.',
   'בדיקת המשך. מודל U מגביר את התיקון מלמידה עצמית ב־50% לעומת P. הוא הוביל בשיעור הזיהוי הממוצע במושבה 2.'),
  X:tr('The v42 model combines five predictions with fixed weights, then adjusts the four scores using sound patterns and previous predictions. These are the archived decisions.',
   'מודל הייחוס מגרסה 42 משלב חמש תחזיות במשקלים קבועים ומתקן את הציונים בעזרת דפוסי צליל ותחזיות קודמות. כאן מוצגות התחזיות המקוריות מהארכיון.'),
  XR:tr('We trained X again. The main run changed 83 summer decisions even though its mean recall rounds to the same number. We show both references because we could not reproduce every decision.',
   'אימנו שוב את X. באימון הראשי השתנו 83 החלטות במושבות הקיץ אף ששיעור הזיהוי הממוצע המעוגל נשאר זהה. אנו מציגים את שתי הגרסאות כי לא הצלחנו לשחזר את כל ההחלטות.'),
  A:tr('The Transformer compares the current call with up to 48 earlier calls and reads activity summaries over longer intervals. Here it decides on its own.',
   'הטרנספורמר משווה את הקריאה הנוכחית לעד 48 קריאות קודמות וקורא סיכומי פעילות על פני פרקי זמן ארוכים יותר. כאן הוא מחליט לבדו.'),
  G:tr('A small network learns how to weight five models from their performance across training groups. It sets 60% of the mixture. The other 40% keeps the original weights.',
   'רשת קטנה לומדת כמה משקל לתת לכל אחד מחמשת המודלים לפי הביצועים שלהם בקבוצות האימון. היא קובעת 60% מהמשקל ושומרת על 40% מהמשקלים המקוריים.'),
  S:tr('Every 256 calls, the model learns from earlier unlabeled recordings. It rewards agreement within 20 minutes and discourages a high feeding score for both calls in pairs 7–14 hours apart.',
   'בכל 256 קריאות המודל לומד מהקלטות קודמות ללא תוויות. הוא מתגמל הסכמה בין קריאות בטווח של 20 דקות ומפחית את הסיכוי ששתי קריאות בהפרש של 7 עד 14 שעות יקבלו ציון אכילה גבוה.'),
  B:tr('We combine the changing weights of G with the feeding adjustment learned from unlabeled calls in S. Both changes build on XR.',
   'על בסיס מודל XR שילבנו את המשקלים המשתנים של G עם תיקון ציון האכילה שנלמד מקריאות ללא תוויות במודל S.'),
  H:tr('Our primary test. We add the Transformer to B. It contributes 15% of the combined log scores, while the five models supply the other 85%. We keep the feeding adjustment.',
   'הניסוי הראשי. הוספנו למודל B את הטרנספורמר. הוא תורם 15% משילוב הציונים בסולם לוגריתמי וחמשת המודלים תורמים את שאר ה־85%. תיקון ציון האכילה נשמר.'),
  D:tr('We adjust XR using an earlier pattern. A high share of feeding-like calls 7–14 hours ago lowers the feeding score now. This could pick up a feeding schedule.',
   'מתקנים את XR לפי דפוס מוקדם יותר. שיעור גבוה של קריאות דמויות אכילה לפני 7 עד 14 שעות מוריד את ציון האכילה עכשיו. ייתכן שזה משקף את זמני ההאכלה.'),
  HD:tr('We apply the same 7–14 hour adjustment to H. This checks whether the pattern adds information after the three main changes.',
   'מפעילים את התיקון של מודל D על מודל H. כך אפשר לבדוק אם דפוסי אכילה מלפני 7 עד 14 שעות מוסיפים מידע אחרי שלושת השינויים המרכזיים.')
 }
 const keys=Object.keys(names)
 const labels=[tr('Feeding','אכילה'),tr('Mating protest','מחאה בעת הזדווגות'),null,tr('Sleep cluster','קבוצת שינה')]
 const observed=[0,1,3]
 const mean=values=>sum(values)/values.length
 const recall=(matrix,i)=>matrix[i][i]/sum(matrix[i])
 const signed=d=>(d>.00005?'+':d<-.00005?'−':'')+Math.abs(100*d).toFixed(2)
 let training='filtered',group='both',model='P'
 function summarize(k){
  const parts=(group==='both'?['1','2']:[group]).map(g=>reports[training][g][k])
  const matrix=parts[0].map((row,i)=>row.map((_,j)=>sum(parts.map(m=>m[i][j]))))
  return {matrix,score:mean(parts.map(m=>mean(observed.map(i=>recall(m,i)))))}
 }
 put('focus','01   /   THE FOLLOW-UP','01   /   בדיקת ההמשך')
 put('win','Can the bats <em>teach the model?</em>','מה העטלפים יכולים <em>ללמד את המודל?</em>')
 put('intuition','The target was 80% mean recall. After seeing the first results, we tried three more ways to recognize feeding on the same colonies. Model P did best. It corrected 317 errors from v42 and made 39 new ones.',
 'היעד היה שיעור זיהוי ממוצע של 80%. אחרי שראינו את התוצאות הראשונות ניסינו עוד שלוש דרכים לזהות אכילה באותן מושבות. מודל P הוביל. הוא תיקן 317 טעויות מגרסה 42 וטעה ב־39 קריאות שזוהו נכון קודם.')
 get('recipe').innerHTML=[
  [ltr('7–14')+' '+tr('hours','שעות'),tr('Look further back','מבט לאחור'),tr('P starts with five models. If many calls 7 to 14 hours earlier sounded like feeding, it lowers the feeding score now. This may reflect a feeding schedule.','מודל P מתחיל מחמישה מודלים. אם קריאות רבות לפני 7 עד 14 שעות נשמעו כמו אכילה, הוא מוריד את ציון האכילה עכשיו. ייתכן שזה משקף את זמני ההאכלה.')],
  ['20 '+tr('minutes','דקות'),tr('Learn from pairs','למידה מזוגות'),tr('Every 256 calls, a self-supervised model looks for similar sounds within 20 minutes. It learns to avoid giving both calls in a pair a high feeding score when they are 7 to 14 hours apart.','בכל 256 קריאות המודל מחפש דמיון בין צלילים בטווח של 20 דקות. הוא לומד להימנע מציון אכילה גבוה לשתי קריאות שההפרש ביניהן הוא 7 עד 14 שעות.')],
  ['64 '+tr('calls','קריאות'),tr('Check for agreement','בדיקת הסכמה'),tr('After at least 64 new calls, P checks how closely the learned correction tracks earlier feeding predictions. It applies the full correction once the correlation reaches 0.20.','אחרי לפחות 64 קריאות חדשות, P בודק עד כמה התיקון שלמד תואם לתחזיות אכילה קודמות. הוא מחיל את מלוא התיקון כשהמתאם מגיע ל־0.20.')]
 ].map(([num,title,body])=>'<div><strong>'+num+'</strong><h3>'+title+'</h3><p>'+body+'</p></div>').join('')
 put('direction','P reached <strong>88.84%</strong> in colony 1 and <strong>73.78%</strong> in colony 2, up from 83.80% and 62.06%. U led in colony 2 at 74.51%. We tested a <a href="#memory43">Transformer and a network that weighs the five models</a> separately. P uses neither addition.',
 'מודל P הגיע ל־<strong>88.84%</strong> במושבה 1 ול־<strong>73.78%</strong> במושבה 2, לעומת 83.80% ו־62.06%. במושבה 2 הוביל מודל U עם 74.51%. בדקנו גם <a href="#memory43">טרנספורמר ורשת שמשקללת חמישה מודלים</a>. שתי התוספות האלה אינן חלק מ־P.')
 put('finding','Our primary test H reached <strong>78.67%</strong>. The Transformer alone scored 54.68%. Self-supervision added to the refitted reference reached 79.86%. HD led the planned comparisons at 80.04%. The three follow-ups P, SD and U used the same test data. Without group 9, P scored 75.72% against 66.92% for X.',
 'המודל הראשי H הגיע ל־<strong>78.67%</strong>. הטרנספורמר לבדו הגיע ל־54.68%. הוספת למידה עצמית למודל הייחוס שאימנו מחדש הניבה 79.86%. מודל HD הוביל בהשוואות המתוכננות עם 80.04%. בדיקות ההמשך P, SD ו־U התבססו על אותם נתונים. ללא קבוצה 9 הגיע P ל־75.72% לעומת 66.92% במודל X.')
 put('k2','02   /   TWO SUMMER COLONIES','02   /   שתי מושבות קיץ')
 put('results','Did we reach <em>80%?</em>','האם הגענו <em>ל־80%?</em>')
 const trainingLabel=tr('Training groups','קבוצות האימון')
 controls('training',trainingLabel,regimes,k=>{training=k;render()})
 controls('groups',tr('Test colonies','מושבות הבדיקה'),[['both',tr('Both','שתיהן')],['1',groups[1]],['2',groups[2]]],k=>{group=k;render()})
 controls('models',tr('Choose a model to inspect','בחירת מודל לבדיקה'),keys.map(k=>[k,names[k]]),k=>{model=k;render()})
 get('header').innerHTML=[tr('Choose a model','בחרו מודל'),tr('Recall','זיהוי'),tr('Change','שינוי')].map(s=>'<span>'+s+'</span>').join('')
 put('method','Changes are percentage points from X. We average the three recall rates in each colony, then give both colonies equal weight. The counts combine all selected calls. No threat displays were labeled, so any threat prediction was an error.',
 'השינוי מוצג בנקודות אחוז לעומת X. בכל מושבה מחשבים ממוצע לשלושת שיעורי הזיהוי ונותנים לשתי המושבות משקל שווה. הספירות כוללות את כל הקריאות שנבחרו. בבדיקה לא היו תוויות איום, ולכן כל תחזית איום נחשבה לטעות.')
 function render(){
  press('training',training)
  press('groups',group)
  press('models',model)
  get('protocol').textContent=training==='filtered'?tr(
   'We trained on groups 16, 17, 10 and part of group 9. We excluded calls involving two bats that later appeared in the test colonies. Their voices may still be in the background.',
   'אימנו על קבוצות 16, 17, 10 וחלק מקבוצה 9. הסרנו קריאות בהשתתפות שני עטלפים שהופיעו בהמשך במושבות הבדיקה. ייתכן שעדיין שומעים אותם ברקע.'):tr(
   'We trained again on groups 16, 17 and 10 only. Removing all of group 9 also removes possible background voices of the two bats shared with the test colonies.',
   'אימנו מחדש רק על קבוצות 16, 17 ו־10. הוצאת קבוצה 9 במלואה מסירה גם קולות רקע אפשריים של שני העטלפים המשותפים למושבות הבדיקה.')
  const base=summarize('X').score
  for(const k of keys){
   const {score}=summarize(k),d=score-base
   get('models-'+k).innerHTML='<span>'+ltr(k)+'</span><span>'+names[k]+'</span><b dir="ltr">'+pct(score)+'</b><small dir="ltr" class="'+(d>0?'better':d<0?'worse':'')+'">'+(k==='X'?'—':signed(d))+'</small>'
  }
  const {matrix:m}=summarize(model)
  get('name').innerHTML=ltr(model)+' · '+names[model]
  get('summary').textContent=descriptions[model]
  get('matrix').innerHTML=observed.map(i=>{
   const r=recall(m,i)
   return '<div data-context="'+i+'"><div><span>'+labels[i]+'</span>'+ltr(fmt(m[i][i])+' / '+fmt(sum(m[i])))+'<b dir="ltr">'+pct(r)+'</b></div><div aria-hidden="true"><i style="width:'+pct(r)+'"></i></div></div>'
  }).join('')
  const correct=count(sum(observed.map(i=>m[i][i])))
  const total=count(sum(m.map(sum)))
  const misses=count(sum(m[3])-m[3][3]),fp=count(sum(m.slice(0,3).map(row=>row[3])))
  get('slips').innerHTML=tr(correct+' of '+total+' calls classified correctly. The model missed '+misses+' sleep interactions and made '+fp+' false sleep predictions.',
   correct+' מתוך '+total+' קריאות סווגו נכון. המודל החמיץ '+misses+' מפגשים בקבוצת שינה וסיווג בטעות '+fp+' קריאות כשינה.')
  const {fixes,losses,lo,hi}=paired[training][model]
  get('paired').hidden=group!=='both'||model==='X'
  get('paired').innerHTML=tr('Compared with X, this model corrected '+count(fixes)+' errors and made '+count(losses)+' new ones. Omitting one week at a time gave a change of '+ltr(signed(lo))+' to '+ltr(signed(hi))+' percentage points.',
   'בהשוואה ל־X המודל תיקן '+count(fixes)+' טעויות וטעה ב־'+count(losses)+' קריאות נוספות. כשהשמטנו בכל פעם שבוע אחד, השינוי נע בין '+ltr(signed(lo))+' ל־'+ltr(signed(hi))+' נקודות אחוז.')
 }
 render()
 put('k3','03   /   SEPARATE CHECK','03   /   בדיקה נפרדת')
 put('check','What about <em>group 8?</em>','מה קרה <em>בקבוצה 8?</em>')
 put('separate','We scored 187 calls from four bats in another group. None was in training. Two were also in colony 1. There was just one mating protest, so the mean here covers only feeding and sleep. It stays separate from the summer results.',
 'בדקנו 187 קריאות של ארבעה עטלפים בקבוצה נוספת. אף אחד מהם לא השתתף באימון. שניים השתתפו גם במושבה 1. הייתה רק קריאת מחאה אחת, ולכן הממוצע כאן מתייחס לאכילה ולשינה בלבד. התוצאה נפרדת ממבחן הקיץ.')
 controls('alternate',tr('Training groups for group 8','קבוצות האימון לבדיקה בקבוצה 8'),regimes,holdout)
 get('holdout').querySelector('thead').innerHTML='<tr>'+[tr('Model','מודל'),tr('Feeding','אכילה'),tr('Sleep','שינה'),tr('Mean','ממוצע')].map(s=>'<th scope="col">'+s+'</th>').join('')+'</tr>'
 function holdout(t){
  press('alternate',t)
  const m=reports[t][8]
  const rate8=k=>mean([0,3].map(i=>recall(m[k],i)))
  const hits=keys.filter(k=>m[k][1][1]===1)
  get('group8').innerHTML=tr(
   'P reached '+rate(rate8('P'))+' versus '+rate(rate8('X'))+' for X. '+(t==='filtered'?'P missed one additional feeding call. ':'P recognized four more feeding calls but missed eight more sleep interactions. ')+(hits.length?'Models '+hits.join(', ')+' recognized the single protest.':'All models missed the single protest.'),
   'מודל P הגיע ל־'+rate(rate8('P'))+' לעומת '+rate(rate8('X'))+' במודל X. '+(t==='filtered'?'מודל P החמיץ קריאת אכילה נוספת. ':'מודל P זיהה עוד ארבע קריאות אכילה והחמיץ עוד שמונה מפגשים בקבוצת שינה. ')+(hits.length?'המודלים '+ltr(hits.join(', '))+' זיהו את המחאה היחידה.':'כל המודלים החמיצו את המחאה היחידה.'))
  get('holdout').querySelector('tbody').innerHTML=keys.map(k=>'<tr data-model="'+k+'"><th scope="row">'+ltr(k)+'</th>'+[0,3].map(i=>'<td>'+ltr(m[k][i][i]+' / '+sum(m[k][i]))+'</td>').join('')+'<td>'+rate(rate8(k))+'</td></tr>').join('')
 }
 holdout('filtered')
 put('limit','<h3>What can we conclude?</h3><p>We calibrated on the first week of unlabeled recordings. We used call order and elapsed time, which can reflect feeding schedules. We withheld time of day, microphone identity, and the bats’ identities. We had already studied these groups before designing this test. Two summer colonies cannot establish a statistically reliable gain on new colonies.</p>',
 '<h3>מה אפשר להסיק?</h3><p>כיילנו את המודלים לפי הקלטות ללא תוויות מהשבוע הראשון. השתמשנו בסדר הקריאות ובמרווחים ביניהן, שעשויים לשקף את זמני ההאכלה. המודלים לא קיבלו את שעת היום, מזהה המיקרופון או זהות העטלפים. כבר הכרנו את הקבוצות האלה כשעיצבנו את הניסוי. שתי מושבות קיץ אינן מספיקות להוכחת שיפור מובהק סטטיסטית במושבות חדשות.</p>')

 get('limit').innerHTML+='<p>'+tr(
  'Our attempt to reproduce X changed 83 out of 2,733 decisions in the main test and 56 in the stricter test. We kept the archived X as our reference and also show the new fit XR. The reason for the differences is unresolved. <a href="https://github.com/yonidavidson/batchat/blob/main/tools/v43/REPLAY.md">Reproduction checks</a>',
  'כשניסינו לשחזר את X השתנו 83 מתוך 2,733 החלטות במבחן הראשי ו־56 במבחן המחמיר. שמרנו על X מהארכיון כנקודת הייחוס והצגנו גם את התוצאה של האימון החוזר XR. טרם התבררה הסיבה להבדל. <a href="https://github.com/yonidavidson/batchat/blob/main/tools/v43/REPLAY.md">בדיקת השחזור</a>')+'</p>'

 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 function openMovie(play){
  stop()
  if(!dialog.open)dialog.showModal()
  if(!film.getAttribute('src'))film.src='routing-v43.mp4?v=4300000001'
  if(track.track)track.track.mode='showing'
  if(play)film.play().catch(()=>{})
 }
 get('watch').onclick=()=>openMovie(true)
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>{
  film.pause()
  if(location.hash==='#v43-cinema')history.replaceState(null,'',location.pathname+location.search)
 }
 film.onerror=()=>{get('film-error').hidden=false}
 // A shared link opens the captioned player on its poster. Sound starts on a tap.
 const fromLink=()=>{if(location.hash==='#v43-cinema')openMovie(false)}
 window.addEventListener('hashchange',fromLink)
 fromLink()
})()
