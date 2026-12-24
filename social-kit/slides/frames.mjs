// Work against the self-contained UHD playlist in either edition.
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { execFileSync } from 'node:child_process'
import { loadImage } from '@napi-rs/canvas'
export function film(dir) {
  const source = join(dir, 'stream/uhd')
  const list = readFileSync(join(source, 'list.m3u8'), 'utf8')
  const init = readFileSync(join(source, 'init.mp4'))
  let end = 0
  const parts = Array.from(list.matchAll(/#EXTINF:([.\d]+),\s+(\d+\.m4s)/g), ([, seconds, filename]) => {
    const start=end
    end+=Math.round(Number(seconds)*24)
    return { filename, start, end }
  })
  if(end!==2304) throw Error('Please confirm the shot positions in this edition.')
  return async (n,w=3840) => {
    const { filename,start } = parts.find(p=>p.end>n)
    const raw=execFileSync('ffmpeg',[
      '-nostdin','-v','error','-threads','2','-filter_threads','1','-i','pipe:0',
      '-vf', 'select=eq(n\\,'+(n-start)+'),crop=3840:1600:0:280,scale='+w+':'+Math.round(w*1600/3840)+':in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24',
      '-fps_mode','passthrough','-c:v','png','-f','image2pipe','pipe:1'
    ],{input:Buffer.concat([init,readFileSync(join(source,filename))]),maxBuffer:32e6})
    return loadImage(raw)
  }
}
