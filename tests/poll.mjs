import {DatabaseSync} from 'node:sqlite'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import worker from '../community/worker.mjs'
const db=new DatabaseSync(':memory:')
db.exec(readFileSync('community/0000_trials.sql','utf8'))
const env={DB:{prepare(sql){const q=db.prepare(sql);return {bind(n){return{run:()=>q.run(n)}},first:()=>q.get()}}}}
const call=(data,origin='https://yonidavidson.github.io')=>{
 const body=JSON.stringify(data)
 return worker.fetch(new Request('https://local.test/score',data?{method:'POST',headers:{origin,'content-type':'application/json','content-length':String(body.length)},body}:{}),env)
}
assert.equal((await call({correct:1,consent:false})).status,400)
assert.equal((await call({correct:5,consent:true,email:'x'})).status,400)
assert.equal((await call({correct:5,consent:true},'https://elsewhere.test')).status,403)
assert.equal((await call({correct:-1,consent:true})).status,400)
for(let i=0;i<10;i++){
 assert.equal((await (await call()).json()).sessions,null)
 assert.equal((await call({correct:i%5,consent:true})).status,200)
}
assert.deepEqual(await (await call()).json(),{sessions:10,correct:20})
console.log("Consent, totals and minimum threshold verified")
