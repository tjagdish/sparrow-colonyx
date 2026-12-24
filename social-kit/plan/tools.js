;(function(){
 const all=s=>[...document.querySelectorAll(s)]
 const {posts,weeks}=campaign
 const $=id=>document.getElementById(id)
 const pages=all('[data-page]')
 function view(){
   const picked=pages.find(p=>p.dataset.page===location.hash.slice(1))||pages[0]
   for (const p of pages)p.hidden=p!==picked
   for (const a of all('[data-tab]')){
     if(a.dataset.tab===picked.dataset.page)a.setAttribute('aria-current','page')
     else a.removeAttribute('aria-current')
   }
   document.title=document.querySelector('a[aria-current="page"]').textContent+' | Social media | Sparrow by Dan English'
   window.scrollTo({top:0,behavior:'instant'})
 }
 addEventListener('hashchange',view)
 for(const a of all('[data-tab]'))a.addEventListener('click',()=>{if(location.hash===a.hash)view()})
 view()
 for (const b of all('[data-filter]'))b.onclick=()=>{
   for(const peer of all('[data-filter]'))peer.setAttribute('aria-pressed',String(b===peer))
   for(const p of all('[data-kind]'))p.hidden=b.dataset.filter!=='All'&&p.dataset.kind!==b.dataset.filter
   for(const s of all('.shelf'))s.hidden=!s.querySelector('[data-kind]:not([hidden])')
 }
 for(const b of all('[data-url],[data-draft]')){
  let timer
  const label=b.textContent
  b.onclick=async()=>{
    const val=b.dataset.url||$(b.dataset.draft).textContent
    try{
     try{await navigator.clipboard.writeText(val)}
     catch{
       const t=document.createElement('textarea')
       t.value=val;t.style.cssText='position:fixed;top:0;left:0;opacity:0'
       b.parentElement.append(t);t.select();const done=document.execCommand('copy');t.remove();b.focus({preventScroll:true})
       if(!done)throw Error()
     }
     b.textContent='Copied'
    }catch{b.textContent='Select and copy'; if(b.dataset.url)$('feedback').textContent=val}
    clearTimeout(timer);timer=setTimeout(()=>{b.textContent=label},2400)
  }
 }
 function save(name,data){
  const csv=Array.isArray(data)
  const content=csv?'\ufeff'+data.map(row=>row.map(e=>'"'+String(e??'').replaceAll('"','""')+'"').join(',')).join('\r\n'):data
  const url=URL.createObjectURL(new Blob([content],{type:csv?'text/csv;charset=utf-8':'text/plain;charset=utf-8'}))
  const a=document.createElement('a');a.href=url;a.download='Sparrow-'+name+(csv?'.csv':'.txt')
  document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)
 }
 const plan=[]
 weeks.forEach(([title,note,ids],idx)=>{
  const days=idx===0?[[ids[0],'Tuesday'],['poll','Wednesday'],[ids[1],'Thursday'],['sample','Thursday'],[ids[2],'Sunday']]:ids.map((id,j)=>[id,['Tuesday','Thursday','Sunday'][j]])
  for (const [id,day] of days){
   const p=posts[id];plan.push([idx+1,day,p.title,p.format,p.href,p.story?'Instagram Stories':p.wide?'Facebook':'Facebook or Instagram',p.why,p.captions.Facebook||p.captions['Sticker text'],p.captions.Instagram||p.captions['Follow-up'],p.captions.TikTok||'',note])
  }
 })
 for (const b of all('[data-sheet]'))b.onclick=()=>{
  if(b.dataset.sheet==='calendar')save('Calendar',[['Week','Day','Post','Format','File','Suggested placement','Purpose','Facebook or sticker','Instagram or follow-up','TikTok','Weekly check'],...plan])
  if(b.dataset.sheet==='results')save('Results',[['Week','Post','Date','Platform','Edition','Link ID','Reach','Store clicks','Attributed orders','Reporting through','Actual royalty per order','Spend','Currency','Shares','Club inquiries','What to test next'],...plan.map(r=>[r[0],r[2],...Array(14).fill('')])])
  if(b.dataset.sheet==='copy')save('Captions',Object.values(posts).map(p=>[p.title,p.href,p.why,...Object.entries(p.captions).map(([name,copy])=>name+'\n'+copy),...p.slides.map(([file,name,alt])=>file+'\n'+alt)].join('\n\n')).join('\n\n________________\n\n'))
 }
 const form=$('numbers')
 const fields=all('#numbers input')
 const names=['Four names','Inside job']
 const pct=r=>r==null?'No rate yet':(100*r).toLocaleString('en-US',{maximumFractionDigits:2})+'%'
 function compare(){
   const rows=names.map((name,i)=>{
    const raw=fields.slice(i*3,i*3+3)
    const [reach,clicks,orders]=raw.map(input=>input.value!==''&&input.validity.valid&&Number.isSafeInteger(input.valueAsNumber)?input.valueAsNumber:null)
    const click=reach&&clicks!=null?clicks/reach:null
    const sale=clicks&&orders!=null?orders/clicks:null
    const invalid=raw.some(input=>!input.validity.valid||input.value!==''&&!Number.isSafeInteger(input.valueAsNumber))||(reach===0&&clicks>0)||(clicks===0&&orders>0)
    $('rates-'+i).textContent=invalid?'Check these counts. Use whole numbers from the same period.':('Clicks per reach · '+pct(click)+'\nOrders per click · '+pct(sale))
    return {name,reach,clicks,orders,click,sale,invalid}
   })
   let tip='Enter your figures to compare the posts.'
   if(rows.some(r=>r.invalid))tip='Fix the highlighted counts before comparing.'
   else if(rows.every(r=>r.sale!=null)){
     const [a,b]=rows
     tip=(a.sale===b.sale?'Both posts have the same orders per click.':(a.sale>b.sale?a:b).name+' had more orders per click.')+' Check total orders too. Repeat the test before increasing spend.'
   }else if(rows.every(r=>r.click!=null))tip='Compare store clicks per person reached. Wait for attributable orders before judging sales.'
   else if(rows.some(r=>r.reach!==null||r.clicks!==null||r.orders!==null))tip='Enter comparable counts for both posts. A rate needs a nonzero denominator.'
   $('explain').textContent=tip
   return rows
 }
 form.oninput=compare;form.onsubmit=e=>e.preventDefault();form.onreset=()=>setTimeout(compare,0)
 $('save-test').onclick=()=>{
   const result=compare()
   if(result.some(r=>r.invalid))return
   if(result.every(r=>r.reach==null&&r.clicks==null&&r.orders==null)){$('explain').textContent='Enter at least one result to save your comparison.';return}
   save('Comparison',[['Post','Reach','Store clicks','Attributed orders','Clicks per reach','Orders per click'],...result.map(r=>[r.name,r.reach,r.clicks,r.orders,r.click==null?'':pct(r.click),r.sale==null?'':pct(r.sale)])])
 }
 compare()
})()
