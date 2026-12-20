import {createCanvas,loadImage} from '@napi-rs/canvas'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import fs from 'node:fs'
const [spans,duration]=JSON.parse(fs.readFileSync('timing.json'))
const flight=await loadImage('../dist/assets/flight.png'),leaf=await loadImage('../dist/assets/leaf.png')
const W=1080,H=1350,can=createCanvas(W,H),c=can.getContext('2d'),fps=24
const cream='#fcf9eb',mint='#6ef4cd',gold='#ffbd68',muted='#abbfc8',bg='#03121e'
const clamp=x=>Math.max(0,Math.min(1,x)),ease=u=>.5-.5*Math.cos(Math.PI*clamp(u))
function title(txt,y,size=76,col=cream,italic=false){
 c.fillStyle=col;c.font=(italic?'italic ':'')+size+'px "DejaVu Serif"';c.textAlign='center'
 c.fillText(txt,540,y,954)
}
function line(x,y,X,Y,color,width=1){
 c.strokeStyle=color;c.lineWidth=width;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke()
}
function label(txt,y,col=muted,size=29,x=540){
 c.fillStyle=col;c.font=size+'px "DejaVu Sans Mono"';c.textAlign='center';c.fillText(txt,x,y,960)
}
function darken(top,bottom){
 let g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,'rgba(1,9,16,'+top+')');g.addColorStop(.43,'rgba(1,9,16,.04)');g.addColorStop(.85,'rgba(1,10,18,'+bottom+')');g.addColorStop(1,bg);c.fillStyle=g;c.fillRect(0,0,W,H)
}
function spectrum(i){
 let im=createCanvas(902,480),p=im.getContext('2d'),bytes=fs.readFileSync('power'+i+'.bin'),n=bytes.length/91
 for(let x=0;x<902;x++){
   const j=Math.round(x/902*3100),clr=x<360?gold:mint
   for(let y=0;y<90;y++){
    let u=0
    for(let a=0;a<4;a++)u=Math.max(u,bytes[y*n+j+a]/255)
    if(u<.06)continue
    p.globalAlpha=u*u*.56;p.fillStyle=clr;p.fillRect(x-3,470-5.05*y,7,12)
    if(u>.6){p.globalAlpha=(u-.6)*2;p.fillStyle=cream;p.fillRect(x,470-5.05*y,2,5)}
   }
 }
 return im
}
const specs=[spectrum(7),spectrum(8)]
function plot(i,now,top,sub){
 label(top,165,mint,28);title(sub,281,77)
 const left=102,y=435
 for(let k=0;k<=4;k++){
  let yy=y+470-5.05*(k*20/.9375)
  label(String(k*20),yy+9,muted,25,56);line(left,yy,1004,yy,'#234153')
 }
 for(let k=0;k<=300;k+=50){
   let a=left+k/310*902;line(a,y+39,a,y+470,'#183747');label(String(k),y+512,muted,23,a)
 }
 label('kHz',420,muted,24,87);label('ms',947,muted,24,1040)
 c.drawImage(specs[i],left,y)
 const x=left+178/310*902
 line(left,y-36,x,y-36,'#90b2c3',2);line(x,y-47,x,y+470,'#659689',1.4)
 line(left,y-47,left,y-25,'#90b2c3',2)
 label('178 ms',y-57,cream,26,(left+x)/2)
 if(now>=0&&now<=6.2){
  let cursor=left+902*now/6.2
  c.fillStyle='rgba(127,222,255,.045)';c.fillRect(left,y+40,cursor-left,430)
  line(cursor,y+26,cursor,y+473,cream,3)
  c.fillStyle=cream;c.beginPath();c.arc(cursor,y+28,7,0,Math.PI*2);c.fill()
 }
 label('INQUIRY',1064,gold,30,270);label('REPLY',1064,mint,30,798)
 title('Time since the whistle began',1175,38,cream,true)
}
const pc=Array.from({length:67},(_,i)=>[i*691%1080,i*i*983%1350,1+((i*87)%31)/13])
function frame(t){
 const ix=spans.findLastIndex(([i,a])=>t>a-.28),[id,start,stop]=spans[Math.max(0,ix)]
 let past=t-start,u=clamp(past/(stop-start))
 c.fillStyle=bg;c.fillRect(0,0,W,H)
 const art=[0,1,2,3,5,9,10].includes(id)
 if(art){
  const pic=[1,3,9].includes(id)?leaf:flight
  let w=pic.width*(H/pic.height)*1.06
  c.drawImage(pic,-(w-W)*(pic===leaf?.52:.645),-42,w,H*1.06)
  darken(.54,.96)
 }else{
  const g=c.createRadialGradient(540,490,1,540,568,950);g.addColorStop(0,'#0b2935');g.addColorStop(1,'#020b14');c.fillStyle=g;c.fillRect(0,0,W,H)
 }
 for(let [x,y,r] of pc){
  c.globalAlpha=(art?.52:.19)*(.55+.45*Math.sin(x+t*.94))
  c.fillStyle=x%2?gold:mint;c.beginPath();c.arc((x+12*Math.sin(t*.25+y)+1080)%1080,(y+2700-6*t*r)%1350,r,0,Math.PI*2);c.fill()
 }
 c.globalAlpha=1
 if(id===0){
  label('A  F I E L D  S T U D Y   /   I L L U S T R A T E D',104,cream,24)
  title('BatChat',1040,147);title('A voice in the leaves',1140,53,mint,true)
 }else if(id===1){
  label('C O S T A   R I C A',110,cream)
  title('A home for a night',1040,84);title('Spix’s disc-winged bat',1140,47,mint,true)
 }else if(id===2||id===3){
  for(let k=0;k<4;k++){
    let f=(k/4+(t*.37))%1;c.globalAlpha=(1-f)*.54;c.strokeStyle=id===2?gold:mint;c.lineWidth=2.3
    c.beginPath();c.arc(id===2?342:540,id===2?574:560,55+f*590,0,Math.PI*2);c.stroke()
  }
  c.globalAlpha=1;title(id===2?'In flight':'Inside the leaf',1050,93);label(id===2?'THE INQUIRY':'THE RESPONSE',1145,id===2?gold:mint,33)
 }else if(id===4){
  label('MEASURED IN THE FIELD',185,mint)
  for(let k=0;k<60;k++){
    let a=k*Math.PI/30-Math.PI/2,h=k%5?20:41
    line(540+351*Math.cos(a),645+351*Math.sin(a),540+(351+h)*Math.cos(a),645+(351+h)*Math.sin(a),k/60<ease(u*1.72)?mint:'#36555d',4)
  }
  title(Math.round(178*ease(u*1.72))+' ms',690,128)
  title('Average time between call starts',1125,42,cream,true)
  label('CHAVERRI, GILLAM & VONHOF  /  2010',1215,muted,24)
 }else if(id===5){
  title('Can we answer?',1070,96);label('THE SYNTHESIS EXPERIMENT',1175,mint,29)
 }else if(id===6){
  label('REPLY CONTOURS',160,mint)
  title('From recordings',284,85);title('to a new call',379,85,cream,true)
  const calls=profiles
  let n=0
  for(let r=0;r<calls.length;r++){
   for(const pulse of calls[r].pulses){
    let x=100+pulse[0]*6.8,y=469+r*31
    c.globalAlpha=.25+.75*ease((u*255-n++)/16)
    for(let j=0;j<15;j++)line(x+j*1.55,y-(pulse[j+2]-58)*.8,x+(j+1)*1.55,y-(pulse[j+3]-58)*.8,r%2?gold:mint,3)
   }
  }
  c.globalAlpha=1;title('198 syllables in 19 replies',1152,52)
  label('8 JUVENILES   /   ARAYA-SALAS DATA',1236,muted,25)
 }else if([7,8,17,18].includes(id)){
  const i=Number(id===8||id===18)
  plot(i,id>10?past:-1,'SYNTHETIC   /   20× SLOWER',i?'Seventeen syllables':'Nine syllables')
 }else if(id===9){
  title('Would a bat',992,90);title('recognize it?',1100,93,mint,true);label('NO LIVE PLAYBACK TESTS',1205,cream)
 }else {
  title('A way home',1010,100);title('BatChat',1125,64,mint,true);label('YONI DAVIDSON  /  RUST + WEBASSEMBLY',1220,muted,25)
 }
 const fade=ix<0?1-ease(t/1.15):Math.max(1-ease((t-start+.28)/.32), ix+1<spans.length ? ease((t-spans[ix+1][1]+.6)/.32) : ease((t-duration+1.55)/1.55))
 c.globalAlpha=fade;c.fillStyle=bg;c.fillRect(0,0,W,H);c.globalAlpha=1
}
const profiles=JSON.parse(fs.readFileSync('../dist/calls.json'))
const proc=spawn('ffmpeg',['-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-s','1080x1350','-pix_fmt','rgba','-r','24','-i','-','-i','sound.wav','-vf','format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','19','-threads','3','-c:a','aac','-b:a','192k','-movflags','+faststart','-metadata','title=BatChat | A voice in the leaves','../dist/batchat.mp4'],{stdio:['pipe','inherit','inherit']})
const done=once(proc,'exit')
for(let n=0;n<Math.ceil(duration*fps);n++){
 frame(n/fps)
 if(n===80)fs.writeFileSync('../dist/assets/poster.jpg',can.toBuffer('image/jpeg',90))
 if(!proc.stdin.write(can.data()))await once(proc.stdin,'drain')
}
proc.stdin.end()
if((await done)[0]!==0)throw Error('encode')
