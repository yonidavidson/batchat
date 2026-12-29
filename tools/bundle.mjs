import fs from 'node:fs'
const read=name=>fs.readFileSync('dist/'+name,'utf8')
const b64=name=>fs.readFileSync('dist/'+name).toString('base64')
const data={classifier:JSON.parse(read('colony.json')),colonyPCM:b64('colony.pcm'),scenes:JSON.parse(read('scenes.json')),pairs:JSON.parse(read('pairs.json')),turns:b64('turns.bin'),calls:JSON.parse(read('calls.json')),results:JSON.parse(read('results.json')),experiments:JSON.parse(read('experiments.json')),wasm:b64('batchat.wasm')}
let page=fs.readFileSync('tools/archive/lab.html','utf8').replace(/\?v=[0-9a-f]{10}(?=")/g,'')
for(const css of ['style.css','v34.css','v35.css','v36.css','v37.css','v38.css','v39.css','v40.css','v41.css','v42.css','v43.css','v46.css']){
 page=page.replace('<link rel="stylesheet" href="'+css+'">',()=>'<style>'+read(css)+'</style>')
}
for(const pic of ['flight','leaf','forest','egypt'])page=page.replaceAll('assets/'+pic+'.png','data:image/png;base64,'+b64('assets/'+pic+'.png'))
page=page.replace(/<meta property="og:image".*?>/,'')
for(const js of ['language','acoustics','lab','research','forest','night','echo','features','call-audio','classify','v34','v35','v36','v37','v38','v39','v40','v41','v42','v43','v46']){
 const prefix=js==='lab'?'window.BAT_PACK='+JSON.stringify(data)+';\n':''
 page=page.replace('<script src="'+js+'.js" defer></script>',()=>'<script>'+prefix+read(js+'.js')+'</script>')
}
if(/<script src=|<link rel="stylesheet"/.test(page))throw Error('Missing offline resources')
fs.mkdirSync('release',{recursive:true})
function inlineFilm(page,id,mp4,poster,en,he){
 return page.replaceAll(poster,'data:image/jpeg;base64,'+b64(poster))
  .replace('src="'+he+'"','src="data:text/vtt;base64,'+b64(he)+'"')
  .replace('src="'+en+'"','src="data:text/vtt;base64,'+b64(en)+'"')
  .replace('<video id="'+id+'"','<video id="'+id+'" src="data:video/mp4;base64,'+b64(mp4)+'"')
  .replace('href="'+mp4+'"','href="https://yonidavidson.github.io/batchat/'+mp4+'"')
}
function embed(id,mp4,poster,en,he,out){
 if(!fs.existsSync('dist/'+mp4))return
 page=inlineFilm(page,id,mp4,poster,en,he)
 fs.copyFileSync('dist/'+mp4,'release/'+out+'.mp4')
 fs.copyFileSync('dist/'+he,'release/'+out+'-he.vtt')
 fs.copyFileSync('dist/'+en,'release/'+out+'.vtt')
}
embed('film','batchat.mp4','assets/poster.jpg','film.vtt','film-he.vtt','BatChat')
embed('v34-film','context-v34.mp4','assets/context-v34.jpg','context-v34.en.vtt','context-v34.he.vtt','BatChat-v34')
embed('v35-film','context-v35.mp4','assets/context-v35.jpg','context-v35.en.vtt','context-v35.he.vtt','BatChat-v35')
embed('v36-film','sequence-v36.mp4','assets/sequence-v36.jpg','sequence-v36.en.vtt','sequence-v36.he.vtt','BatChat-v36')
embed('v37-film','transfer-v37.mp4','assets/transfer-v37.jpg','transfer-v37.en.vtt','transfer-v37.he.vtt','BatChat-v37')
embed('v38-film','context-v38.mp4','assets/context-v38.jpg','context-v38.en.vtt','context-v38.he.vtt','BatChat-v38')
embed('v39-film','transfer-v39.mp4','assets/transfer-v39.jpg','transfer-v39.en.vtt','transfer-v39.he.vtt','BatChat-v39')
embed('v40-film','update-v40.mp4','assets/update-v40.jpg','update-v40.en.vtt','update-v40.he.vtt','BatChat-v40')
embed('v41-film','transfer-v41.mp4','assets/transfer-v41.jpg','transfer-v41.en.vtt','transfer-v41.he.vtt','BatChat-v41')
embed('v42-film','circuit-v42.mp4','assets/circuit-v42.jpg','circuit-v42.en.vtt','circuit-v42.he.vtt','BatChat-v42')
embed('v43-film','routing-v43.mp4','assets/routing-v43.jpg','routing-v43.en.vtt','routing-v43.he.vtt','BatChat-v43')
embed('v46-film','batchat-v46.mp4','assets/batchat-v46-poster.jpg','batchat-v46.en.vtt','batchat-v46.he.vtt','BatChat-v46')
// Keep the v46 player switchable and the shared file readable without a VTT player.
if(fs.existsSync('dist/batchat-v46-en-he.mp4')){
 const download='batchat-v46-en-he.mp4'
 fs.copyFileSync('dist/'+download,'release/'+download)
}
if(fs.existsSync('dist/research/index.html')){
 fs.mkdirSync('release/research',{recursive:true})
 for(const f of ['index.html','review.html'])fs.copyFileSync('dist/research/'+f,'release/research/'+f)
}
// Archive the historical lab only in the test workspace, outside the release artifact.
fs.writeFileSync('tests/.legacy-bundle.html',page)
page=null

function researchSite(){
 const photo='url(data:image/png;base64,'+b64('assets/egypt.png')+')'
 // Shared CSS also styles the retired lab. Embed the research page's photo once.
 const css=name=>read(name).replaceAll('url(assets/egypt.png)','var(--bat-photo)')
   .replace(/url\(assets\/(flight|forest)\.png\)/g,'none')
 let html=read('index.html').replace(/\?v=[0-9a-f]{10}(?=")/g,'')
   .replace(/<meta property="og:image".*?>/,'')
   .replace(/<link rel="stylesheet" href="([\w-]+\.css)">/g,(_,file)=>'<style>'+css(file)+'</style>')
   .replace('</head>',()=>'<style>:root{--bat-photo:'+photo+'}</style></head>')
   .replace(/<script src="([\w-]+\.js)"(?: defer)?><\/script>/g,(_,file)=>'<script>'+read(file)+'</script>')
   .replaceAll('href="https://yonidavidson.github.io/batchat/research/"','href="research/index.html"')
   .replaceAll('href="https://yonidavidson.github.io/batchat/research/review.html"','href="research/review.html"')
 if(/<script src=|<link rel="stylesheet"|window\.BAT_PACK/.test(html))throw Error('Check research page assets')
 return html
}
const study=inlineFilm(researchSite(),'v46-film','batchat-v46.mp4','assets/batchat-v46-poster.jpg','batchat-v46.en.vtt','batchat-v46.he.vtt')
fs.writeFileSync('release/BatChat.html',study)
