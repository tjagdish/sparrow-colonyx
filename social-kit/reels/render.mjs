// Portrait edits. Run from a checkout with the adjacent site artwork and fonts.
// Every position below is in 1080 × 1920 pixels. Times are frames at 30 fps.
// The full timeline and sound beds are in media/, so the feature film is optional.
import { createRequire } from 'node:module'
import { spawn, execFileSync } from 'node:child_process'
import { once } from 'node:events'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
const require = createRequire(import.meta.url)
const { createCanvas, loadImage, GlobalFonts } = require('@napi-rs/canvas')
const { decompress } = require('wawoff2')
process.chdir(path.dirname(fileURLToPath(import.meta.url)))
const site = path.resolve(process.env.SPARROW_SITE || '../../site')
const W = 1080, H = 1920, fps = 30
const canvas = createCanvas(W,H), g = canvas.getContext('2d')
const stage = createCanvas(W,H), bg = stage.getContext('2d')
const saveDir = path.resolve(process.env.REEL_OUT || 'export')
fs.mkdirSync(saveDir,{ recursive:true })
const faces=[]
for (const [file,family] of [['news','SparrowNews'],['dm','SparrowSans']]) {
  const font = Buffer.from(await decompress(fs.readFileSync(path.join(site,'fonts',file+'.woff2'))))
  faces.push(GlobalFonts.register(font, family))
}
const load = file => loadImage(path.join(site,'media',file))
const [mark, wordmark, dawn, stars] = await Promise.all(['bird.webp','wordmark.webp','dawn.jpg','stars.webp'].map(load))
const ink = '#fcf8f0'
const clamp = x=>Math.max(0,Math.min(x,1))
const ease = x=>clamp(x)**2*(3-2*clamp(x))
const visibility = (f,first,last,attack=7,decay=6) => ease((f-first)/attack)*ease((last-f)/decay)

