// Language and links for the research site. No analytics or microphone access.
'use strict'
const I18N=(()=>{
 const url=new URL(location.href)
 const he=url.searchParams.get('lang')==='he'
 const button=document.getElementById('language')
 button.onclick=()=>{
  const next=new URL(location.href)
  next.searchParams.set('lang',he?'en':'he')
  location.assign(next.href)
 }
 if(he){
  document.documentElement.lang='he'
  document.documentElement.dir='rtl'
  button.textContent='English'
  button.lang='en'
  document.querySelectorAll('[data-he]').forEach(el=>{el.textContent=el.dataset.he})
  document.querySelector('nav').setAttribute('aria-label','מחקר')
  document.querySelector('.brand').setAttribute('aria-label','דף הבית של BatChat')
  document.querySelector('.code').setAttribute('aria-label','קוד המקור ב־GitHub')
  document.querySelector('.v34-photo').setAttribute('aria-label','איור של שני עטלפי פירות במערה')
 }
 // Keep previously shared research links useful after retiring the lab interface.
 function followStudyLink(){
  const key=location.hash.slice(1)
  if(!key||document.getElementById(key))return
  if(key==='classify')location.replace(document.getElementById('review-link').href)
  else if(/^(v34|four-way|results|benchmark|group16)$/.test(key))
   location.replace(document.getElementById('v46-research').href)
  else if(/^(?:v|transfer|circuit|memory|inside|compare)(?:3[4-9]|4[0-3])(?:-cinema)?$/.test(key)){
   const version=key.match(/\d+/)[0]
   location.replace('https://github.com/yonidavidson/batchat/tree/main/data/v'+version)
  }
 }
 if(location.protocol!=='file:'){
  window.addEventListener('hashchange',followStudyLink)
  followStudyLink()
 }
 return {he}
})()
