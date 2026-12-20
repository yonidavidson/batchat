// One aggregate per possible score. No per-participant records or logging.
const origin = "https://yonidavidson.github.io"
export default {
 async fetch(request, env) {
  const headers={"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Headers":"Content-Type",
   "Access-Control-Allow-Methods":"POST, GET, OPTIONS","Cache-Control":"no-store",
   "X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer"}
  const respond=(obj,status=200)=>Response.json(obj,{status,headers})
  const u=new URL(request.url)
  if(u.pathname==="/"&&request.method==="GET")return new Response("BatChat • Listening test\n\nOptional contributions are stored only as totals for each score out of five. No audio, account details or individual entries are stored by the app. Hosting services may keep routine request logs. No research inference is supported.\n\nhttps://yonidavidson.github.io/batchat/#compare",{headers})
  if(u.pathname!=="/score"||u.search)return respond({error:"Path"},404)
  if(request.method==="OPTIONS")return new Response(null,{status:204,headers})
  if(request.method==="POST"){
   if(request.headers.get("Origin")!==origin)return respond({error:"Origin"},403)
   const length=Number(request.headers.get("Content-Length"))
   if(length<1||length>100||!request.headers.get("content-type")?.startsWith("application/json"))return respond({error:"Format"},400)
   let body
   try{body=await request.json()}catch{return respond({error:"Format"},400)}
   if(!body||body.consent!==true||Object.keys(body).length!==2||!Number.isInteger(body.correct)||body.correct<0||body.correct>5)return respond({error:"Score or consent"},400)
   await env.DB.prepare("INSERT INTO trials(correct,sessions) VALUES (?,1) ON CONFLICT(correct) DO UPDATE SET sessions=sessions+1").bind(body.correct).run()
   return respond({added:true})
  }
  if(request.method!=="GET")return respond({error:"Method"},405)
  const {n,sum}=await env.DB.prepare("SELECT COALESCE(SUM(sessions),0) n,COALESCE(SUM(sessions*correct),0) AS sum FROM trials").first()
  return respond(n>=10?{sessions:n,correct:sum}:{sessions:null,minimum:10})
 }
}
