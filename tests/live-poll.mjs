// Read-only availability check. Never submit a real or simulated vote.
import assert from 'node:assert/strict'
const url='https://batchat-field-lab.yonidavidson.chatgpt.site/score'
const origin='https://yonidavidson.github.io'
for (const method of ['GET','OPTIONS']){
 const headers=method==='GET'?{origin}:{origin,'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'content-type'}
 const res=await fetch(url,{method,headers,signal:AbortSignal.timeout(12000)})
 console.log(method,res.status,res.headers.get('access-control-allow-origin'),res.headers.get('content-type'))
 assert.ok(res.ok)
 assert.equal(res.headers.get('access-control-allow-origin'),origin)
 if(method==='OPTIONS'){
  assert.match(res.headers.get('access-control-allow-methods'),/POST/i)
  assert.match(res.headers.get('access-control-allow-headers'),/content-type/i)
 }else{
  const data=await res.json()
  assert.ok(data.minimum===10||data.sessions>=10)
 }
}
