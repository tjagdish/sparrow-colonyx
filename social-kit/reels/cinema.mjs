/**
 * Sparrow • portrait stories. Source ranges are [first, end) at 24 fps.
 * Edit points and text are at 30 fps. First-person ad copy, no narration.
 * Keep titles inside the center crop, clear of the social player controls.
 */
import fs from 'node:fs'
import {createRequire} from 'node:module'
import {spawn,execFileSync as run} from 'node:child_process'
import {once} from 'node:events'
import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas'
import {strict as assert} from 'node:assert'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const W=1080,H=1920,root='../../production/',dir='work/portrait',out='export'
const args=process.argv.slice(2)
const ff=(...a)=>run('ffmpeg',['-nostdin','-v','error','-y',...a],{stdio:['ignore','inherit','inherit']})
// Shot: end, source, first, end, optical center at in/out (fraction of width),
// optional full landscape width in canvas pixels, and centerline.
const edits={
 'four-names':{
   end:480, still:46, tone:'#bc7749',
   shots:[
     [58,'desert',71,118,.439,.489],
     [108,'pad',33,73,.493,.49],
     [188,'1024_S14',23,87,.531,.535,1440,1020],
     [259,'0576_S06',0,57,.459,.485,2350,1020],
     [326,'1696_WI',0,32,.51,.51,1230,1020],
     [400,'1472_VP',4,63,.483,.487,1950,1000]],
   // Frame in, out, block center y, point size, lines (|), face, alignment, reveal delay between lines.
   type:[
     [0,108,1138,106,'Mom’s due home|in 14 days.||We leave in 4.','serif','left', [0,0,0,31]],
     [108,188,492,98,'Dad promised|we’d wait for her.','serif'],
     [188,259,472,100,'Our flight off Earth|is one way.','serif'],
     [259,326,481,99,'He can send her|one message.','serif'],
     [326,400,442,112,'What should|Dad write?','serif']]
 },
 'inside-job':{
   end:480, still:83, tone:'#cb6639',
   shots:[
     [130,'tracks',0,72,.5,.5],
     [206,'0876_HB',0,44,.582,.515],
     [269,'radio',0,0],
     [302,'0920_S11',0,9,.57,.53,3070,960],
     [353,'0920_S11',9,33,.46,.405,2890,990],
     [400,'0920_S11',33,40,.336,.315]],
   type:[
     [0,70,461,97,'The scouts say|the road is clear.','sans','left'],
     [70,130,462,98,'So who left|these tracks?','sans','left'],
     [130,206,453,91,'I’m on the first of|30 school buses.','sans','left'],
     [206,269,477,90,'At mile 208,|I get an order.','sans','left'],
     [269,304,515,127,'“Pull over.”','sans'],
     [332,400,462,91,'Who knew we’d|stop here?','sans','left']]
 },
 'silence':{
   end:480, still:29, tone:'#417b99',
   shots:[
     [63,'corridor',2,51,.5,.5],
     [115,'dark',0,0],
     [175,'shaft',0,47,.5,.5],
     [257,'core',0,40,.5,.501],
     [335,'corridor',54,96,.5,.5],
     [400,'rabbit',0,32,.461,.494]],
   type:[
     [0,63,470,128,'“Do you|hear that?”','serif'],
     [68,115,778,111,'I hear nothing.','serif'],
     [115,175,456,93,'We live|underground.','sans'],
     [175,257,1121,101,'All 2,000 of us|breathe the|same air.','sans'],
     [257,335,452,106,'The vents|have stopped.','sans'],
     [335,400,481,108,'“Where are|the kids?”','serif']]
 },
 'one-way':{
   end:560, still:39, tone:'#9c5e68',
   shots:[
     [80,'manhattan',9,73,.425,.366],
     [146,'pad',0,53,.484,.49],
     [221,'shaft',3,63,.5,.5],
     [297,'corridor',0,46,.53,.542],
     [348,'0576_S06',23,64,.608,.645],
     [402,'1280_S15',5,48,.49,.49],
     [480,'manhattan',34,96,.66,.617]],
   type:[
     [0,80,1150,105,'My parents|volunteered|to leave Earth.','serif','left'],
     [80,146,1154,115,'They volunteered|me, too.','serif','left',10],
     [146,221,489,99,'I’m 17. I asked to|stay on Earth.','serif','left'],
     [221,297,1124,109,'They gave me|a therapist.','serif','left',13],
     [297,402,455,106,'If I turn 18|before launch…','serif','left',10],
     [402,480,1170,134,'I’m staying.','serif']]
 }}
