// Typographic layouts over the supplied author, cover and film photography.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas')
const {decompress}=require('wawoff2')
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('export',{recursive:true})
const faces=[]
for (const [name,font] of [['news','BookNews'],['dm','BookDM']]) faces.push(GlobalFonts.register(Buffer.from(await decompress(fs.readFileSync('../../site/fonts/'+name+'.woff2'))),font))
const [book,sky,photo,farm,city,night,birds,desert]=await Promise.all(['cover.png','stars','dan','clover','ny','story-earth.webp','birds','desert'].map(f=>loadImage(f.includes('.')?f:'../../site/media/'+f+'.webp')))
const ivory='#f8f4e9', ink='#151c20'
let g,c,h
function start(height=1350){h=height;c=createCanvas(2160,2*h);g=c.getContext('2d');g.scale(2,2);g.imageSmoothingQuality='high';g.fillStyle=ink;g.fillRect(0,0,1080,h)}
function art(img,y=0,H=h,x=.5,t=.5){
 const s=Math.max(1080/img.width,H/img.height),w=img.width*s,v=img.height*s
 g.save();g.beginPath();g.rect(0,y,1080,H);g.clip();g.drawImage(img,x*(1080-w),y+t*(H-v),w,v);g.restore()
}
function veil(a,b,...stops){
 const l=g.createLinearGradient(0,a,0,b)
 for(const [p,color]of stops) l.addColorStop(p,color)
 g.fillStyle=l;g.fillRect(0,0,1080,h)
}
function words(lines,y,size,dy,fill=ivory,font='BookNews',x=540,align='center'){
 g.textAlign=align;g.fillStyle=fill;g.font=size+'px '+font
 for(const line of lines){let w=g.measureText(line).width;if(w>1000||(align=='left'&&w>1032-x))throw Error(line+' at '+w)
 g.fillText(line,x,y);y+=dy}
}
const proof=createCanvas(6*280,500),ctx=proof.getContext('2d')
let i=0
function save(key){
 const p=createCanvas(1080,h),j=p.getContext('2d')
 j.imageSmoothingQuality='high';j.drawImage(c,0,0,1080,h)
 fs.writeFileSync('export/Sparrow-'+key+'.jpg',p.encodeSync('jpeg',95))
 ctx.drawImage(p,280*i++,0,274,274*h/1080)
}
start()
art(sky,0,h,.26);veil(0,h,[0,'#070c1480'],[.45,'#070c1407'],[1,'#02060ce8'])
g.save();g.shadowColor='#000c';g.shadowBlur=68;g.shadowOffsetY=25;g.drawImage(book,215,44,650,975);g.restore()
words(['Would you leave Earth','without her?'],1123,80,90)
save('Read')
start()
art(city,503,847,.18)
veil(0,h,[0,'#ece7dd'],[.38,'#ece7dd'],[.50,'#ece7dddb'],[.72,'#ece7dd00'],[1,'#07132380'])
words(['“The ever-increasing','tension and intrigue','are exceptional.”'],163,88,100,ink)
words(['BlueInk Review   ·   Starred review'],468,36,0,ink,'BookDM')
words(['Sparrow by Dan English'],1247,53,0)
save('Review')
start()
art(farm,0,1030,.435)
veil(0,h,[0,'#00000000'],[.34,'#051e0d00'],[.674,'#101e18c0'],[.762,'#101e18'],[1,'#0b1614'])
words(['What would you grow','just because you','missed it?'],875,89,97)
words(['Sparrow by Dan English'],1222,36,0,ivory,'BookDM')
save('Clover')
start()
g.fillStyle='#f4ebda';g.fillRect(0,0,1080,h)
art(photo,0,808,.77,.52)
words(['How do you keep a city','breathing underground?'],961,79,88,ink,'BookNews',64,'left')
words(['Dan English'],1187,47,0,ink,'BookDM',64,'left')
words(['Electrical engineer and author of Sparrow'],1251,35,0,ink,'BookDM',64,'left')
save('Engineer')
start(1920)
art(desert,315,1310,.51);veil(0,h,[0,'#0f1118'],[.166,'#0f1118'],[.45,'#151b2290'],[.6,'#0c0c1100'],[.84,'#0b0c10'],[1,'#0b0c10'])
words(['The ship is leaving.','Your wife isn’t back.','Do you take the kids?'],393,84,102)
words(['Sparrow by Dan English'],1219,49,0)
save('Poll')
start(1920)
art(night,0,h,.43);veil(0,h,[0,'#00040b90'],[.6,'#010a1994'],[.8,'#020815ee'],[1,'#020815ff'])
g.save();g.shadowColor='#000c';g.shadowBlur=65;g.drawImage(book,198,210,684,1026);g.restore()
words(['Read the opening pages.'],1310,73,0)
save('Sample')
if(process.argv.includes('--proof'))fs.writeFileSync('proof.jpg',proof.encodeSync('jpeg',91))
