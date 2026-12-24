import {execFileSync} from 'node:child_process'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import path from 'node:path'
import {strict as assert} from 'node:assert'
process.chdir(path.dirname(fileURLToPath(import.meta.url)))
const folder=process.env.SHORT_OUT||'export'
const ids=process.argv.length>2?process.argv.slice(2):['four-names','inside-job']
fs.mkdirSync('work',{recursive:true})
const run=(cmd,args)=>execFileSync(cmd,args,{encoding:'utf8',maxBuffer:4e6})
for(const name of ids){
 const file=path.join(folder,name+'.mp4'),poster=path.join(folder,name+'.jpg')
 const probe=f=>JSON.parse(run('ffprobe',['-v','error','-show_streams','-of','json',f])).streams
 const [v,a]=probe(file),[p]=probe(poster)
 assert(v.width===1080&&v.height===1920&&v.avg_frame_rate==='30/1'&&v.pix_fmt==='yuv420p'&&v.codec_name==='h264')
 assert(+v.nb_frames===480&&+v.duration===16&&a.channels===2&&a.codec_name==='aac'&&+a.duration===16)
 assert(p.width===1080&&p.height===1920&&p.codec_name==='mjpeg')
 const packets=JSON.parse(run('ffprobe',['-v','error','-show_packets','-select_streams','v','-show_entries','packet=pts_time','-of','json',file])).packets
 assert(packets.length===480&&packets.every(({pts_time},i)=>Math.abs(+pts_time-i/30)<1e-6))
 const bytes=fs.statSync(file).size
 assert(bytes<20e6)
 const all=fs.readFileSync(file)
 assert(all.indexOf('moov')<all.indexOf('mdat'))
 const sums=run('ffmpeg',['-v','error','-xerror','-threads','2','-i',file,'-an','-vf','scale=180:320:flags=area,format=gray','-f','framemd5','-']).split('\n').filter(l=>l.match(/^0,/)).map(l=>l.split(',').pop().trim())
 assert(sums.length===480)
 let streak=0,max=0
 sums.forEach((hash,i)=>{streak=(i&&sums[i-1]===hash)?streak+1:1;max=Math.max(streak,max)})
 assert(max<=3,'Check repeated video frames in '+name)
 run('ffmpeg',['-v','error','-y','-threads','2','-i',file,'-vf','fps=2,scale=180:320,tile=8x4','-frames:v','1','-q:v','2','work/'+name+'-review.jpg'])
 const loud=run('ffmpeg',['-v','error','-xerror','-i',file,'-vn','-af','ebur128=metadata=1:peak=true,ametadata=print:file=-','-f','null','-'])
 const level=+loud.match(/^lavfi.r128.I=.+/gm).at(-1).split('=')[1]
 const peak=Math.max(...loud.match(/^lavfi.r128.true_peak=.+/gm).map(l=>+l.split('=')[1]))
 assert(peak<1&&level>=-20&&level<=-14)
 console.log(name,bytes,'bytes, 480 decoded frames, poster, timing and format verified. Longest run',max,'frames. Audio',level,'LUFS, peak',(20*Math.log10(peak)).toFixed(2),'dBTP.')
}