const chosen=Object.keys(edits).filter(k=>args.includes(k))
const keys=chosen.length?chosen:Object.keys(edits)
for(const p of [dir,out,dir+'/book'])fs.mkdirSync(p,{recursive:true})
const num=n=>('000'+n).slice(-3)
function prepare(id){
 const edit=edits[id]
 let start=0
 for(const [stop,name,a,b,c,d,v] of edit.shots){
  const count=stop-start
  const folder=dir+'/'+id+start
  start=stop
  if(!b)continue
  fs.mkdirSync(folder,{recursive:true})
  const origin=/^\d/.test(name)?root+'out/reprise/parts/':'media/'
  const movie=origin+name+'.mp4'
  const key=JSON.stringify([name,a,b,c,d,v,count,fs.statSync(movie).mtimeMs])
  const sig=folder+'/src'
  if(fs.existsSync(sig)&&fs.readFileSync(sig,'utf8')===key&&fs.existsSync(folder+'/'+num(count-1)+'.jpg'))continue
  const x='iw*('+c+'+('+d+'-'+c+')*n/'+Math.max(1,b-a-1)+')-ow/2'
  const filters=['trim=start_frame='+a+':end_frame='+b,'setpts=PTS-STARTPTS']
  if(/^\d/.test(name))filters.push('crop=3840:1600:0:280')
  if(v)filters.push('scale='+v+':-2:flags=lanczos:out_color_matrix=bt601')
  else filters.push('crop=trunc(ih*9/32)*2:ih:'+x+':0:exact=1','scale=1080:1920:flags=lanczos:out_color_matrix=bt601')
  // Preserve real-time action. For the slower holds, interpolate the plate only.
  filters.push('setsar=1','format=yuvj444p','settb=1/24000','setpts=N*'+(count*800/(b-a)),
    'tpad=stop_mode=clone:stop=3',count>(b-a)*1.35?'framerate=fps=30:interp_start=0:interp_end=255:flags=0':'fps=30')
  ff('-filter_threads','3','-threads','3','-i',movie,'-vf',filters.join(','),'-frames:v',String(count),'-threads','2','-q:v','2','-start_number','0',folder+'/%03d.jpg')
  assert(fs.existsSync(folder+'/'+num(count-1)+'.jpg'),folder)
  fs.writeFileSync(sig,key)
 }
 assert.equal(start,edit.end-80)
}
if(!args.includes('reuse'))run('unzip',['-oq','media/book.zip','-d',dir+'/book'])
for(const id of keys){console.log('Conforming',id);prepare(id)}
if(args.includes('prepare'))process.exit(0)

