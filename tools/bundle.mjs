import fs from 'node:fs'
const read=name=>fs.readFileSync('dist/'+name,'utf8')
const b64=name=>fs.readFileSync('dist/'+name).toString('base64')
const data={classifier:JSON.parse(read('colony.json')),colonyPCM:b64('colony.pcm'),scenes:JSON.parse(read('scenes.json')),pairs:JSON.parse(read('pairs.json')),turns:b64('turns.bin'),calls:JSON.parse(read('calls.json')),results:JSON.parse(read('results.json')),experiments:JSON.parse(read('experiments.json')),wasm:b64('batchat.wasm')}
let page=read('index.html').replace(/\?v=[0-9a-f]{10}(?=")/g,'').replace('<link rel="stylesheet" href="style.css">',()=>'<style>'+read('style.css')+'</style>')
for(const pic of ['flight','leaf','forest','egypt'])page=page.replaceAll('assets/'+pic+'.png','data:image/png;base64,'+b64('assets/'+pic+'.png'))
page=page.replace(/<meta property="og:image".*?>/,'')
for(const js of ['language','acoustics','lab','research','forest','night','echo','features','call-audio','classify']){
 const prefix=js==='lab'?'window.BAT_PACK='+JSON.stringify(data)+';\n':''
 page=page.replace('<script src="'+js+'.js" defer></script>',()=>'<script>'+prefix+read(js+'.js')+'</script>')
}
if(/<script src=|<link rel="stylesheet"/.test(page))throw Error('Missing offline resources')
const media=fs.existsSync('dist/batchat.mp4')
if(media){
 page=page.replace('assets/poster.jpg','data:image/jpeg;base64,'+b64('assets/poster.jpg'))
 .replace('src="film-he.vtt"','src="data:text/vtt;base64,'+b64('film-he.vtt')+'"')
 .replace('src="film.vtt"','src="data:text/vtt;base64,'+b64('film.vtt')+'"')
 .replace('<video id="film"', '<video id="film" src="data:video/mp4;base64,'+b64('batchat.mp4')+'"')
 .replace('href="batchat.mp4"', 'href="https://yonidavidson.github.io/batchat/batchat.mp4"')
}
fs.mkdirSync('release',{recursive:true})
fs.writeFileSync('release/BatChat.html',page)
if(media){
 fs.copyFileSync('dist/batchat.mp4','release/BatChat.mp4')
 fs.copyFileSync('dist/film-he.vtt','release/BatChat-he.vtt')
 fs.copyFileSync('dist/film.vtt','release/BatChat.vtt')
}
