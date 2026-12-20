// Reproducible out-of-sample comparisons. No synthetic audio in the test set.
import assert from 'node:assert/strict'
const mean=x=>x.reduce((s,a)=>s+a,0)/x.length
const unique=x=>Array.from(new Set(x))
function roost(text){
 const raw=text.trim().split(/\r?\n/).slice(1).map(s=>s.replaceAll('"','').split(','))
 const keys=unique(raw.flatMap(x=>x.slice(2,4))).sort()
 // Analysis labels are local to this dataset, distinct from the acoustic archive.
 const rows=raw.map(([date,group,f,r,,sec,n,y])=>[date,keys.indexOf(f)+1,keys.indexOf(r)+1,+sec,+n,+y])
 assert.equal(rows.length,446)
 assert.equal(rows.filter(r=>r[5]===0).length,191)
 assert(rows.every(r=>r[3]>0&&r[4]>0&&r[5]>=0))
 const bin=([,,,t,n])=>[5,10,20].filter(v=>60*n/t>=v).length
 // Rates <5, 5–<10, 10–<20, >=20 inquiries/minute
 const fit=train=>{
  const stat=rows=>[rows.length, rows.filter(r=>r[5]>0).length]
  const [n,y]=stat(train),avg=y/n
  const bins=Array.from({length:4},(_,i)=>{
    const [m,h]=stat(train.filter(r=>bin(r)===i))
    return [m,h,(h+10*avg)/(m+10)]
  })
  return {avg,bins}
 }
 const people=unique(rows.map(r=>r[2])).sort((a,b)=>a-b)
 let losses=[]
 for(const id of people){
  const m=fit(rows.filter(r=>r[1]!==id&&r[2]!==id))
  const test=rows.filter(r=>r[2]===id)
  for(const r of test)losses.push([id,...[m.avg,m.bins[bin(r)][2]].map(p=>(p-Number(r[5]>0))**2)])
 }
 assert.equal(losses.length,rows.length)
 const metrics=[1,2].map(i=>mean(losses.map(r=>r[i])))
 const byYear=[2021,2022].map(year=>{
  const selected=rows.filter(r=>r[0].startsWith(String(year)))
  return [year,selected.length,selected.filter(r=>r[5]>0).length]
 })
 // For known roosting individuals, simulate forward in calendar time.
 const later=[]
 for(const row of rows){
  const earlier=rows.filter(x=>x[0]<row[0])
  const hist=earlier.filter(x=>x[2]===row[2])
  if(!hist.length)continue
  const p=mean(earlier.map(x=>Number(x[5]>0)))
  const personal=(hist.filter(x=>x[5]>0).length+3*p)/(hist.length+3)
  later.push([p,personal].map(q=>(q-Number(row[5]>0))**2))
 }
 const history=[later.length,...[0,1].map(i=>mean(later.map(row=>row[i])))]
 return {rows,metrics,history,byYear,individuals:people.length,...fit(rows)}
}
function egypt(text){
 let rows=text.trim().split(/\r?\n/).slice(1).map(l=>l.split(',').map(Number)).filter(r=>r[3]>0&&r[7]>0)
 assert.equal(rows.length,83042)
 rows=rows.filter(r=>r[2]>0)
 const people=unique(rows.map(r=>r[2]).filter(i=>i>0))
 function fit(data){
  // Each node holds counts for cower, fly away, stay, crawl away.
  const counter=()=>[0,0,0,0]
  const all=counter(),context=Array.from({length:13},counter),detail=context.map(()=>Array.from({length:4},counter))
  for(const r of data){for(const x of [all,context[r[3]],detail[r[3]][r[5]]])x[r[7]-1]++}
  const freq=(a,prior=null)=>a.map((n,i)=>(n+(prior?20*prior[i]:0))/(a.reduce((x,y)=>x+y,0)+(prior?20:0)))
  const p=freq(all),base=context.map(q=>freq(q,p)),cond=detail.map((v,k)=>v.map(q=>freq(q,base[k])))
  return {p,base,cond,context,detail}
 }
 let totals=[0,0,0],n=0
 for(const id of people){
  const test=rows.filter(r=>r[2]===id),files=new Set(test.map(r=>r[0]))
  const {p,base,cond}=fit(rows.filter(r=>r[2]!==id&&Math.abs(r[1])!==id&&!files.has(r[0])))
  for(const r of test){
   const y=Number(r[7]===2||r[7]===4)
   ;[p,base[r[3]],cond[r[3]][r[5]]].forEach((q,i)=>totals[i]+=(q[1]+q[3]-y)**2)
   n++
  }
 }
 return {...fit(rows),test:n,people:people.length,brier:totals.map(x=>x/n)}
}
function logistic(train){
 const x=train.map(({v})=>v),mu=x[0].map((_,j)=>mean(x.map(w=>w[j])))
 const sd=mu.map((m,j)=>Math.sqrt(mean(x.map(w=>(w[j]-m)**2)))||1)
 const rows=x.map(w=>[1,...w.map((f,i)=>(f-mu[i])/sd[i])]),b=[0,0,0,0]
 for(let s=0;s<350;s++){
  let grad=b.map((k,j)=>j===0?0:.02*k)
  for(let i=0;i<rows.length;i++){
    const w=rows[i],d=1/(1+Math.exp(-w.reduce((sum,k,j)=>sum+k*b[j],0)))-train[i].label
    for(let j=0;j<b.length;j++)grad[j]+=d*w[j]/rows.length
  }
  b.forEach((v,j)=>b[j]=v-.35*grad[j])
 }
 return {mu,sd,b}
}
function detection(waves,calls,features){
 const samples=[]
 calls.forEach(({bat,pulses},i)=>{
  const x=waves[i],peak=x.reduce((m,v)=>Math.max(m,Math.abs(v)),1)
  function measure(ms,label){
   const start=Math.round((100+ms)*400)-200,z=x.slice(start,start+400)
   const [band,p]=features(z,400000)
   const rms=Math.sqrt(mean(z.map(v=>v*v)))/peak
   samples.push({bat,label,v:[band,p,Math.log(Math.max(1e-5,rms))]})
  }
  for(const [j,[t,d]] of pulses.entries()){
   const end=pulses[j+1]?.[0]
   if(d>=1&&end-t-d>=2){measure(t+d/2,1);measure((t+d+end)/2,0)}
  }
 })
 const folds=[],matrix=[[0,0],[0,0]]
 for(const id of unique(samples.map(o=>o.bat))){
  const {mu,sd,b}=logistic(samples.filter(x=>x.bat!==id))
  const row=[id,0,0,0,0]
  for(const {v,label} of samples.filter(x=>x.bat===id)){
   const y=Number(v.reduce((s,f,i)=>s+b[i+1]*(f-mu[i])/sd[i],b[0])>=0)
   matrix[label][y]++
   row[1+2*label+y]++
  }
  folds.push(row)
 }
 return {matrix,folds,...logistic(samples)}
}
function timing(calls){
 const steps=c=>c.pulses.slice(1).map((p,i)=>p[0]-c.pulses[i][0])
 const median=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)]
 const errors=[]
 for(const c of calls){
  const base=median(calls.filter(x=>x.bat!==c.bat).flatMap(steps)),g=steps(c)
  for(let i=1;i<g.length;i++)
   errors.push([base,g[i-1],median(g.slice(0,i))].map(x=>Math.abs(x-g[i])))
 }
 assert.equal(errors.length,161)
 return errors[0].map((_,i)=>mean(errors.map(e=>e[i])))
}
export function extensions(roostCsv,egyCsv,calls,waves,features){
 return {roost:roost(roostCsv),egypt:egypt(egyCsv),detection:detection(waves,calls,features),timing:timing(calls)}
}
