// Shared by the training pipeline, the live page and the offline bundle.
'use strict'
const BatFeatures=(()=>{
  const rate=32000, n=512, hop=160, dim=28
  const make=fn=>Float64Array.from({length:n},(_,i)=>fn(i))
  const win=make(i=>.5-.5*Math.cos(2*Math.PI*i/n))
  const cos=make(i=>Math.cos(2*Math.PI*i/n)), sin=make(i=>-Math.sin(2*Math.PI*i/n))
  const order=make(i=>parseInt(i.toString(2).padStart(9,'0').split('').reverse().join(''),2))
  const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0)
  function spectrum(samples,offset,r,im){
    for(let i=0;i<n;i++){r[order[i]]=samples[offset+i]*win[i];im[i]=0}
    for(let size=2;size<=n;size*=2){
      const half=size/2
      for(let start=0;start<n;start+=size)for(let i=start;i<start+half;i++){
        const k=(i-start)*n/size,j=i+half
        const a=r[j]*cos[k]-im[j]*sin[k],b=r[j]*sin[k]+im[j]*cos[k]
        r[j]=r[i]-a;im[j]=im[i]-b;r[i]+=a;im[i]+=b
      }
    }
    const bands=new Array(dim).fill(0)
    for(let k=8;k<8+dim*8;k++)bands[(k>>3)-1]+=r[k]*r[k]+im[k]*im[k]
    return bands
  }
  function analyze(input){
    if(input.length<rate*.2)throw Error('short')
    // Keep up to 1.5 s around the strongest 32 ms block.
    let center=0,best=-1
    for(let i=0;i+1024<=input.length;i+=512){
      let power=0
      for(let j=i;j<i+1024;j++)power+=input[j]**2
      if(power>best){center=i+512;best=power}
    }
    const start=Math.max(0,Math.min(input.length-48000,center-24000))
    const samples=input.subarray(start,start+48000)
    const r=make(()=>0),im=make(()=>0),raw=[],powers=[]
    for(let i=0;i+n<=samples.length;i+=hop){
      const bands=spectrum(samples,i,r,im)
      raw.push(bands);powers.push(bands.reduce((s,v)=>s+v,0))
    }
    const max=Math.max(...powers,1e-12)
    const frames=raw.map(row=>row.map(v=>Math.max(-1,Math.log10(Math.max(v/max,1e-8))/6)))
    const active=powers.map(v=>v>=max*.003)
    return {samples,frames,active,start,peak:Math.sqrt(max)/n}
  }
  function summarize(rows){
    const p=rows[0].length,mean=Array(p).fill(0),varSum=mean.slice(),diff=mean.slice()
    rows.forEach((r,i)=>r.forEach((v,j)=>{
      mean[j]+=v/rows.length
      if(i)diff[j]+=Math.abs(v-rows[i-1][j])/Math.max(1,rows.length-1)
    }))
    for(const r of rows)r.forEach((v,j)=>varSum[j]+=(v-mean[j])**2/rows.length)
    return mean.concat(varSum.map(Math.sqrt),diff)
  }
  function encode(x,model){
    const p=model.encoder
    const rows=x.frames.filter((_,i)=>x.active[i])
    const dense=(a,l)=>l.w.map((w,j)=>Math.max(0,dot(w,a)+l.b[j]))
    const z=rows.map(row=>p.reduce(dense,row.map((v,j)=>(v-model.mean[j])/model.scale[j])))
    return {spectrum:summarize(rows),predictive:summarize(z)}
  }
  function score(x,m){
    if(x.peak<.00004 || x.active.filter(Boolean).length<5)return null
    const {spectrum,predictive}=encode(x,m)
    const all={spectrum,predictive,combined:spectrum.concat(predictive)}
    const results=m.heads.map(h=>{
      const v=all[h.type].map((x,j)=>(x-h.mean[j])/h.scale[j])
      const logit=(dot(v,h.w)+h.b)/h.temperature
      return {type:h.type,p:1/(1+Math.exp(-logit)),v}
    })
    const chosen=results[m.winner],vector=results[0].v
    const distance=a=>Math.sqrt(a.reduce((s,v,i)=>s+(v-vector[i])**2,0)/a.length)
    const nearest=m.references.map((item,i)=>({i,d:distance(item.vector)})).sort((a,b)=>a.d-b.d)[0]
    return {p:chosen.p,results,nearest,outlier:nearest.d>m.limit}
  }
  return {rate,analyze,score}
})()
if(typeof module!=='undefined')module.exports=BatFeatures
