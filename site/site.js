'use strict';
const $=s=>document.querySelector(s), screenArea=$('#screen'),cinema=$('#cinema'),v=$('#feature'),seek=$('#seek'),bar=$('#bar');
let idle,started=false,dragging=false;
const time=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
function displayButton(sel,label,icon){
  const el=$(sel);el.setAttribute('aria-label',label);el.querySelector('use').setAttribute('href','#'+icon);
}
function alertText(msg){$('#alert span').textContent=msg;$('#alert').hidden=!msg}
let hadHiddenControls=false;
function restore(){
  clearTimeout(idle);screenArea.classList.remove('clean');
  if(!v.paused&&!dragging&&started) idle=setTimeout(()=>{if(!v.paused&&!dragging&&!screenArea.querySelector('select:focus-visible'))screenArea.classList.add('clean')},2100);
}
function progress(){
  let d=Number.isFinite(v.duration)?Math.round(v.duration*24)/24:96;
  seek.max=d;if(!dragging)seek.value=v.currentTime;
  seek.style.setProperty('--at',(100*seek.value/d)+'%');
  seek.setAttribute('aria-valuetext',time(+seek.value)+' of '+time(d));
  $('#clock').textContent=time(+seek.value);$('#length').textContent=time(d);
}

const all=s=>[...document.querySelectorAll(s)];
const menu=$('#menu'),mast=$('#mast'),links=all('#links a[href^="#"]');
const sections=links.map(a=>$(a.hash));
function showMenu(open){
 document.body.classList.toggle('navopen',open);
 menu.setAttribute('aria-expanded',open);menu.setAttribute('aria-label',open?'Close menu':'Open menu');
 for(const x of all('main,footer'))x.inert=open;
}
menu.onclick=()=>showMenu(!document.body.classList.contains('navopen'));
mast.addEventListener('click',e=>{if(!e.target.closest('#menu'))showMenu(false)});
const more=$('#more'), libraryMenu=$('.library-menu');
function menuOpen(open){ more.setAttribute('aria-expanded',String(open)); }
more.onclick=()=>menuOpen(more.getAttribute('aria-expanded')!=='true');
document.addEventListener('click',e=>{if(!e.target.closest('#more'))menuOpen(false)});
document.addEventListener('focusin',e=>{if(!libraryMenu.contains(e.target))menuOpen(false)});
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&more.getAttribute('aria-expanded')==='true'){
  menuOpen(false);more.focus();e.preventDefault();
 }
});
window.addEventListener('pageshow',()=>{menuOpen(false);showMenu(false)});
function mark(){
 mast.classList.toggle('solid',scrollY>32);
 let i=sections.findLastIndex(section=>section.getBoundingClientRect().top<=innerHeight*.36);
 links.forEach((el,n)=>{if(i===n)el.setAttribute('aria-current','location');else el.removeAttribute('aria-current')})
}
addEventListener('scroll',mark,{passive:true});mark();
addEventListener('resize',()=>{if(innerWidth>960)showMenu(false);else menuOpen(false);mark()});
for(const el of all('[data-close]'))el.onclick=()=>el.closest('dialog').close();
const retail=$('#retail'), paperback=$('#paperback'), kindle=$('#kindle'), ebook=$('#ebook');
function buy(sample){
 $('#retailtitle').textContent=sample?'Read a sample':'Get the book';
 kindle.querySelector('small').textContent=sample?'Choose “Read sample” or look inside the cover.':'Digital edition';
 ebook.querySelector('small').textContent=sample?'Open in the Books app and choose “Sample”.':'Digital edition';
 paperback.hidden=sample&&matchMedia('(pointer:coarse), (max-width: 760px)').matches;
 paperback.querySelector('small').textContent=sample?'Choose “Read sample” below the paperback cover.':'Paperback';
 $('#isbn').hidden=sample;
 retail.insertBefore(sample?kindle:paperback,$('#retailtitle').nextSibling);
 retail.showModal();
}
retail.addEventListener('click',e=>{
 if(e.target===retail){
  const r=retail.getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)retail.close();
 }
});
for(const el of all('[data-get]'))el.onclick=()=>buy(false);
$('[data-sample]').onclick=()=>buy(true);
function bookLink(){
 if(!['#sample','#buy'].includes(location.hash)||document.querySelector('dialog[open]'))return;
 buy(location.hash==='#sample');
}
retail.addEventListener('close',()=>{
 if(location.hash==='#sample'||location.hash==='#buy')history.replaceState(null,'',location.pathname+location.search);
});
window.addEventListener('hashchange',bookLink);
bookLink();
$('#copyisbn').onclick=async()=>{
 const msg=$('#copyisbn b');
 try{await navigator.clipboard.writeText('9798164662578');msg.textContent='Copied'}
 catch{
  const s=getSelection(),r=document.createRange();r.selectNodeContents($('#copyisbn span'));s.removeAllRanges();s.addRange(r);msg.textContent='Selected';
 }
 setTimeout(()=>msg.textContent='Copy',2400);
};

