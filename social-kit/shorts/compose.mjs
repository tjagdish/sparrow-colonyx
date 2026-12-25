/** Assemble two 16-second films from the supplied silent crops or a new 24 fps master.
 * Each entry is [first source frame, length, crop center X, width].
 * All original numbers reference the 3840 by 2160 release. No score is read.
 */
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {strict as assert} from 'node:assert'
process.chdir(path.dirname(fileURLToPath(import.meta.url)))
export const reels={
 'four-names':[[1033,100,2150,3330],[960,64,1610,900],[1272,72,1776,900],[1472,64,1840,900],[1792,84,2000,900]],
 'inside-job':[[876,44,1880,900],[920,40,1720,900],[832,44,1860,900],[1536,64,1930,900],[712,48,1920,900],[1600,60,1910,900],[1792,84,1600,900]]
}
export const work=path.resolve(process.env.SPARROW_WORK||'work')
export const master=process.env.SPARROW_MASTER ? path.resolve(process.env.SPARROW_MASTER) : null
export const ff=(...args)=>execFileSync('ffmpeg',['-v','error','-nostdin','-y',...args],{stdio:'inherit'})
fs.mkdirSync(work,{recursive:true});fs.mkdirSync('media',{recursive:true})
export function compose(id){
 const cuts=reels[id]
 if(master)assert(fs.existsSync(master),'Check the path in SPARROW_MASTER.')
 assert(cuts.reduce((s,c)=>s+c[1],0)===384)
 for(const [i,[head,n,x,w]] of cuts.entries()){
  if(!master){
   const clip=path.join('media','crop-'+[head,n,x,w].join('-')+'.mp4')
   assert(fs.existsSync(clip),'Missing '+clip+'. Set SPARROW_MASTER to recut from a 4K MP4.')
   fs.copyFileSync(clip,path.join(work,id+'-'+i+'.mp4'))
   continue
  }
  const h=w===900?1920:520
  const filter='crop='+w+':1600:'+(x-w/2)+':280,scale=1080:'+h+':flags=lanczos+accurate_rnd,pad=1080:1920:0:'+(h===1920?0:734)+':black,setsar=1'
  ff('-ss',String(head/24),'-threads','2','-i',master,'-map','0:v','-an','-filter_threads','1','-vf',filter,'-frames:v',String(n),'-c:v','libx264','-threads','3','-crf','10','-preset','veryfast','-bf','0','-g','36','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000',path.join(work,id+'-'+i+'.mp4'))
 }
 const list=path.join(work,id+'.txt')
 fs.writeFileSync(list,cuts.map((_,i)=>"file '"+id+"-"+i+".mp4'").join('\n'))
 ff('-f','concat','-safe','1','-i',list,'-c','copy','-map_metadata','-1',path.join(work,id+'.mp4'))
}
/** Optional authoring step. Re-rendering uses the included effects WAVs. */
function editFx(id){
 const source=process.env.SPARROW_FX
 const crops=id==='four-names'?[[392,100,4],[960,64,-2],[1272,72,-3],[1472,64,6],[1792,84,2]]:[[876,84,-1],[832,44,-5],[1536,64,-1],[712,48,1],[1600,60,-4],[1792,84,-1]]
 const sequence=crops.map(([start,n,db],i)=>{
   const end=i===crops.length-1?1.45:.065
   return '[0:a]aresample=48000,atrim=start_sample='+start*2000+':end_sample='+(start+n)*2000+',asetpts=PTS-STARTPTS,afade=t=in:d=0.045,afade=t=out:st='+(n/24-end)+':d='+end+',volume='+db+'dB[s'+i+']'
 }).join(';')+';'+crops.map((_,i)=>'[s'+i+']').join('')+'concat=n='+crops.length+':v=0:a=1,loudnorm=I=-16:TP=-1.7:LRA=9,aresample=48000,volume='+(id==='inside-job'?1.5:0)+'dB,apad,atrim=end_sample=768000[out]'
 ff('-i',source,'-filter_complex',sequence,'-map','[out]','-ar','48000','-ac','2','-c:a','pcm_s16le','-map_metadata','-1','media/'+id+'-fx.wav')
}
if(process.argv[1] && path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 for(const id of Object.keys(reels)){
  if(process.env.SPARROW_FX)editFx(id)
  compose(id)
  ff('-i',path.join(work,id+'.mp4'),'-vf','fps=2,scale=180:320,tile=8x4','-frames:v','1','-q:v','2',path.join(work,id+'-raw.jpg'))
 }
}
