// Nonparametric, first-order conditional generator. The microphone steering is a UI mapping.
'use strict'
const SoundLab=(()=>{
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length
 const limit=(x,l,h)=>Math.min(h,Math.max(l,x))
 const pitch=p=>mean(p.slice(2,18))
 const length=p=>p.at(-1)[0]+p.at(-1)[1]
 const describe=p=>[p.length,length(p),mean(p.map(pitch)),mean(p.map(t=>t[1]))]
 const rng=s=>()=>((s=Math.imul(1664525,s)+1013904223>>>0)/4294967296)
 function fit(input){
  const starts=input.map(r=>r.pulses[0])
  const edges=input.flatMap(({pulses:p})=>p.slice(1).map((b,j)=>({
   a:p[j],b,f:pitch(p[j]),dt:b[0]-p[j][0]
  })))
  function neighbors(a){
   const f=pitch(a)
   const dist=e=>((f-e.f)/5)**2+((a[1]-e.a[1])/1.5)**2+
      ((a[5]-a[15]-e.a[5]+e.a[15])/8)**2
   return edges.map(e=>({e,d:dist(e)})).sort((a,b)=>a.d-b.d).slice(0,9).map(x=>x.e)
  }
  function generate(seed,count,steer=0){
   const rand=rng(seed),pick=a=>a[Math.floor(rand()*a.length)]
   const initial=pick(starts),p=[]
   let onset=0
   for(let i=0;i<count;i++){
    const prev=p.at(-1),group=i?neighbors(prev):null
    const src=i?pick(group):null,other=i?pick(group):null
    let v=i?src.b:initial,u=i?other.b:pick(starts)
    const blend=.12+.34*rand()
    const pulse=v.map((x,j)=>x+blend*(u[j]-x))
    if(i)onset+=Math.max(prev[1]+.42,src.dt+blend*(other.dt-src.dt))
    pulse[0]=onset
    for(let k=2;k<18;k++)pulse[k]=limit(pulse[k]+steer,30,86)
    p.push(pulse)
   }
   // Limit the time span while preserving each envelope and avoiding overlap.
   const scale=Math.min(1,142/length(p))
   return p.map(a=>a.map((v,i)=>i<2?v*scale:v))
  }
  return {neighbors,generate,n:edges.length}
 }
 function vary(p,kind,n){
  return p.map((a,i)=>a.map((v,j)=>j===0&&kind==='timing'?v*(1+n/100):
   j>1&&j<18&&kind==='pitch'?v+n:j>=18&&kind==='level'?v*10**(n/20):v))
 }
 function nearest(calls,p){
  const desc=describe(p),ref=calls.map(x=>describe(x.pulses)),spread=[5,45,6,1.5]
  const d=r=>r.reduce((s,x,i)=>s+((x-desc[i])/spread[i])**2,0)
  return ref.map((r,i)=>[d(r),i]).sort((a,b)=>a[0]-b[0])[0][1]
 }
 function tone(x,sr){
  if(!x.length)return 0
  let avg=0,power=0
  for(const v of x)avg+=v/x.length
  for(const v of x)power+=(v-avg)**2
  if(power/x.length<.000025)return 0
  const lo=Math.max(2,Math.floor(sr/3300)),hi=Math.min(x.length>>1,Math.ceil(sr/350))
  const corr=new Float32Array(hi+2)
  for(let k=lo-1;k<=hi+1;k++){
    let ab=0,aa=0,bb=0
    for(let i=0;i+k<x.length;i+=2){
     const a=x[i]-avg,b=x[i+k]-avg
     ab+=a*b;aa+=a*a;bb+=b*b
    }
    corr[k]=ab/Math.sqrt(aa*bb+1e-15)
  }
  for(let i=lo;i<=hi;i++)if(corr[i]>.81&&corr[i]>=corr[i-1]&&corr[i]>corr[i+1]){
   const offset=.5*(corr[i-1]-corr[i+1])/(corr[i-1]+corr[i+1]-2*corr[i])
   return Math.round(sr/(i+offset))
  }
  return 0
 }
 function benchmark(calls){
  let n=0,loss=0,copy=0,interval=0
  for(const bat of new Set(calls.map(c=>c.bat))){
   const m=fit(calls.filter(c=>c.bat!==bat))
   for(const {pulses:p} of calls.filter(c=>c.bat===bat)){
    for(let i=1;i<p.length;i++){
     const a=p[i-1],b=p[i],group=m.neighbors(a)
     n++;copy+=Math.abs(pitch(a)-pitch(b))
     loss+=Math.abs(mean(group.map(e=>pitch(e.b)))-pitch(b))
     interval+=Math.abs(mean(group.map(e=>e.dt))-(b[0]-a[0]))
    }
   }
  }
  return {n,loss:loss/n,copy:copy/n,interval:interval/n}
 }
 function history(rows){
  const pairs=new Map(),pred=[],groups=[[],[],[],[],[]]
  for(const a of rows){
   const [date,f,r]=a,key=f+'-'+r
   const list=pairs.get(key)||[];list.push(a);pairs.set(key,list)
   const prior=rows.filter(t=>t[0]<date)
   const mine=prior.filter(t=>t[2]===r)
   if(!mine.length)continue
   const p=mean(prior.map(t=>Number(t[5]>0)))
   const q=(mine.filter(t=>t[5]).length+3*p)/(mine.length+3)
   const y=Number(a[5]>0)
   groups[Math.min(4,Math.floor(q*5))].push([q,y])
   pred.push([mine.some(t=>t[1]===f),(p-y)**2,(q-y)**2])
  }
  const sub=a=>[a.length,mean(a.map(t=>t[1])),mean(a.map(t=>t[2]))]
  const repeat=[...pairs.values()].filter(a=>new Set(a.map(t=>t[0])).size>1)
  return {repeat:repeat.length,changed:repeat.filter(a=>a.some(t=>t[5])&&a.some(t=>!t[5])).length,
   scores:[sub(pred),sub(pred.filter(t=>!t[0])),sub(pred.filter(t=>t[0]))],
   cal:groups.map(a=>a.length?sub(a.map(([q,y])=>[null,q,y])):[0,0,0])}
 }
 return {fit,vary,describe,nearest,benchmark,tone,history,limit,mean,rng}
})()
if(typeof module!=='undefined')module.exports=SoundLab
