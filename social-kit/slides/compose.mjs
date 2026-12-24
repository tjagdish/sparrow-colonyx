// Requires the reader site, Node 20+, FFmpeg and Info-ZIP.
import { createCanvas, loadImage, GlobalFonts } from '@napi-rs/canvas'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'
import { resolve, dirname, join } from 'node:path'
import { mkdirSync, writeFileSync, readFileSync, rmSync, mkdtempSync, utimesSync, copyFileSync, existsSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { stories } from './design.mjs'
import { film } from './frames.mjs'

const require = createRequire(import.meta.url)
const {decompress}=require('wawoff2')
const base=dirname(fileURLToPath(import.meta.url))
const site=resolve(process.env.SPARROW_SITE || join(base,'../../site'))
const proof=process.argv.includes('--proof')
const dest=resolve(process.env.SLIDE_OUT || join(base,'export'))
const outDir=proof?join(base,'work'):dest
mkdirSync(outDir,{recursive:true})
const temp=mkdtempSync(join(outDir,'.export-'))
const face=[]
for(const [file,family] of [['news','BookSerif'],['dm','BookSans']]){
  const font=Buffer.from(await decompress(readFileSync(join(site,'fonts',file+'.woff2'))))
  face.push(GlobalFonts.register(font,family))
}
const media=file=>loadImage(join(site,'media',file))
const [cover,bird]=await Promise.all(['book.webp','bird.webp'].map(media))
const shot=film(site)
async function photo(file){
  if(typeof file==='string')return media(file)
  const p=join(base,'work','test-'+file+'.png')
  if(proof&&existsSync(p)) return loadImage(p)
  const im=await shot(file)
  if(proof) {
    const cc=createCanvas(im.width,im.height)
    cc.getContext('2d').drawImage(im,0,0)
    writeFileSync(p,cc.toBuffer('image/png'))
  }
  return im
}
const W=1080,H=1350
const sheet=createCanvas(1420,730),demo=sheet.getContext('2d')
demo.fillStyle='#1b1e21';demo.fillRect(0,0,sheet.width,sheet.height)
const offWhite='#fffaf0',paper='#f5f0e6',ink='#182326'
const posts={}
function plane(g,img,x,y,w,h,cx=.5,cy=.5) {
  const scale=Math.max(w/img.width,h/img.height)
  const sw=w/scale,sh=h/scale
  const ix=Math.min(img.width-sw, Math.max(0,cx*img.width-sw/2))
  const iy=Math.min(img.height-sh, Math.max(0,cy*img.height-sh/2))
  g.imageSmoothingEnabled=true
  g.imageSmoothingQuality='high'
  g.drawImage(img,ix,iy,sw,sh,x,y,w,h)
}
function block(g,lines,fn,max,side,x,y,lineHeight=1.04) {
  g.font=fn;g.textAlign=side;g.textBaseline='alphabetic'
  for(const line of lines){
    const width=g.measureText(line).width
    if(width>max)throw Error('Line exceeds '+max+' px at '+Math.ceil(width)+' px. Check '+line)
    g.fillText(line,x,y)
    y+=parseFloat(fn)*lineHeight
  }
}
function credit(g,x,y,showBook,inLight,number) {
  g.fillStyle=inLight?ink:offWhite
  if(showBook) {
    const coverHeight=177
    g.save()
    g.shadowColor='rgba(0,0,0,0.35)';g.shadowBlur=18;g.shadowOffsetY=6
    g.drawImage(cover,x,y-124,coverHeight*cover.width/cover.height,coverHeight)
    g.restore()
    block(g,['Sparrow'],'62px BookSerif',575,'left',x+145,y-36)
    block(g,['A novel by Dan English'],'39px BookSans',570,'left',x+145,y+18)
  } else {
    if(!inLight)g.drawImage(bird,x,y-55,82,71)
    block(g,['Sparrow   /   Dan English'],'38px BookSans',560,'left',x+(inLight?0:101),y)
  }
  g.globalAlpha=.91
  block(g,[number+' / 5'],'36px BookSans',155,'right',W-x-(number===5?0:85),y)
  if(number<5) {
    const j=W-x-3,k=y-12
    g.lineWidth=3.3;g.strokeStyle=g.fillStyle
    g.beginPath(); g.moveTo(j-52,k);g.lineTo(j,k);g.moveTo(j-15,k-15);g.lineTo(j,k);g.lineTo(j-15,k+15);g.stroke()
  }
  g.globalAlpha=1
}
function tour(g,img,d,i) {
  const last=i===4,x=76
  const h=[1090,950,1040,972,834][i]
  const line=[870,824,824,824,688][i]
  plane(g,img,0,0,W,h,d.cx,d.cy)
  const wash=g.createLinearGradient(0,0,0,h)
  for(const [p,a]of [[0,.04],[.45,.01],[.66,.25],[.80,.7],[.92,.94],[1,1]]) wash.addColorStop(p,'rgba(6,12,19,'+a+')')
  g.fillStyle=wash;g.fillRect(0,0,W,H)
  g.fillStyle=offWhite
  block(g,d.text,d.size+'px BookSerif',952,'left',x,line,1.025)
  if(d.sub)block(g,d.sub,'51px BookSans',946,'left',x,line+198,1.25)
  credit(g,x,1240,last,false,i+1)
}
function keepsake(g,img,d,i){
  const last=i===4,x=78
  g.fillStyle=paper;g.fillRect(0,0,W,H)
  const h=last?615:712
  plane(g,img,0,0,W,h,d.cx,d.cy)
  g.fillStyle=ink
  const zone=last?409:434
  const y=h+(zone-(d.text.length-1)*d.size*1.038)/2+d.size*.40
  block(g,d.text,d.size+'px BookSerif',959,'center',W/2,y,1.038)
  if(!last){
    g.strokeStyle='rgba(24,35,38,.33)';g.lineWidth=1.6
    g.beginPath();g.moveTo(x,1158);g.lineTo(W-x,1158);g.stroke()
  }
  credit(g,x,1240,last,true,i+1)
}
try{
  let row=0
  for(const [key,story] of Object.entries(stories)){
    const {title,caption,stem,slides}=story,archive=stem+'.zip'
    const post=posts[key]={title,caption,archive,slides:[]}
    for(const [i,d] of slides.entries()){
      const img=await photo(d.file)
      const page=createCanvas(W,H),g=page.getContext('2d')
      if(key==='underground')tour(g,img,d,i)
      else keepsake(g,img,d,i)
      const file=stem+'-0'+(i+1)+'.jpg'
      const jpg=page.toBuffer('image/jpeg',96)
      writeFileSync(join(temp,file),jpg)
      // A fixed UTC timestamp keeps both archives reproducible after checkout.
      utimesSync(join(temp,file),1798045200,1798045200)
      const read=await loadImage(jpg)
      if(read.width!==W||read.height!==H)throw Error('Incorrect output resolution')
      demo.imageSmoothingQuality='high'
      demo.drawImage(read,10+i*282,10+row*357,272,340)
      const alt=[d.alt,[...d.text,...(d.sub??[])].join(' '),'Sparrow by Dan English.'].join(' ')
      post.slides.push([file,d.name,alt])
    }
    const files=post.slides.map(s=>s[0])
    if(!proof){
      execFileSync('zip',['-0','-X','-q',archive,...files],{cwd:temp,env:{...process.env,TZ:'UTC',COPYFILE_DISABLE:'1'}})
      execFileSync('unzip',['-tq',archive],{cwd:temp})
    }
    for(const x of proof?files:[...files,archive]) copyFileSync(join(temp,x),join(outDir,x))
    row++
  }
  if(proof)writeFileSync(join(outDir,'proof.jpg'),sheet.toBuffer('image/jpeg',98))
  const json=JSON.stringify(posts,null,2)+'\n'
  writeFileSync(join(proof?outDir:dirname(dest),'posts.json'),json)
  console.log('Checked '+Object.keys(posts).length+' five-card stories.')
} finally{rmSync(temp,{recursive:true,force:true})}