// All imagery comes from the film. The six accounts stay at the start of the story.
const people=[
 ['Cam','Cam Armstrong','Governor of Sparrow','wide','The compound in the desert at sunset','Cam knows the guards by name and holds the door for them. At sunset he climbs the watchtower to remember how much his wife, Sandrea, loved this hour. Now he has to decide which of his neighbors he can trust with two thousand lives.'],
 ['Renee','Renee Fields','Director of Food Industries','clover','A clover plant in a growing dome','Renee learned to grow food on her grandparents’ farm in Nebraska. Now she teaches her boys how to pick a tomato without hurting the stem. For the voyage she has to choose which pieces of that farm can fit inside a ship.'],
 ['David','David Webb','Network engineer','stone','The Webb family’s four names scratched into a stone','David looks after the firewall that keeps Sparrow cut off from the outside world. His wife, Janet, needs to reach her sick brother. David knows exactly how to get a call through. He also knows why it’s forbidden.'],
 ['Mark','Lt. Mark Rizzo','Security officer','convoy','The bus convoy on a desert highway','Off duty, Mark runs whitewater rapids in the simulator. On duty, he has to get a convoy of school buses across the desert. There’s a wall of dust coming, and he can’t see who’s waiting on the other side.'],
 ['Sophie','Sophie Wang','IT intern','ny','Flooded lower Manhattan at dawn','Sophie is seventeen. Her parents chose Sparrow three years ago. Home is still New York, where her best friend knows her as Socks. What if staying on a dying planet makes more sense to her than leaving it?'],
 ['Celeste','Dr. Celeste Patterson','Astrophysicist','earth','The colony ship in orbit above Earth','Celeste loves the Andromeda Galaxy and the sound of whales singing. She calls herself the trip planner. Her job is to choose a planet where people can live, knowing that nobody gets to visit first.']
];
const rail=$('#names'),portraits=$('#portraits'),phone=matchMedia('(max-width:740px)');
let person=0;
people.forEach(([short,name,role,frame,alt,bio],i)=>{
 const t=document.createElement('button');t.id='voice'+i;t.setAttribute('role','tab');t.setAttribute('aria-label',name);t.setAttribute('aria-controls','story'+i);
 const a=document.createElement('span');a.className='long';a.textContent=name;
 const b=document.createElement('span');b.className='compact';b.textContent=short;
 t.append(a,b);t.onclick=()=>narrator(i,true);rail.append(t);
 const p=document.createElement('article');p.id='story'+i;p.setAttribute('role','tabpanel');p.setAttribute('aria-labelledby',t.id);p.tabIndex=0;p.hidden=true;
 const image=new Image();image.loading='lazy';image.src='media/'+frame+'.webp';image.alt=alt;image.draggable=false;
 const label=document.createElement('p');label.className='job';label.textContent=role;
 const heading=document.createElement('h3');heading.textContent=name;
 const text=document.createElement('p');text.textContent=bio;
 p.append(image,heading,label,text);portraits.append(p);
});
function narrator(i,focus=false){
 person=(i+people.length)%people.length;
 [...rail.children].forEach((btn,k)=>{
  btn.setAttribute('aria-selected',k===person);btn.tabIndex=k===person?0:-1;portraits.children[k].hidden=k!==person;
 });
 const active=rail.children[person];
 if(focus)active.focus({preventScroll:true});
 if(phone.matches)rail.scrollTo({left:active.offsetLeft-rail.offsetLeft-(rail.clientWidth-active.offsetWidth)/2,behavior:'instant'});
}
function orient(){rail.setAttribute('aria-orientation',phone.matches?'horizontal':'vertical');narrator(person)}
phone.addEventListener('change',orient);orient();
rail.onkeydown=e=>{
 const next={ArrowLeft:person-1,ArrowUp:person-1,ArrowRight:person+1,ArrowDown:person+1,Home:0,End:5}[e.key];
 if(next!==undefined){e.preventDefault();narrator(next,true)}
};
let touched;
portraits.addEventListener('touchstart',e=>{touched=e.touches[0]},{passive:true});
portraits.addEventListener('touchend',e=>{
 if(!touched)return;
 const dx=e.changedTouches[0].clientX-touched.clientX;
 if(Math.abs(dx)>55&&Math.abs(e.changedTouches[0].clientY-touched.clientY)<35)narrator(person-Math.sign(dx));
 touched=null;
},{passive:true});

