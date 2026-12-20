// Produce one portable HTML document. No CDN, server or network needed.
import fs from 'node:fs'
const read=name=>fs.readFileSync('dist/'+name,'utf8')
const b64=name=>fs.readFileSync('dist/'+name).toString('base64')
const media=fs.existsSync('dist/batchat.mp4')
const data={calls:JSON.parse(read('calls.json')),results:JSON.parse(read('results.json')),wasm:b64('batchat.wasm')}
let page=read('index.html').replace('<link rel="stylesheet" href="style.css">',()=>'<style>'+read('style.css')+'</style>')
 .replace('<script src="lab.js" defer></script>',()=>'<script>window.BAT_PACK='+JSON.stringify(data)+';\n'+read('lab.js')+'</script>')
for(const pic of ['flight','leaf'])page=page.replaceAll('assets/'+pic+'.png','data:image/png;base64,'+b64('assets/'+pic+'.png'))
if(media){
 page=page.replace('assets/poster.jpg','data:image/jpeg;base64,'+b64('assets/poster.jpg'))
 .replace('src="film.vtt"','src="data:text/vtt;base64,'+b64('film.vtt')+'"')
 .replace('<video id="film"', '<video id="film" src="data:video/mp4;base64,'+b64('batchat.mp4')+'"')
}
fs.mkdirSync('release',{recursive:true})
fs.writeFileSync('release/BatChat.html',page)
if(media){
 fs.copyFileSync('dist/batchat.mp4','release/BatChat.mp4')
 fs.copyFileSync('dist/film.vtt','release/BatChat.vtt')
}
