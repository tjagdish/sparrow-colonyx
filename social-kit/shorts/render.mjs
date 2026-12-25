/** Marketing copy only. No manuscript text appears in either cut.
 * Run with the included clips. Set SPARROW_MASTER to recut from a 4K MP4.
 * Caption times are [first source frame, end-exclusive, center Y, maximum size, lines, shadow].
 */
import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas'
import {createRequire} from 'node:module'
import {spawn,execFileSync} from 'node:child_process'
import {once} from 'node:events'
import {strict as assert} from 'node:assert'
import path from 'node:path'
import fs from 'node:fs'
import {reels,work,compose,ff} from './compose.mjs'
const args=process.argv.slice(2)
const site=path.resolve(process.env.SPARROW_SITE||'../../site')
const out=path.resolve(process.env.SHORT_OUT||'export')
const proof=args.includes('proof')
const reuse=args.includes('reuse')
const {decompress}=createRequire(import.meta.url)('wawoff2')
const faces=[]
for(const [f,family] of [['news','BookSerif'],['dm','BookSans']]){
 const ttf=Buffer.from(await decompress(fs.readFileSync(path.join(site,'fonts',f+'.woff2'))))
 faces.push(GlobalFonts.register(ttf,family))
}
const [book,sky,rock,dawn]=await Promise.all(['press/Sparrow-Dan-English.png','media/stars.webp','media/stone.webp','media/dawn.jpg'].map(f=>loadImage(path.join(site,f))))
const W=1080,H=1920
const cv=createCanvas(W,H),g=cv.getContext('2d')
const smooth=t=>Math.max(0,Math.min(1,t))**2*(3-2*Math.max(0,Math.min(1,t)))
const ink='#fffaf2'
const slate={
 'four-names':{
   poster:64,posterline:[0,100,522,112,['Four names.','Three people.'],.30],
   lines:[
    [0,45,517,118,['Eric carves','four names.'],.33],
    [45,100,524,100,['Only three of them','are here.'],.38],
    [100,164,472,95,['His mother is','hundreds of','miles away.'],.53],
    [164,236,550,105,['If she misses','the flight','off Earth,'],.43],
    [236,300,498,99,['does Dad take','the kids','without her?'],.23]
   ]},
 'inside-job':{
   poster:10,posterline:[0,44,560,106,['The route','was secret.'],.56],
   lines:[
    [0,44,560,106,['The route','was secret.'],.56],
    [44,84,545,95,['So was','the timing.'],.46],
    [84,128,525,96,['Who tipped off','the attackers?'],.67],
    [128,192,525,92,['The next convoy','is due in','two days.'],.48],
    [192,240,658,114,['It carries','water.'],.49],
    [240,300,815,102,['Would you','risk sending it?'],.68]
   ]}
}
function gradient(top,bottom,values){
 const gr=g.createLinearGradient(0,top,0,bottom)
 for(const [at,col] of values)gr.addColorStop(at,col)
 g.fillStyle=gr;g.fillRect(0,top,W,bottom-top)
}
const ground=createCanvas(W,830)
const sand=ground.getContext('2d')
const blend=sand.createLinearGradient(0,0,0,830)
for(const [r,alpha] of [[0,0],[.075,.02],[.14,.65],[.18,1],[.35,1],[1,1]]) blend.addColorStop(r,'rgba(8,7,11,'+alpha+')')
function sandstone(f){
 // Two shots share the same vertical frame. The night sky extends above
 // the stone so the inscription stays readable at its original aspect.
 const t=f/100
 g.save()
 const scale=1.23+t*.025
 const w=sky.width*scale,h=sky.height*scale
 g.drawImage(sky,495-w*.39,-116-t*18,w,h)
 g.globalCompositeOperation='destination-in'
 gradient(0,1160,[[0,'#fff'],[.635,'#fff'],[.665,'#ffffffe0'],[.702,'#ffffff45'],[.725,'#fff0'],[1,'#fff0']])
 g.restore()
 gradient(0,881,[[0,'#03060b33'],[.53,'#07081124'],[.83,'#140f13bc'],[.9,'#0a060522'],[1,'#0a060500']])
 // Feather the original lower edge into a dark, unfocused portion of
 // the same stone. Leave all the carved letters in the moving shot.

 g.save()
 const scaleW=1.10-.09*t
 sand.clearRect(0,0,W,830)
 sand.save()
 sand.fillStyle='#170d0a';sand.fillRect(0,0,W,830)
 sand.globalAlpha=.55
 sand.drawImage(rock,50,786,420,210,-56+(1-scaleW)*250,0,1400*scaleW,830)
 sand.globalAlpha=1;sand.globalCompositeOperation='destination-in'
 sand.fillStyle=blend;sand.fillRect(0,0,W,830)
 sand.restore()
 g.drawImage(ground,0,1096)
 g.restore()
 gradient(1120,1920,[[0,'#0b080c00'],[.12,'#10080964'],[.45,'#06070ba3'],[1,'#06070bca']])
}
function story(id,f,cue,poster){
 const [a,b,y,target,lines,shade]=cue
 if(f<a||f>=b)return
 const t=(f-a)/(b-a)
 const entree=(a===0||poster)?1:smooth((f-a+1)/5)
 const exit=poster?1:smooth((b-f)/4)
 const isCase=id==='inside-job'
 g.save()
 g.globalAlpha=exit
 const h=398+lines.length*74
 const grad=g.createLinearGradient(0,y-h,0,y+h)
 for(let n=0;n<=24;n++)grad.addColorStop(n/24,'rgba(2,5,11,'+(Math.sin(n*Math.PI/24)**2*shade)+')')
 g.fillStyle=grad;g.fillRect(0,y-h,W,2*h)
 const font=sz=>(isCase?'600 ':'')+sz+'px '+(isCase?'BookSans':'BookSerif')
 g.letterSpacing=isCase?'-1.3px':'0px'
 g.font=font(target)
 const mw=Math.max(...lines.map(line=>g.measureText(line).width))
 const size=Math.floor(target*Math.min(1,806/mw))
 g.font=font(size)
 const leading=(isCase?1.09:1.00)*size
 const z=poster?1:1+(t-.5)*.021
 g.translate(514,y+12*(1-entree))
 g.scale(z,z)
 g.fillStyle=g.strokeStyle=ink;g.shadowColor='#080502a8';g.shadowBlur=14;g.shadowOffsetY=3
 g.textAlign='center';g.textBaseline='alphabetic'
 for(const [j,line] of lines.entries()){
   const v=poster||a===0?1:smooth((f-a+1-j*1.7)/4)
   const bl=leading*(j-(lines.length-1)/2)+size*.312+(1-v)*10
   const width=g.measureText(line).width*z
   assert(width<830&&y+bl+size*.25<1250&&y+bl-size*.82>265,'Move text within the safe area: '+line)
   g.globalAlpha=exit*v
   g.fillText(line,0,bl)
   if(!isCase){
    g.save();g.shadowColor='transparent';g.lineWidth=.77;g.strokeText(line,0,bl);g.restore()
   }
 }
 g.restore()
}
function endCard(id,f){
 if(f<300)return
 g.save()
 const advance=smooth((f-300)/80)
 if(id==='four-names'){
  const height=H*1.067-advance*92,width=height*dawn.width/dawn.height
  g.drawImage(dawn,W/2-width*.5,-5,width,height)
 }
 g.fillStyle=id==='four-names'?'rgba(6,6,9,.19)':'rgba(1,7,17,.57)';g.fillRect(0,0,W,H)
 const middle=520,center=735
 const w=549-21*advance,h=book.height*w/book.width
 const fading=smooth((f-299)/7)
 g.globalAlpha=fading
 g.translate(middle,center+20*(1-fading))
 g.save()
 g.shadowColor='#000000ed';g.shadowBlur=40;g.shadowOffsetY=16
 g.fillStyle='#10121d';g.fillRect(-w/2,-h/2,w,h)
 g.restore()
 g.imageSmoothingQuality='high'
 g.drawImage(book,-w/2,-h/2,w,h)
 g.lineWidth=1.3;g.strokeStyle='#fffff967';g.strokeRect(-w/2,-h/2,w,h)
 const v=smooth((f-305)/8)
 g.fillStyle=ink;g.shadowColor='#040708';g.shadowBlur=10;g.shadowOffsetY=3
 g.globalAlpha=v;g.textAlign='center';g.font='65px BookSerif';g.fillText('Read a free sample',0,center*-1+1228+12*(1-v))
 g.restore()
}
function paint(id,f,poster=false){
 g.clearRect(0,0,W,H)
 if(id==='four-names'&&f<100)sandstone(f)
 const shade=g.createRadialGradient(540,907,308,540,918,1160)
 shade.addColorStop(0,'#0e102000');shade.addColorStop(1,'#08081270')
 g.fillStyle=shade;g.fillRect(0,0,W,H)
 for(const cue of poster?[slate[id].posterline]:slate[id].lines)story(id,f,cue,poster)
 endCard(id,f)
}
const src=id=>path.join(work,id+'.mp4')
function still(id,f,poster=false){
 const d=execFileSync('ffmpeg',['-v','error','-nostdin','-threads','2','-ss',String(f/24),'-i',src(id),'-frames:v','1','-vf','scale=in_color_matrix=bt709,format=rgba','-f','rawvideo','-'],{maxBuffer:9e6})
 const p=createCanvas(W,H),c=p.getContext('2d'),bytes=c.createImageData(W,H)
 assert(d.length===W*H*4)
 bytes.data.set(d);c.putImageData(bytes,0,0);paint(id,f,poster);c.drawImage(cv,0,0)
 fs.writeFileSync(path.join(poster?out:work,id+(poster?'':'-check-'+f)+'.jpg'),p.toBuffer('image/jpeg',94))
}
async function finish(id){
 const dest=path.join(out,id+'.mp4')
 const ffmpeg=spawn('ffmpeg',['-v','error','-y','-filter_complex_threads','2','-threads','2','-i',src(id),
 '-f','rawvideo','-framerate','24','-pix_fmt','rgba','-s','1080x1920','-i','pipe:0',
 '-i','media/'+id+'-fx.wav','-filter_complex',
 '[0:v]settb=1/24000,setpts=N*1000[v];[1:v]scale=1080:1920:out_color_matrix=bt709,format=yuva420p[t];[v][t]overlay=eof_action=repeat:format=yuv420,fps=30,tpad=stop_mode=clone:stop=10,trim=duration=16,settb=1/30000,setpts=N*1000,format=yuv420p[out]',
 '-map','[out]','-map','2:a:0','-c:v','libx264','-preset','fast','-threads','3','-crf','15','-maxrate','8600k','-bufsize','10200k','-g','45','-bf','0','-profile:v','high','-level:v','4.1',
 '-video_track_timescale','30000','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-ar','48000','-ac','2','-c:a','aac','-b:a','192k','-map_metadata','-1','-movflags','+faststart','-r','30','-fps_mode','cfr',dest],{stdio:['pipe','inherit','inherit']})
 const done=once(ffmpeg,'close')
 for(let f=0;f<384;f++){
  paint(id,f)
  if(!ffmpeg.stdin.write(Buffer.from(g.getImageData(0,0,W,H).data.buffer)))await once(ffmpeg.stdin,'drain')
 }
 ffmpeg.stdin.end()
 const [rc]=await done
 assert(rc===0,'Failed cut '+id)
 const [v,a]=JSON.parse(execFileSync('ffprobe',['-v','error','-show_streams','-of','json',dest])).streams
 assert(+v.nb_frames===480&&v.avg_frame_rate==='30/1'&&v.width===1080&&v.height===1920&&v.pix_fmt==='yuv420p'&&v.codec_name==='h264')
 assert(a.codec_name==='aac'&&a.channels===2&&+a.sample_rate===48000&&+a.duration===16)
 ff('-xerror','-threads','2','-i',dest,'-f','null','-')
 const bytes=fs.statSync(dest).size;assert(bytes<20e6)
 console.log(id,bytes,'bytes',v.nb_frames,'frames',a.duration,'seconds')
}
fs.mkdirSync(out,{recursive:true})
for(const id of Object.keys(reels)){
 if(args.some(key=>Object.hasOwn(reels,key))&&!args.includes(id))continue
 if(!reuse)compose(id)
 still(id,slate[id].poster,true)
 if(proof){
  const samples=slate[id].lines.map(([a,b])=>Math.floor((a+b)/2)).concat(350)
  for(const f of samples) still(id,f)
  const inputs=[path.join(out,id+'.jpg'),...samples.map(f=>path.join(work,id+'-check-'+f+'.jpg'))]
  const cuts=inputs.map((_,n)=>'['+n+':v]scale=234:416[small'+n+']').join(';')+';'+inputs.map((_,n)=>'[small'+n+']').join('')+'hstack=inputs='+inputs.length+'[proof]'
  ff(...inputs.flatMap(f=>['-i',f]),'-filter_complex',cuts,'-map','[proof]','-q:v','2','-frames:v','1',path.join(work,id+'-proof.jpg'))
 }else await finish(id)
}