// Reuse the original cube faces. CSS perspective also works directly off disk.
const pano=$('#panorama'),cube=$('#cube'),view=$('#view');
const scenes={
 tower:[
  ['Lookout',-4,-5,1,'Cam comes up here at sunset, fifty feet above the main building.'],
  ['The road',-9.4,-3.3,2.3,'Beyond two perimeter fences, the road cuts straight across the desert.'],
  ['Mesas',-10.5,1.5,3.45,'Cam can still make out the mesas through the haze.']
 ],
 dome:[
  ['The beds',-4,-9,1,'The growing trays change places so the plants can share the sun.'],
  ['Clover',-15,-22.45,2.05,'A university friend gave Renee the seed for the clover on her desk.'],
  ['Notebook',-32,-34.75,2.1,'A seed can travel a long way in the lining of a notebook.']
 ]
};
let yaw=0,pitch=0,zoom=1,scene='tower',origin,moveToken=0,loadToken=0,focal=500;
const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
// Clip before projection. Some WebKit compositors paint the opposite
// wall over the scene when a transformed image crosses the camera plane.
// At the widest field of view the nearest visible point is over 260px
// deep. A 96px near plane is safely outside every visible part of a wall.
function trimFace(img,orientation){
 const side=1025,half=side/2;
 const m=orientation.multiply(img.faceMatrix);
 const depth=([x,y])=>512*m.m33-(x-half)*m.m13-(y-half)*m.m23-96;
 const corners=[[0,0],[side,0],[side,side],[0,side]];
 const points=[];
 for(let i=0;i<4;i++){
  const a=corners[i],b=corners[(i+1)%4],da=depth(a),db=depth(b);
  if(da>=0)points.push(a);
  if((da>=0)!==(db>=0)){
   const t=da/(da-db);
   points.push([a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])]);
  }
 }
 const visible=points.length>=3;
 if(img.hidden===visible)img.hidden=!visible;
 img.style.clipPath=visible&&points.some(p=>!corners.includes(p))?
  'polygon('+points.map(([x,y])=>x.toFixed(2)+'px '+y.toFixed(2)+'px').join(',')+')':'';
}
function draw(){
 pitch=clamp(pitch,-85,85);
 focal=Math.max(view.clientWidth*.43,view.clientHeight*.68)*zoom;
 // Project each face in one transform. WebKit can flatten a nested cube
 // whose origin sits on the eye plane, obscuring the scene with its rear wall.
 const camera='translate(-50%,-50%) perspective('+focal+'px) translateZ('+focal+'px) rotateX('+pitch+'deg) rotateY('+yaw+'deg) ';
 const orientation=new DOMMatrix().rotate(pitch,0,0).rotate(0,yaw,0);
 for(const face of cube.children){
  trimFace(face,orientation);
  face.style.transform=camera+face.dataset.rotation+' translateZ(-512px)';
 }
}
function aim(num,instant=false){
 const [,bearing,x,z,copy]=scenes[scene][num];
 const y=scene==='tower'&&num===0&&view.clientHeight>view.clientWidth*1.35?-15:bearing;
 $('#viewnote').textContent=copy;
 all('#places button').forEach((el,n)=>el.setAttribute('aria-pressed',n===num));
 const start=performance.now(),sy=yaw,sx=pitch,sz=zoom,token=++moveToken;
 const dif=((y-sy)%360+540)%360-180;
 const step=now=>{
  if(token!==moveToken)return;
  let t=instant||matchMedia('(prefers-reduced-motion:reduce)').matches?1:clamp((now-start)/825,0,1);
  t=t*t*(3-2*t);yaw=sy+t*dif;pitch=sx+t*(x-sx);zoom=sz+t*(z-sz);
  draw();if(t<1)requestAnimationFrame(step);
 };
 step(start);
}
async function room(name){
 const token=++loadToken;scene=name;
 if(!pano.open)pano.showModal();
 all('[data-scene]').forEach(el=>el.setAttribute('aria-pressed',el.dataset.scene===scene));
 $('#places').replaceChildren(...scenes[scene].map(([title],i)=>{
  let el=document.createElement('button');el.textContent=title;el.onclick=()=>aim(i);return el;
 }));
 cube.replaceChildren();view.focus({preventScroll:true});aim(0,true);
 $('#viewhint').textContent='Loading view…';
 const transforms={pz:'rotateY(0deg)',px:'rotateY(-90deg)',nx:'rotateY(90deg)',nz:'rotateY(180deg)',py:'rotateX(-90deg)',ny:'rotateX(90deg)'};
 const faces=Object.entries(transforms).map(([face,rotation])=>{
  const img=new Image();img.alt='';img.draggable=false;
  img.dataset.rotation=rotation;img.faceMatrix=new DOMMatrix(rotation);
  img.src='media/'+name+'/'+(Math.min(screen.width,screen.height)<700?'half':'hi')+'/'+face+'.webp';
  return img;
 });
 try{await Promise.all(faces.map(img=>img.decode()))}
 catch{if(token===loadToken)$('#viewhint').textContent='Couldn’t load the view. Choose a location to retry.';return}
 if(token!==loadToken)return;
 cube.replaceChildren(...faces);draw();
 $('#viewhint').textContent=matchMedia('(pointer:coarse)').matches?'Swipe to look around':'Drag or use arrow keys to look around';
}
pano.onclose=()=>{moveToken++;loadToken++;origin=null;cube.replaceChildren()};
all('[data-room],[data-scene]').forEach(el=>el.onclick=()=>room(el.dataset.room||el.dataset.scene));
function manual(){moveToken++;all('#places button').forEach(b=>b.setAttribute('aria-pressed',false))}
view.onpointerdown=e=>{manual();view.setPointerCapture(e.pointerId);origin={id:e.pointerId,x:e.clientX,y:e.clientY,yaw,pitch}};
view.onpointermove=e=>{
 if(!origin||e.pointerId!==origin.id)return;
 yaw=origin.yaw-(e.clientX-origin.x)*57.296/focal;
 pitch=origin.pitch+(e.clientY-origin.y)*57.296/focal;draw();
};
view.onlostpointercapture=()=>{origin=null};
function magnify(delta){manual();zoom=clamp(zoom+delta,.85,4);draw()}
view.addEventListener('wheel',e=>{e.preventDefault();magnify(-Math.sign(e.deltaY)*.13)},{passive:false});
$('#zoom-in').onclick=()=>magnify(.42);$('#less').onclick=()=>magnify(-.42);$('#reset').onclick=()=>aim(0);
pano.onkeydown=e=>{
 if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','+','=','-','Home'].includes(e.key))return;
 e.preventDefault();manual();
 if(e.key==='Home')return aim(0);
 if(e.key==='+'||e.key==='=')return magnify(.42);if(e.key==='-')return magnify(-.42);
 if(e.key==='ArrowLeft')yaw-=6/zoom;if(e.key==='ArrowRight')yaw+=6/zoom;
 if(e.key==='ArrowDown')pitch-=6/zoom;if(e.key==='ArrowUp')pitch+=6/zoom;draw();
};
addEventListener('resize',()=>{if(pano.open)draw()});