const {decompress}=createRequire(import.meta.url)('wawoff2')
const faces=[]
for(const [file,name] of [['dm','BookSans'],['news','BookSerif']]){
 const ttf=Buffer.from(await decompress(fs.readFileSync('../../site/fonts/'+file+'.woff2')))
 faces.push(GlobalFonts.register(ttf,name))
}
const sky=await loadImage('../../site/media/stars.webp')
const cv=createCanvas(W,H),g=cv.getContext('2d')
const clamp=x=>Math.min(1,Math.max(0,x)), smooth=x=>(x=clamp(x),x*x*(3-2*x))
const {sin,cos,PI}=Math
function fill(c){g.fillStyle=c;g.fillRect(0,0,W,H)}
function fog(x,y,r,c){
 const grad=g.createRadialGradient(x,y,0,x,y,r)
 grad.addColorStop(0,c);grad.addColorStop(1,c.substring(0,7)+'00')
 fill(grad)
}
let seed=47
const rand=()=>((seed=seed*16807%2147483647)/2147483647)
const dust=Array.from({length:142},()=>[rand()*W,rand()*H,rand(),rand()])
function flecks(time,color,strength=1){
 g.save()
 g.fillStyle=color
 for(const [x,y,k,s] of dust){
  g.globalAlpha=(.21+.11*sin(s*50+time*2))*strength
  g.beginPath();g.arc((x+time*12*s)%W,(y+H-time*(7+k*32))%H,.5+2.5*k**4,0,2*PI);g.fill()
 }
 g.restore()
}
function skyBackground(time){
 fill('#02050a');g.save();g.globalAlpha=.55
 const w=H*1.55*sky.width/sky.height
 g.drawImage(sky,W/2-w*.5-time*1.2,-137,w,H*1.55);g.restore()
}
// A fictional contour map, generated once. A moving position and thirty
// trailing lights visually connect the clearance and the radio command.
let terrain
function contours(){
 const s=createCanvas(1440,2310),c=s.getContext('2d')
 const width=s.width,height=s.height
 const f=Array.from({length:128*128},rand)
 const plane=(x,y)=>{
  const a=Math.floor(x),b=Math.floor(y),dx=smooth(x-a),dy=smooth(y-b)
  const val=(i,j)=>f[(a+i&127)+128*(b+j&127)]
  return ((1-dx)*val(0,0)+dx*val(1,0))*(1-dy)+((1-dx)*val(0,1)+dx*val(1,1))*dy
 }
 const im=c.createImageData(width,height),p=im.data
 for(let y=0,i=0;y<height;y++){
  let old=0
  for(let x=0;x<width;x++){
   const z=plane(x/420,y/525)+.41*plane(x/169,y/237)+.127*plane(x/65,y/90)+.044*plane(x/29,y/29)+.012*plane(x/8,y/13)
   const line=1-smooth(Math.abs(z*20-Math.round(z*20))/.063)
   const l=7+13*z+line*(Math.round(z*20)%5?12:34)+4700*(z-old)+rand()*6;old=z
   p[i++]=l*.65;p[i++]=l*.99;p[i++]=l*1.08;p[i++]=255
  }
 }
 c.putImageData(im,0,0)
 c.strokeStyle='#bfe3ef20'; c.lineWidth=1
 for(let j=0;j<Math.max(height,width);j+=130){
  c.beginPath();c.moveTo(j,0);c.lineTo(j,height);c.moveTo(0,j);c.lineTo(width,j);c.stroke()
 }
 return s
}
function mapShot(t,radio){
 if(!terrain)terrain=contours()
 g.save()
 const progress=radio?1.15+t*.25:t
 g.translate(540,970);g.scale(radio?1.38+.07*t:1+.06*t,radio?1.38+.07*t:1+.06*t)
 g.translate(-517,-1100+progress*100)
 g.drawImage(terrain,-166,-55)
 const road=y=>495-170*Math.sin((y-851)*.0042)+42*sin((y-811)*.011)
 g.lineJoin='round'
 for(const [col,w] of [['#11191d',12],['#dbcfaa89',3]]){
  g.beginPath();for(let y=0;y<=2200;y+=3)g.lineTo(road(y),y)
  g.strokeStyle=col;g.lineWidth=w;g.stroke()
 }
 const y=1118-progress*148,x=road(y),r=42+25*(progress*2%1)
 g.beginPath();g.arc(x,y,r,0,2*PI);g.strokeStyle='#ffc684aa';g.lineWidth=2;g.stroke()
 for(let n=0;n<30;n++){
  const q=y+27*n
  g.fillStyle='#ffe5a1';g.shadowBlur=18;g.shadowColor='#ffc167'
  g.beginPath();g.arc(road(q),q,n===0?10:5,0,PI*2);g.fill()
 }
 g.shadowBlur=0
 g.fillStyle='#ffdfad';g.font='600 29px BookSans';g.letterSpacing='3px'
 const at=road(838)
 g.fillRect(at-6,832,12,12);g.fillRect(at+7,838,54,1)
 g.fillText('MILE 208',at+71,847)
 g.restore()
 if(radio){
  g.save();g.fillStyle='#ffc888';g.globalAlpha=.8
  for(let j=0;j<100;j++){
   const v=Math.abs(sin(21*j+sin(67*t+j)))*Math.abs(sin(j*.33-t*17))*Math.abs(cos(j*.047+t*8))
   const h=3+v*130*smooth(t*6)*smooth((1-t)*5)
   g.fillRect(239+j*6,1220-h/2,3,h)
  }
  g.restore()
 }
}
async function shot(id,n){
 const edit=edits[id]
 let start=0
 for(const [stop,name,,,cx,dx,w,y] of edit.shots){
  if(n>=stop){start=stop;continue}
  const t=(n-start)/(stop-start)
  if(name==='route'||name==='radio'){mapShot(t,name==='radio');return}
  if(name==='dark'){
   fill('#010204');fog(508,976,800,'#1a416b20');return
  }
  const im=await loadImage(dir+'/'+id+start+'/'+num(n-start)+'.jpg')
  if(w){
   // Feather landscape shots into a dim peripheral exposure of the same image.
   const h=im.height,x=W/2-w*(cx+(dx-cx)*t)
   g.save()
   if(name==='0920_S11')fill('#221713')
   else if(name==='1024_S14'||name==='1696_WI')fill('#181012')
   else skyBackground(n/30)
   g.globalAlpha=name==='0920_S11'?.82:.48
   const glow=createCanvas(9,7),brush=glow.getContext('2d')
   brush.imageSmoothingQuality='high';brush.drawImage(im,0,0,9,7)
   g.drawImage(glow,-444,-500,1910,2850)
   g.restore()
   const bottom=y+h/2,top=y-h/2
   g.save()
   const matte=g.createLinearGradient(0,top,0,bottom)
   for(const [pos,c] of [[0,0],[.045,.24],[.115,.82],[.19,1],[.81,1],[.885,.82],[.955,.24],[1,0]])matte.addColorStop(pos,'rgba(0,0,0,'+c+')')
   const layer=createCanvas(W,h),context=layer.getContext('2d')
   context.translate(0,-top)
   context.drawImage(im,x,top)
   context.globalCompositeOperation='destination-in'
   context.fillStyle=matte;context.fillRect(0,top,W,h)
   g.drawImage(layer,0,top);g.restore()
  }else{
   const zoom=(name==='rabbit'?.057:id==='inside-job'&&start===353?.1:0)*t
   g.drawImage(im,-W*zoom/2,-H*zoom/2,W*(1+zoom),H*(1+zoom))
  }
  if(id==='inside-job'&&start===353){fill('#20120c50');flecks(t*2,'#ffcd92')}
  return
 }
 await endPaper(edit,n-start)
}
async function endPaper(edit,j){
 const t=j/80
 skyBackground(t*4)
 fog(495,990,1010,edit.tone+'91')
 fog(523,1170,650,'#ffcd8a37')
 flecks(t*3,'#ffce8a')
 g.save()
 const im=await loadImage(dir+'/book/frame-'+num(Math.min(59,Math.floor(j*.8)))+'.png')
 const h=951+62*(1-(1-t)**2),w=h*im.width/im.height
 g.shadowColor='#000000d9';g.shadowOffsetX=10;g.shadowOffsetY=38;g.shadowBlur=48
 g.drawImage(im,521-w/2,738-h/2,w,h)
 g.restore()
 g.save()
 g.globalAlpha=smooth((j+2)/10)
 g.font='600 58px BookSans';g.textAlign='center';g.fillStyle='#fff4df'
 g.fillText('Read a free sample',519,1276+15*(1-g.globalAlpha))
 g.restore()
}
function words(n,[a,b,y,size,str,face,align='center',delay=0]){
 const lines=str.split('|'),sans=face==='sans'
 const left=align==='left',x=left?91:512
 g.save()
 const style=sans?'700 ':'500 ',family=sans?'BookSans':'BookSerif'
 g.letterSpacing=sans?'-2px':'-1px'
 do{
  g.font=style+size+'px '+family
  if(Math.max(...lines.map(s=>g.measureText(s).width))<837)break
  size-=1
 }while(size>=52)
 const step=size*(sans?1.09:1.03)
 const gradient=g.createLinearGradient(0,0,0,H)
 const near=y<=520,mid=y>520&&y<920
 const stops=near?[[0,.53],[.24,.85],[.46,.09],[.57,0],[1,.29]]:mid?[[0,.18],[1,.18]]:[[0,.04],[.37,.02],[.52,.64],[.63,.85],[.84,.46],[1,.54]]
 for(const [f,a] of stops)gradient.addColorStop(f,'rgba(3,7,12,'+a+')')
 g.globalAlpha=Math.min(a===0?1:smooth((n-a+4)/7),smooth((b-n+1)/6))
 fill(gradient)
 g.textAlign=left?'left':'center';g.fillStyle='#fff9ef'
 g.shadowColor='rgba(0,0,0,.84)';g.shadowBlur=13;g.shadowOffsetY=3
 for(const [k,line] of lines.entries()){
  const at=n-a-(Array.isArray(delay)?delay[k]:delay*k),show=smooth((at+(a===0?10:3))/8)
  if(!show)continue
  g.globalAlpha=show*smooth((b-n)/5)
  const lift=(1-smooth((at+1)/13))*17
  const baseline=y+(k-(lines.length-1)*.5)*step+size*.33+lift
  g.fillText(line,x,baseline)
 }
 g.restore()
}
async function frame(id,n){
 g.resetTransform();g.globalAlpha=1;fill('#010408')
 await shot(id,n)
 const edit=edits[id]
 if(n>=edit.end-80)return
 const shade=g.createRadialGradient(540,865,468,540,900,1150)
 shade.addColorStop(0,'#00030b00');shade.addColorStop(1,'#05070f68');fill(shade)
 for(const cue of edit.type)if(n>=cue[0]&&n<cue[1])words(n,cue)
}
async function proof(id){
 const edit=edits[id]
 const frames=edit.type.map(([a,b])=>Math.floor((a+b)/2))
 if(id==='inside-job')frames.splice(5,0,311)
 frames.push(edit.end-43)
 const sheet=createCanvas(frames.length*216,384)
 for(let i=0;i<frames.length;i++){
  await frame(id,frames[i]);sheet.getContext('2d').drawImage(cv,i*216,0,216,384)
 }
 fs.writeFileSync(out+'/'+id+'-proof.jpg',sheet.toBuffer('image/jpeg',90))
}
if(args.includes('proof')){
 for(const id of keys)await proof(id)
 process.exit(0)
}

