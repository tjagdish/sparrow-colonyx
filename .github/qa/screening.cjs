// Live, anonymous QA only. No social posts, forms, analytics or purchases.
const {chromium,webkit,devices}=require('playwright-core');
const fs=require('node:fs');
const assert=require('node:assert/strict');
const engine=process.env.BROWSER;
const web=engine==='webkit';
const base='https://'+process.env.OWNER.toLowerCase()+'.github.io/'+process.env.PROJECT+'/';
fs.mkdirSync('screening',{recursive:true});
async function run(profile){
  const mobile=profile!=='desktop';
  const browser=await (web?webkit:chromium).launch(web?{}:{channel:'chrome',args:['--mute-audio']});
  const options=mobile?{...devices[web?'iPhone 15 Pro':'Pixel 7'],viewport:{width:profile==='small'?360:390,height:profile==='small'?760:844},deviceScaleFactor:1}:{viewport:{width:1440,height:900}};
  const context=await browser.newContext(options);
  const p=await context.newPage(),log=[],errors=[];
  const note=(...v)=>{console.log(profile,...v);log.push(v)};
  p.setDefaultTimeout(15000);
  p.on('pageerror',e=>errors.push(e.message));
  p.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});
  const shot=async n=>p.screenshot({path:'screening/'+profile+'-'+n+'.jpg',type:'jpeg',quality:86,animations:'disabled',timeout:15000});
  const check=async name=>{
    await p.evaluate(()=>document.fonts.ready);
    const measure=await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,document.title]);
    note(name,...measure);
    assert(measure[1]<=measure[0]+1,'Horizontal overflow on '+name);
  };
  async function part(name,fn){
    try {await fn()}catch(e){errors.push(name+' '+String(e).slice(0,300));await shot('issue-'+name).catch(()=>{})}
  }
  async function home(path=''){
    const res=await p.goto(base+path,{waitUntil:'domcontentloaded',timeout:35000});
    assert.equal(res.status(),200);
    await p.locator('body').waitFor();
    await p.evaluate(()=>document.fonts.ready);
  }
  async function playReel(id,direct=false){
    const card=p.locator('[data-item="'+id+'"]'),video=p.locator('#reel');
    const title=(await card.locator('h3').innerText()).trim();
    assert(title,'Missing reel title');
    const file=new URL(id+'.mp4',base).pathname;
    assert.equal(await card.evaluate(a=>new URL(a.href).pathname),file);
    if(!direct)await card.click();
    await p.locator('#preview[open] #reel').waitFor();
    assert.equal((await p.locator('#piece-title').innerText()).trim(),title);
    assert.equal(await p.locator('#download').evaluate(a=>new URL(a.href).pathname),file);
    // A seek updates currentTime immediately. Require decoded playback past
    // the requested position, then let the final fraction play to completion.
    async function playingFrom(position){
      await p.waitForFunction(start=>{
        const v=document.querySelector('#reel');
        if(v.error)throw new Error(v.error.message||'Media error '+v.error.code);
        return !v.paused&&!v.seeking&&v.readyState>=2&&v.currentTime>start+.2;
      },position);
    }
    if(direct){
      assert(await video.evaluate(v=>v.paused),'No autoplay on a shared link');
      const play=p.locator('#start-reel');
      if(mobile)await play.tap();else await play.click();
    }
    await playingFrom(0);
    const info=await video.evaluate(v=>({
      file:new URL(v.currentSrc).pathname,duration:v.duration,width:v.videoWidth,height:v.videoHeight
    }));
    note(direct?'direct reel':'reel',id,title,info);
    assert.equal(info.file,file);
    if(direct){
      await p.locator('#next-reel').click();
      await playingFrom(0);
      assert.equal(new URL(p.url()).hash,'#four-names');
      assert.equal(await video.evaluate(v=>new URL(v.currentSrc).pathname),new URL('four-names.mp4',base).pathname);
      await p.locator('#dismiss').click();
      await p.locator('#preview').waitFor({state:'hidden'});
      return;
    }
    assert.deepEqual([info.width,info.height],[1080,1920]);
    assert(info.duration>=14&&info.duration<=22,'Unexpected duration '+info.duration);
    for(const selector of ['#reel','#dismiss']){
      const box=await p.locator(selector).boundingBox();
      const {width,height}=options.viewport;
      assert(box&&box.x>=-1&&box.y>=-1&&box.x+box.width<=width+1&&box.y+box.height<=height+1,
        selector+' outside viewport '+JSON.stringify(box));
    }
    await video.evaluate(v=>{v.currentTime=v.duration/2});
    await playingFrom(info.duration/2);
    await shot('reel-'+id);
    assert(await video.evaluate(v=>{v.pause();return v.paused&&!v.ended}),'Cannot pause at midpoint');
    await video.evaluate(v=>{v.currentTime=v.duration-1;return v.play()});
    await playingFrom(info.duration-1);
    await p.waitForFunction(()=>document.querySelector('#reel').ended);
    await p.locator('#dismiss').click();
    await p.waitForFunction(()=>{
      const v=document.querySelector('#reel');
      return !document.querySelector('#preview').open&&v.paused&&!v.hasAttribute('src');
    });
    note('reel complete',id,'played, sought, paused, ended and released');
  }
  try{
    await part('home',async()=>{
      await home(); await p.locator('#start').waitFor();
      await p.waitForTimeout(1400);await shot('home');await check('home');
      const r=await p.locator('#start').boundingBox();assert(r.y+r.height<=options.viewport.height,'Play is below fold');
      assert.equal(await p.locator('meta[property="og:image"]').getAttribute('content'),base+'media/dawn.jpg');
      if(mobile)await p.locator('#menu').click();
      await p.locator('#links [href="#book"]').click();
      await p.waitForFunction(()=>Math.abs(document.querySelector('#book').getBoundingClientRect().top-document.querySelector('#mast').offsetHeight)<3);
      await shot('book');
      await p.locator('#mast [data-get]').click();
      await p.locator('#retail[open]').waitFor();await p.waitForTimeout(400);await shot('stores');
      await p.locator('#retail [data-close]').first().click();
    });
    if(profile!=='small'){
      await part('tours',async()=>{
        await p.locator('[data-room=tower]').click();
        await p.waitForFunction(()=>document.querySelectorAll('#panorama[open] #cube img').length===6);
        const checkFacing=async()=>{
          const front=p.locator('#cube img[src$="/pz.webp"]'),back=p.locator('#cube img[src$="/nz.webp"]');
          assert(await front.isVisible(),'Front face is missing');
          assert(await back.isHidden(),'Rear face intersects the opening view');
        };
        await p.waitForTimeout(500);await shot('tower');await checkFacing();
        await p.locator('#zoom-in').click();await p.locator('[data-scene=dome]').click();
        await p.waitForFunction(()=>document.querySelectorAll('#cube img[src*="dome/"]').length===6);
        await p.waitForTimeout(500);await shot('dome');await checkFacing();
        await p.locator('#places button').last().click();await p.waitForTimeout(950);await shot('notebook');
        await p.locator('#reset').click();await p.waitForTimeout(950);
        const center=await p.locator('#view').boundingBox();
        await p.mouse.move(center.width*.8,center.height/2);await p.mouse.down();
        await p.mouse.move(center.width*.12,center.height/2,{steps:8});await p.mouse.up();
        await p.waitForTimeout(200);await shot('pan');note('tours','both loaded, zoomed, selected and panned');
        await p.locator('#panorama [data-close]').click();
      });
      await part('film',async()=>{
        await home();
        await p.locator('#start').click();
        await p.waitForFunction(()=>document.querySelector('#feature').currentTime>.6,null,{timeout:40000});
        const status=()=>p.locator('#feature').evaluate(v=>[v.currentTime,v.duration,v.videoWidth,v.videoHeight,v.error?.message||'',v.currentSrc.slice(0,7)]);
        note('playing',...await status());
        await p.locator('#feature').evaluate(v=>v.currentTime=38.25);
        await p.waitForFunction(()=>{const v=document.querySelector('#feature');return v.currentTime>38.86&&!v.seeking&&v.readyState>=2},null,{timeout:40000});
        await shot('film'); note('seek',...await status());
        await p.keyboard.press('Escape');
      });
    }
    if(profile==='phone')await part('backup',async()=>{
      let release;
      const held=new Promise(resolve=>release=resolve);
      const pattern='**/stream/master.m3u8';
      const stall=async route=>{await held;await route.abort().catch(()=>{})};
      await p.route(pattern,stall);
      try{
        await home();await p.locator('#start').click();
        await p.waitForFunction(()=>{
          const v=document.querySelector('#feature');
          return v.currentSrc.endsWith('/stream/mobile.mp4')&&v.currentTime>.6;
        },null,{timeout:30000});
        note('backup','MP4 played with streaming playlist held');
        await p.keyboard.press('Escape');
      }finally{release();await p.unroute(pattern,stall)}
    });
    await part('gallery',async()=>{
      await home('social.html#strategy');await p.locator('#strategy').waitFor();
      await p.waitForTimeout(400); await shot('strategy');await check('strategy');
      for(const tab of ['calendar','measure','posts']){
        await p.locator('[data-tab='+tab+']').click();
        await p.locator('[data-page='+tab+']').waitFor();
        await p.waitForTimeout(350); await shot(tab);await check(tab);
      }
      await p.locator('[data-filter=Reels]').click();
      await p.locator('[data-kind=Reels]').first().evaluate(el=>el.scrollIntoView({block:'start',behavior:'instant'}));
      await shot('gallery');
      for(const id of ['four-names','inside-job','silence','one-way']){
        await part('reel-'+id,()=>playReel(id));
        // Keep a broken player from hiding every subsequent result.
        if(await p.locator('#preview[open]').count())await p.keyboard.press('Escape');
      }
      await p.locator('[data-filter=All]').click();
      await p.locator('[data-item=orbit]').click();await p.locator('dialog[open]').first().waitFor();await p.waitForTimeout(500);await shot('album');
    });
    for(const name of ['guide','press'])await part(name,async()=>{
      await home(name+'.html');await check(name);await p.waitForTimeout(350);await shot(name);
    });
    if(profile!=='small')await part('direct-reel',async()=>{
      // Navigate from a different document so the initial hash is tested.
      await home('social.html#one-way');
      await playReel('one-way',true);
    });
  }finally{
    note('errors',errors);
    fs.writeFileSync('screening/'+profile+'.json',JSON.stringify(log,null,2));
    await browser.close();
  }
  return errors;
}
(async()=>{
  for(const profile of web?['phone']:['desktop','phone','small']){
    const errors=await run(profile);if(errors.length)process.exitCode=1;
  }
})().catch(e=>{console.error(e);process.exitCode=1});