// No video request, sound, storage or tracking until a visitor presses Play.
if(new URLSearchParams(location.search).get('muted')==='1')v.muted=true;
const quality=$('#quality'),streamed=!!v.dataset.stream;
let player=null,prevSource='',loading,startup,failed=false;
const nativeHLS=!!v.canPlayType('application/vnd.apple.mpegurl') && (/Apple/.test(navigator.vendor)||!window.Hls||!Hls.isSupported());
const hlsJS=()=>window.Hls&&Hls.isSupported();
const canStream=streamed&&(nativeHLS||hlsJS());
quality.hidden=!canStream;
if(streamed&&!canStream)$('#spec').firstChild.textContent='HD ';
function play(){
 if(!cinema.open)return;
 alertText('');
 clearTimeout(loading);
 loading=setTimeout(()=>{if(cinema.open&&v.readyState<3)alertText('Loading trailer…')},1200);
 // A manifest request can hang without generating a fatal player error.
 // Retain the current cue and retry once with the progressive MP4.
 clearTimeout(startup);
 if(canStream&&!failed)startup=setTimeout(()=>{
  if(cinema.open&&!failed&&!v.paused&&v.readyState<3)fallback();
 },8000);
 const p=v.play();
 if(p)p.catch(e=>{
  if(e.name==='AbortError'||!cinema.open)return;
  clearTimeout(loading);clearTimeout(startup);
  if(e.name==='NotAllowedError')alertText('Press play to start the film.');
  else if(streamed&&!failed)fallback();
  else alertText('The film couldn’t load. Close the trailer and try again.');
 });
}
function fallback(){
 if(failed||!cinema.open)return;
 failed=true;quality.hidden=true;
 if(player){player.destroy();player=null}
 source('hd',v.currentTime||0,true);
}
function source(mode,at=0,resume=true){
 clearTimeout(loading);
 const file=!streamed?'media/Sparrow-4K.mp4':!canStream||failed?'stream/mobile.mp4':mode==='auto'?'stream/master.m3u8':'stream/'+mode+'/list.m3u8';
 if(player){player.destroy();player=null}
 if(canStream&&!nativeHLS&&!failed){
  player=new Hls({maxBufferLength:14,maxMaxBufferLength:32,autoStartLoad:true,startPosition:at,capLevelToPlayerSize:false,abrEwmaDefaultEstimate:innerWidth<800?4100000:13500000});
  player.on(Hls.Events.ERROR,(_,err)=>{if(err.fatal)fallback()});
  player.loadSource(file);player.attachMedia(v);
 }else{
  v.src=file;
  if(at>0)v.addEventListener('loadedmetadata',()=>{v.currentTime=Math.min(at,95.95)},{once:true});
 }
 prevSource=mode;
 if(resume)play();
}
quality.onchange=()=>{
 if(quality.value!==prevSource)source(quality.value,v.currentTime||0,!v.paused);
 screenArea.focus({preventScroll:true});
 restore();
};
function begin(){
 if(cinema.open)return;
 cinema.showModal();started=true;failed=false;dragging=false;
 bar.hidden=false;progress();alertText('');restore();
 screenArea.focus({preventScroll:true});
 quality.hidden=!canStream;
 source(quality.value);
}
function press(){if(v.paused)play();else v.pause()}
function fullscreenState(){
 const active=document.fullscreenElement||document.webkitFullscreenElement;
 displayButton('#full',active?'Exit full screen':'Enter full screen',active?'reduce':'expand');
}
async function fullscreen(){
 try{
  if(document.fullscreenElement)await document.exitFullscreen();
  else if(document.webkitFullscreenElement)document.webkitExitFullscreen();
  else if(screenArea.requestFullscreen)await screenArea.requestFullscreen();
  else if(screenArea.webkitRequestFullscreen)screenArea.webkitRequestFullscreen();
  else if(v.webkitEnterFullscreen)v.webkitEnterFullscreen();
 }catch{restore()}
}
function mute(){v.muted=!v.muted;restore()}
if(!screenArea.requestFullscreen&&!screenArea.webkitRequestFullscreen&&!v.webkitEnterFullscreen)$('#full').hidden=true;
$('#start').onclick=begin;$('#toggle').onclick=press;$('#volume').onclick=mute;
$('#full').onclick=fullscreen;
v.onpointerdown=event=>{hadHiddenControls=event.pointerType==='touch'&&screenArea.classList.contains('clean')};
v.onclick=()=>{if(hadHiddenControls){restore();hadHiddenControls=false}else press()};
v.onplaying=()=>{
 clearTimeout(loading);clearTimeout(startup);alertText('');displayButton('#toggle','Pause','stop');
 restore();
};
v.onwaiting=()=>{if(!v.paused&&cinema.open){clearTimeout(loading);loading=setTimeout(()=>alertText('Loading trailer…'),1450)}};
v.onpause=()=>{clearTimeout(loading);displayButton('#toggle','Play','go');restore()};
v.onended=()=>{$('#playlabel').textContent='Replay trailer';cinema.close()};
cinema.onclose=()=>{
 if(document.fullscreenElement===screenArea||document.webkitFullscreenElement===screenArea)fullscreen();
 clearTimeout(idle);clearTimeout(loading);clearTimeout(startup);started=false;dragging=false;bar.hidden=true;
 v.pause();if(player){player.destroy();player=null}
 v.removeAttribute('src');v.load();restore();
 // The browser can otherwise anchor to the playback button after a rotation.
 const returnToTitle=()=>{if(!cinema.open)window.scrollTo({left:0,top:0,behavior:'instant'})};
 returnToTitle();requestAnimationFrame(returnToTitle);
};
v.addEventListener('loadedmetadata',progress);v.addEventListener('timeupdate',progress);
v.onvolumechange=()=>displayButton('#volume',v.muted?'Unmute':'Mute',v.muted?'mute':'sound');
v.onerror=()=>{
 if(!cinema.open)return;
 if(streamed&&!failed)fallback();else{clearTimeout(loading);alertText('The trailer is unavailable. Please check the connection or the media folder.')}
};
seek.onpointerdown=()=>{dragging=true;restore()};
window.addEventListener('pointerup',()=>{if(dragging){dragging=false;restore()}});
seek.oninput=()=>{v.currentTime=Number(seek.value);progress();restore()};
for(const e of ['fullscreenchange','webkitfullscreenchange'])document.addEventListener(e,fullscreenState);
for(const e of ['pointermove','pointerdown','focusin'])screenArea.addEventListener(e,restore);
addEventListener('pagehide',()=>v.pause());
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 if(document.body.classList.contains('navopen')){
  if(e.key==='Escape'){showMenu(false);menu.focus()}
  return;
 }
 if(pano.open||retail.open||e.target.closest('select'))return;
 const space=e.code==='Space'||e.key===' ';
 if(!cinema.open){
  if(scrollY<25&&(space||e.key==='Enter')&&!e.target.closest('button,a,summary,input')){
   e.preventDefault();if(!e.repeat)begin()
  }
  return;
 }
 if(space&&(!e.target.closest('button')||!e.target.matches(':focus-visible'))){e.preventDefault();if(!e.repeat)press();return}
 if(e.key.toLowerCase()==='f'){if(!e.repeat)fullscreen();return}
 if(e.key.toLowerCase()==='m'){if(!e.repeat)mute();return}
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){
  e.preventDefault();v.currentTime=Math.min(96,Math.max(0,v.currentTime+(e.key==='ArrowRight'?5:-5)));restore()
 }
});