// Each row defines a source, in, length, timeline position, gain in dB,
// fade up/down, then optional treatment. All audio belongs to this production.
const layers={
 'four-names':[
  ['music',0,16,0,-1,.02,.55],
  ['effects',17.3,3.15,0,-9,.03,.52],
  ['effects',42.9,2.88,3.45,-4,.19,.44],
  ['effects',24,2.6,6.13,-7,.15,.5],
  ['effects',61.35,2.72,10.69,-10,.18,.51]],
 'inside-job':[
  ['music',32,16,0,-2,.03,.46],
  ['effects',36.54,1.89,0,-6,.02,.49],
  ['effects',36.5,2.22,4.18,-4,.11,.32],
  ['effects',31.97,1.84,6.88,-7,.03,.18,'highpass=f=850,lowpass=f=3400'],
  ['effects',37.24,2.75,8.65,1,.15,.35],
  ['effects',38.93,1.96,11.34,-4,.24,.51,'lowpass=f=275'],
  ['music',48.07,2.66,13.34,-4,.18,.58]],
 'silence':[
  ['room',4.724,2.1,0,1,.01,.012],
  ['music',24.05,4.74,3.84,-6,.18,.25,'lowpass=f=950'],
  ['effects',32.02,1.65,8.53,-1,.01,.18],
  ['music',10.66,5.34,10.66,0,.04,.61],
  ['effects',39.99,1.29,11.14,-4,.05,.42]],
 'one-way':[
  ['mix',64,18.667,0,-1,.05,.67],
  ['effects',12.25,2.68,0,-9,.03,.62],
  ['effects',26.91,1.52,5.02,-7,.13,.47],
  ['effects',53.83,1.61,11.69,-5,.05,.47]]
}
function mix(id){
 const sec=edits[id].end/30,inputs=[],stems=[],tags=[]
 for(const [i,[source,at,len,delay,db,up,down,fx]] of layers[id].entries()){
  const file=source==='room'?'media/silence-fx.wav':root+'film/audio/'+source+'.wav'
  inputs.push('-i',file)
  stems.push('['+i+':a]atrim=start='+at+':duration='+len+',asetpts=PTS-STARTPTS,volume='+db+'dB,'+
   (fx?fx+',':'')+'afade=t=in:d='+up+',afade=t=out:st='+(len-down)+':d='+down+
   ',adelay='+Math.round(delay*48000)+'S:all=1[a'+i+']')
  tags.push('[a'+i+']')
 }
 const file=dir+'/'+id+'.wav'
 const filter=stems.join(';')+';'+tags.join('')+'amix=inputs='+tags.length+':normalize=0,apad,atrim=duration='+sec+
   ',loudnorm=I=-15.8:TP=-2.3:LRA=9,aresample=48000[m]'
 ff(...inputs,'-filter_complex',filter,'-map','[m]','-ac','2','-c:a','pcm_s24le',file)
 return file
}
async function render(id){
 const audio=mix(id)
 const proc=spawn('ffmpeg',['-nostdin','-loglevel','error','-y','-filter_threads','2',
  '-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',audio,
  '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
  '-c:v','libx264','-threads','4','-preset','fast','-crf','16','-maxrate','14M','-bufsize','20M',
  '-g','60','-profile:v','high','-level:v','4.1','-colorspace','bt709','-color_trc','bt709',
  '-color_primaries','bt709','-color_range','tv','-c:a','aac','-b:a','192k','-ar','48000',
  '-metadata','title=Sparrow by Dan English','-movflags','+faststart',out+'/'+id+'.mp4'],{stdio:['pipe','inherit','inherit']})
 const done=once(proc,'close'),edit=edits[id]
 for(let n=0;n<edit.end;n++){
  await frame(id,n)
  if(n===edit.still)fs.writeFileSync(out+'/'+id+'.jpg',cv.toBuffer('image/jpeg',96))
  if(!proc.stdin.write(cv.data()))await once(proc.stdin,'drain')
  if(n%120===0)console.log(id,n,edit.end)
 }
 proc.stdin.end()
 assert.equal((await done)[0],0)
 console.log(id,'complete')
}
for(const id of keys)await render(id)