// [First, last, center Y, font size, lines, veil, line onset spacing, treatment]
// Each caption stays above the lower action area, clear of the right-side controls.
// The questions are original promotional copy. The only verbatim art is the title.
const recipes = {
  silence: {
    frames:360, cover:9, resolve:244, logo:267, warm:false,
    poster:[515,109,['Three years','underground.'],.36],
    cues:[
      [0,59,521,106,['Three years','underground.'],.41,4],
      [60,149,587,97,['Every night,','the vents hum','you to sleep.'],.72,8],
      [153,200,750,109,['This morning,'],.74,0],
      [207,271,712,154,['silence.'],.30,0,'air']
    ]
  },
  'one-way': {
    frames:450, cover:321, resolve:345, logo:361, warm:true,
    poster:[738,107,['Would','you go?'],.69],
    cues:[
      [0,83,944,108,['You have a seat','on a flight','off Earth.'],.60,5],
      [86,166,816,106,['The person','you love','is staying.'],.72,6],
      [166,221,580,108,['There’s no','going back.'],.55,3],
      [282,344,738,107,['Would','you go?'],.69,4,'sky']
    ]
  }
}
function veil(y,opacity,halfHeight) {
  const h = g.createLinearGradient(0,y-halfHeight,0,y+halfHeight)
  for (let i=0;i<=20;i++) {
    const v = Math.cos((i/20-.5)*Math.PI)**2
    h.addColorStop(i/20,'rgba(3,6,11,'+(opacity*v).toFixed(5)+')')
  }
  g.fillStyle = h; g.fillRect(0,y-halfHeight,W,halfHeight*2)
}
function type(f,cue,still=false) {
  let [first,last,y,size,lines,shade,stagger,style] = cue
  if (f < first || f >= last) return
  const t = clamp((f-first)/(last-first))
  const rise = still || !first ? 1 : ease((f-first+1)/9)
  const fade = still ? 1 : ease((last-f)/7)
  const dark = (still || first===0 ? 1 : ease((f-first+2)/5))*fade
  const sky=style==='sky'
  if(sky) {
    const light=g.createRadialGradient(736,y-65,20,736,y-65,610)
    for(let i=0;i<=12;i++) light.addColorStop(i/12,'rgba(255,244,227,'+((1-ease((i/12-.16)/.84))*dark*shade).toFixed(4)+')')
    g.fillStyle=light;g.fillRect(0,0,W,H)
  } else veil(y,shade*dark,lines.length*92+395)
  const spread = style==='air' ? 1+4.2*t : 0
  const font = px => Math.round(px)+'px SparrowNews'
  g.font=font(size); g.letterSpacing=spread+'px'
  const maxWidth=Math.max(...lines.map(line=>g.measureText(line).width))
  size=Math.floor(Math.min(1,(sky?361:807)/maxWidth)*size)
  const leading = size*1.03
  const scale = still ? 1 : 1+(style==='air'?.038:.015)*(t-.5)
  g.save()
  g.translate(sky?727:526,y)
  g.scale(scale,scale)
  g.font=font(size); g.letterSpacing=spread+'px'
  g.textBaseline='alphabetic';g.textAlign='center'
  g.fillStyle=g.strokeStyle=sky?'#14131a':ink;g.lineWidth=sky?1.16:.70
  g.shadowColor=sky?'rgba(255,242,218,.75)':'rgba(2,4,8,.92)';g.shadowBlur=16;g.shadowOffsetY=4
  for (let j=0;j<lines.length;j++) {
    const appear = (still || (!first && !j)) ? 1 : ease((f-first-stagger*j+1)/7)
    const opacity=appear*fade
    if (!opacity) continue
    const line=lines[j]
    let baseline=(j-(lines.length-1)/2)*leading+size*.31+(1-appear)*18+(1-rise)*6
    const width=g.measureText(line).width*scale
    assert(width<=(sky?370:824) && y+baseline+size*.24<=1245 && y+baseline-size*.8>=270,'Move this text inside the safe area: '+line)
    g.globalAlpha=opacity;g.fillText(line,0,baseline)
    g.save()
    g.shadowColor='transparent';g.globalAlpha=opacity*.88
    g.strokeText(line,0,baseline);g.restore()
  }
  g.restore()
}
function atmosphere(recipe,f) {
  const shade=g.createRadialGradient(W/2,840,310,W/2,880,1210)
  shade.addColorStop(0,'rgba(2,5,8,0)')
  shade.addColorStop(1,'rgba(1,3,8,.32)')
  g.fillStyle=shade;g.fillRect(0,0,W,H)
  if (f<recipe.resolve-17) return
  const v = ease((f-recipe.resolve+17)/35)
  const t = clamp((f-recipe.resolve+17)/(recipe.frames-recipe.resolve+17))
  const warm = recipe.warm
  const target = warm? dawn:stars
  const z = (warm?1.057:1.075) - t*.042
  const height = H*z, width=height*target.width/target.height
  bg.fillStyle=warm?'#080a10':'#030813';bg.fillRect(0,0,W,H)
  bg.globalAlpha=warm?1:.46
  bg.drawImage(target,W/2-width*(warm?.5:.373),warm?0:-26,width,height)
  bg.globalAlpha=1
  if (!warm) {
    const wash=bg.createLinearGradient(0,0,0,H)
    wash.addColorStop(0,'rgba(4,21,43,.30)')
    wash.addColorStop(.60,'rgba(1,10,24,.75)')
    wash.addColorStop(.84,'rgba(0,25,56,.67)')
    wash.addColorStop(1,'rgba(2,8,14,1)')
    bg.fillStyle=wash;bg.fillRect(0,0,W,H)
  }
  g.save()
  g.globalAlpha=v
  g.drawImage(stage,0,0)
  g.restore()
}
function credits(f,recipe) {
  const start=recipe.logo
  if (f<start) return
  const t=clamp((f-start)/(recipe.frames-start))
  const z=1.023-.049*ease(t)
  g.save()
  g.translate(518,832);g.scale(z,z)
  g.globalCompositeOperation='screen'
  g.globalAlpha=ease((f-start)/10)
  g.drawImage(mark,-137,-314,274,238)
  g.globalAlpha=ease((f-start-1)/9)
  g.drawImage(wordmark,-408,-27,816,110)
  g.globalCompositeOperation='source-over'
  g.fillStyle=ink;g.textAlign='center';g.textBaseline='alphabetic'
  g.globalAlpha=ease((f-start-5)/8)
  g.font='500 34px SparrowSans';g.letterSpacing='7px'
  g.fillText('A COLONYX NOVEL',3,177)
  g.globalAlpha=ease((f-start-8)/9)
  g.font='500 49px SparrowSans';g.letterSpacing='8px'
  g.fillText('DAN ENGLISH',4,266)
  g.restore()
}
function draw(recipe,f,cover=false) {
  g.clearRect(0,0,W,H)
  atmosphere(recipe,f)
  if (cover) type(f,[0,recipe.frames,...recipe.poster,0,recipe.warm?'sky':null],true)
  else {
    for(const cue of recipe.cues) type(f,cue)
    credits(f,recipe)
  }
}
function proof(id,recipe,f,kind='cover') {
  const ff=['-v','error','-threads','2','-i','media/'+id+'-picture.mp4','-vf','select=eq(n\\,'+f+')','-frames:v','1','-f','rawvideo','-pix_fmt','rgba','-']
  const frame=execFileSync('ffmpeg',ff,{maxBuffer:9e6})
  const plate=createCanvas(W,H),c=plate.getContext('2d'),px=c.createImageData(W,H)
  px.data.set(frame);c.putImageData(px,0,0)
  draw(recipe,f,kind==='cover');c.drawImage(canvas,0,0)
  const name = kind==='cover'? id+'.jpg':id+'-'+f+'.jpg'
  fs.writeFileSync(path.join(saveDir,name),plate.toBuffer('image/jpeg',94))
}
async function render(id,recipe) {
  const out=path.join(saveDir,id+'.mp4')
  // The first stream is the picture. Draw the type as a full-resolution alpha layer.
  const cmd=['-nostdin','-loglevel','error','-y','-filter_complex_threads','2',
    '-threads','2','-i','media/'+id+'-picture.mp4',
    '-f','rawvideo','-framerate','30','-pix_fmt','rgba','-s:v','1080x1920','-i','pipe:0',
    '-i','media/'+id+'-fx.wav',
    '-filter_complex','[0:v]settb=1/30000,setpts=N*1000,setsar=1[pic];[1:v]scale=1080:1920:out_color_matrix=bt709,format=yuva420p[type];[pic][type]overlay=shortest=1,format=yuv420p[v]',
    '-map','[v]','-map','2:a:0','-c:v','libx264','-threads','3','-preset','fast','-crf','15','-maxrate','10100k','-bufsize','12100k',
    '-profile:v','high','-level:v','4.1','-g','45','-bf','0','-r','30','-fps_mode','cfr',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-ar','48000','-ac','2','-c:a','aac','-b:a','192k','-map_metadata','-1',
    '-movflags','+faststart','-video_track_timescale','30000','-t',String(recipe.frames/fps),out]
  const ff=spawn('ffmpeg',cmd,{stdio:['pipe','inherit','inherit']})
  const finished=once(ff,'close')
  for(let f=0;f<recipe.frames;f++) {
    draw(recipe,f)
    const bytes=Buffer.from(g.getImageData(0,0,W,H).data.buffer)
    if (!ff.stdin.write(bytes)) await once(ff.stdin,'drain')
  }
  ff.stdin.end()
  const [status] = await finished
  assert(status===0,'FFmpeg failed')
  assert(fs.statSync(out).size<22e6,'File exceeds 22 MB')
  const info=JSON.parse(execFileSync('ffprobe',['-v','error','-of','json','-show_streams',out]))
  const [video,audio]=info.streams
  assert(video.width===W && video.height===H && video.avg_frame_rate==='30/1' && +video.nb_frames===recipe.frames && video.codec_name==='h264')
  assert(audio.channels===2 && audio.codec_name==='aac' && Math.abs(+audio.duration-recipe.frames/fps)<.03)
  console.log(id,video.nb_frames,'frames,',video.duration,'seconds,',fs.statSync(out).size,'bytes')
}
const options = process.argv.slice(2)
assert(options.every(key=>key==='proof'||Object.hasOwn(recipes,key)), 'Run node render.mjs [proof | one-way | silence]')
for (const [id,recipe] of Object.entries(recipes)) {
  if (options.some(k=>k!=='proof') && !options.includes(id)) continue
  proof(id,recipe,recipe.cover)
  if (options.includes('proof')) {
    for (const f of [...recipe.cues.map(c=>Math.floor((c[0]+c[1])/2)),recipe.logo+40]) proof(id,recipe,f,'still')
  } else await render(id,recipe)
}
