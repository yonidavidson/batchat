// Data preparation uses Node 22 built-ins only. Reject any source revision
// different from the one inspected for this release.
import fs from 'node:fs'
import {extensions} from './analytics.mjs'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
async function get(url,hash){
 if(process.env.LOCAL_INPUTS){
  const b=fs.readFileSync('raw/'+(url.endsWith('.RDS')?'resp.rds':url.endsWith('Original.csv')?'egy.csv':'bats.csv'))
  assert.equal(createHash('sha256').update(b).digest('hex'),hash)
  return b
 }
 const r=await fetch(url)
 if(!r.ok)throw Error('Source request failed '+r.status)
 const bytes=Buffer.from(await r.arrayBuffer())
 assert.equal(createHash('sha256').update(bytes).digest('hex'),hash)
 return bytes
}
const [rds,csv,trials]=await Promise.all([
 get('https://raw.githubusercontent.com/maRce10/PR_BIR_2024/7cb5961bf73c48ce509aa8725334d33131131389/examples/response_calls.RDS','49c92fd7aa74f9b87100f0073f6089b05df73c91768899e2675852804a5e37c5'),
 get('https://raw.githubusercontent.com/mahika-c/bat-llm/68969a87a8effdf0e24bc5098946f3228958ac69/starter_code/Annotations_Original.csv','e53558a459c1ed5484ce57b24fb94c2b78fb3988aace6971aa6ade10dc7f3b24'),
 get('https://raw.githubusercontent.com/morceglo/Vocal-interactions-Thyroptera-tricolor/b80ee362cabb9f561d44742697e5686c016e1403/data/processed/calling-association-kinship-data.csv','414078827632f32ef48833a7db3915fec95bc2990285f4774422c5b46a1a947b')
])
function extract(raw){
 const d=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
 let p=31;
 const int=()=>{let n=d.getInt32(p);p+=4;return n}
 function readVec(){
   let t=int(),n=int()
   if(![13,14,16].includes(t)||n<1||n>160000)throw Error('Unexpected RDS vector')
   return Array.from({length:n},()=>{
     if(t===16){int();let len=int();if(len<0)return null;let q=p;p+=len;return String.fromCharCode(...raw.slice(q,p))}
     if(t===13)return int()
     p+=8;return d.getFloat64(p-8)
   })
 }
 // The offsets in this small RDS reader apply only to the pinned archive.
 const fields=Array.from({length:14},readVec), names=[...new Set(fields[0])], waves=[]
 p=33891
 for(let i=0;i<19;i++){
   if(i){let q=p;while(p<q+2000&&!(d.getInt32(p)===13&&d.getInt32(p+4)>80000&&d.getInt32(p+4)<150000))p++}
   waves.push(readVec())
 }
 const list=String.fromCharCode(...raw.slice(p,p+1500)).match(/T2018-[\w.-]+/g)
 if(!list||!names.every(n=>list.slice(0,19).includes(n)))throw Error('Wave order mismatch')
 const calls=list.slice(0,19).map((k,i)=>{
   const data=waves[i], pulses=[]
   let bat
   for(let j=0;j<fields[0].length;j++){
     if(fields[0][j]!==k)continue
     bat=Number(fields[8][j])
     const a=fields[2][j],b=fields[3][j],lo=fields[5][j],hi=fields[4][j]
     if(fields[7][j]!=='response'||fields[12][j]!=='juveniles'||b*400000>data.length)throw Error('Selection mismatch')
     const hz=[],amp=[]
     for(let l=0;l<16;l++){
       const mid=Math.round(400000*(a+(b-a)*l/15))
       let w=0,sum=0,energy=0
       for(let f=lo;f<=hi;f+=.5){
         let c=0,s=0
         for(let t=-40;t<=40;t++){
           const v=data[mid+t]*(1+Math.cos(Math.PI*t/40))
           c+=v*Math.cos(2*Math.PI*f*t/400);s+=v*Math.sin(2*Math.PI*f*t/400)
         }
         const pow=s*s+c*c
         w+=pow*pow;sum+=f*pow*pow;energy+=pow
       }
       hz.push(Math.round(sum/w*1000)/1000);amp.push(Math.sqrt(energy))
     }
     pulses.push([Math.round((a-.1)*1e6)/1000,Math.round((b-a)*1e6)/1000,...hz,...amp.map(x=>Math.round(x/Math.max(...amp)*1000)/1000)])
   }
   return {bat,pulses}
 })
 return {waves,calls}
}
function study(csv,templates){
 // Whole files stay together. Train on 4/5 of file ID residues.
 const counts=Array.from({length:13},()=>[0,0,0,0]),swap=Array.from({length:13},()=>[0,0,0,0])
 let total=0
 const files=new Map()
 function add(bucket,ctx,id,label){
   const j=id%5===0?2:0
   for(const k of [0,ctx]){bucket[k][j]++;bucket[k][j+1]+=Number(label)}
 }
 for(const line of csv.trim().split(/\r?\n/).slice(1)){
   const row=line.split(',').map(Number)
   const [id,, ,ctx,,,,post]=row
   total++
   if(ctx>0&&post>0)add(counts,ctx,id,post===2||post===4)
   if(!files.has(id))files.set(id,[])
   files.get(id).push(row)
 }
 for(const [id,rows] of files){
   rows.sort((a,b)=>a[8]-b[8])
   for(let i=1;i<rows.length;i++){
     const a=rows[i-1],b=rows[i]
     if(a[1]>0&&a[2]>0&&b[1]>0&&b[8]>a[9]&&a[3]>0&&a[1]!==a[2])add(swap,a[3],id,b[1]===a[2])
   }
 }
 function score(data){
   const prior=data[0][1]/data[0][0],brier=[0,0],prob=data.map(([n,y])=>(y+20*prior)/(n+20))
   data.slice(1).forEach(([, ,n,y],i)=>[prior,prob[i+1]].forEach((p,m)=>brier[m]+=(y*(1-p)**2+(n-y)*p*p)/data[0][2]))
   return {data,brier,prob}
 }
 const gaps=c=>c.pulses.slice(1).map((s,i)=>s[0]-c.pulses[i][0])
 let intervals=0,mae=[0,0]
 for(const c of templates){
   const training=templates.filter(z=>z.bat!==c.bat).flatMap(gaps).sort((a,b)=>a-b)
   const base=training[Math.floor(training.length/2)],g=gaps(c)
   for(let k=1;k<g.length;k++){
     intervals++
     mae[0]+=Math.abs(g[k]-base)
     mae[1]+=Math.abs(g[k]-g[k-1])
   }
 }
 return {total,departure:score(counts),turn:score(swap),intervals,mae:mae.map(x=>x/intervals)}
}
function features(x,sr){
 const n=x.length
 let mean=0
 for(const v of x)mean+=v/n
 const w=new Float64Array(n)
 let total=0
 for(let i=0;i<n;i++){w[i]=(x[i]-mean)*(.5-.5*Math.cos(i*2*Math.PI/(n-1)));total+=w[i]*w[i]}
 let band=0,peak=0,freq=0
 for(let k=38;k<=85;k++){
  const a=2*Math.PI*k*1000/sr,c=2*Math.cos(a)
  let z=0,y=0
  for(const sample of w){const val=sample+c*z-y;y=z;z=val}
  const p=Math.max(0,2*(z*z+y*y-c*z*y)/(n*total+1e-20))
  band+=p
  if(p>peak){peak=p;freq=k}
 }
 return [band,peak,freq]
}
function fit(waves,templates){
 let samples=[]
 for(let j=0;j<templates.length;j++){
   const {bat,pulses}=templates[j],x=waves[j]
   const measure=(ms,label)=>{
     const start=Math.round((100+ms)*400)-200
     samples.push([bat,label,...features(x.slice(start,start+400),400000)])
   }
   for(let i=0;i<pulses.length-1;i++){
     const [t,d]=pulses[i], end=pulses[i+1][0]
     if(d>=1&&end-t-d>=2){
       measure(t+d/2,1);measure((t+d+end)/2,0)
     }
   }
 }
 function centers(rows){return [0,1].map(k=>{
   const subset=rows.filter(x=>x[1]===k)
   return [2,3].map(i=>subset.reduce((a,x)=>a+x[i],0)/subset.length)
 })}
 const matrix=[[0,0],[0,0]],folds=[]
 for(let id of new Set(samples.map(r=>r[0]))){
   const c=centers(samples.filter(z=>z[0]!==id)),fold=[0,0]
   for(const [bat,y,b,p] of samples)if(bat===id){
     const d=c.map(([s,t])=>(b-s)**2+(p-t)**2)
     const k=Number(d[1]<d[0])
     matrix[y][k]++;fold[0]+=Number(y===k);fold[1]++
   }
   folds.push([id,...fold])
 }
 return {matrix,folds,centers:centers(samples)}
}
const {waves,calls}=extract(gunzipSync(rds))
const results={...study(csv.toString(),calls),detector:fit(waves,calls)}
assert.equal(results.total,91080)
assert.equal(calls.length,19)
assert.equal(calls.flatMap(c=>c.pulses).length,198)
const data=calls.flatMap((t,i)=>t.pulses.map(p=>[i,...p].join(','))).join('\n')+'\n'
fs.writeFileSync('data/contours.csv',data)
fs.writeFileSync('dist/calls.json',JSON.stringify(calls))
fs.writeFileSync('dist/results.json',JSON.stringify(results,(_,v)=>typeof v==="number"?Number(v.toFixed(12)):v))
const extra=extensions(trials.toString(),csv.toString(),calls,waves,features)
fs.writeFileSync('dist/experiments.json',JSON.stringify(extra,(_,v)=>typeof v==='number'?Number(v.toFixed(9)):v))
console.log({roost:extra.roost.metrics,egypt:extra.egypt.brier,detector:extra.detection.matrix,timing:extra.timing})
