// Re-cut the carousel from the 24 fps 3840 × 2160 distribution master.
// Run from the repository root with Node 20+, FFmpeg and Info-ZIP on PATH.
// node social-kit/gallery/carousel.mjs site/stream/uhd/list.m3u8 review/photos
import { execFileSync } from 'node:child_process';
import { mkdirSync, readFileSync, mkdtempSync, rmSync, writeFileSync, copyFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';

const input = resolve(process.argv[2] ?? 'site/stream/uhd/list.m3u8');
const dest = resolve(process.argv[3] ?? 'review/photos');
const fps = 24;
// Optional fourth argument creates the full-width album instead of the portrait set.
const wide = process.argv[4] === '--wide';
if(process.argv[4] && !wide) throw Error('Use --wide or omit the final argument.');
const widescreen = [1484,1591,1650,1884].map((frame,i)=>[frame,0,'Sparrow-Orbit-0'+(i+1)+'.jpg']);
const frames = wide ? widescreen : [
  // Frame index (zero based), left edge of the 1280 × 1600 crop, output name
  [379, 808, 'Sparrow-01-Manhattan.jpg'],
  [394, 1450, 'Sparrow-02-New-Mexico.jpg'],
  [915, 1450, 'Sparrow-03-Convoy.jpg'],
  [1364, 1292, 'Sparrow-04-Liftoff.jpg'],
  [1745, 1030, 'Sparrow-05-Night-Sky.jpg']
];
const credits = 2100;
const packageName = wide ? 'Sparrow-Orbit.zip' : 'Sparrow-Carousel.zip';
const source = dirname(input);
const list = readFileSync(input, 'utf8');
if (!list.includes('#EXT-X-INDEPENDENT-SEGMENTS') || !list.includes('#EXT-X-MAP:URI="init.mp4"')) {
  throw Error('Expected the included UHD VOD media playlist.');
}
const init = readFileSync(join(source, 'init.mp4'));
let end = 0;
const parts = Array.from(list.matchAll(/#EXTINF:([.\d]+),\s+(\d+\.m4s)/g), ([, sec, name]) => {
  const start = end;
  end += Math.round(Number(sec) * fps);
  return { name, start, end };
});
if (end !== 2304) throw Error('Check the frame numbers for this edit before using this recipe.');
mkdirSync(dest, { recursive: true });
const scratch = mkdtempSync(join(dest, '.photos-'));
function ffmpeg(...args) {
  execFileSync('ffmpeg', ['-nostdin','-v','error','-y','-threads','2','-filter_threads','1','-filter_complex_threads','1',...args], { cwd:scratch, stdio:'inherit' });
}
function plate(n, rect, size, filename) {
  const part = parts.find(p => p.end > n);
  const bytes = Buffer.concat([init,readFileSync(join(source,part.name))]);
  writeFileSync(join(scratch,'segment.mp4'), bytes);
  const filters = [
    'select=eq(n\\,' + (n-part.start) + ')',
    'crop=' + rect,
    'scale=' + size + ':in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd+full_chroma_int',
    'format=rgb24'
  ];
  if (wide) {
    const full = [filters[0],'crop=3840:1600:0:280',
      'scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=full:flags=accurate_rnd+full_chroma_int',
      'format=yuvj444p'];
    ffmpeg('-i','segment.mp4','-frames:v','1','-vf',full.join(','),'-q:v','1','-map_metadata','-1',filename);
    return;
  }
  // Recover contrast below the smoke in the city frame.
  if (n === 379) filters.push("curves=m='0/0 0.16/0.068 0.38/0.345 0.68/0.715 1/1'");
  ffmpeg('-i','segment.mp4','-frames:v','1','-vf',filters.join(','),filename);
}
const jpeg = ['-frames:v','1','-q:v','2','-vf','scale=out_color_matrix=bt601:out_range=pc:flags=accurate_rnd,format=yuvj444p'];
try {
  for (const [n,x,filename] of frames) {
    if(wide){plate(n,null,null,filename);continue;}
    plate(n,'1280:1600:' + x + ':280','1080:1350','plate.png');
    let image = 'plate.png';
    if (n === frames.at(-1)[0]) {
      // Reuse the actual film lettering. Place its star field over the
      // dim upper sky and ease back to the original exposure above the horizon.
      plate(credits,'2840:1560:500:300','988:542','title.png');
      const grade = [
        '[0:v]format=gbrp[sky]',
        '[1:v]pad=1080:1350:46:65:color=black,format=gbrp[credit]',
        "[sky][credit]blend=all_expr='min(255,A*clip((Y-340)/480,0.23,1)+B*clip((B-8)/20,0,1)*clip(min(X-46,1034-X)/63,0,1)*clip(min(Y-65,607-Y)/57,0,1))',format=rgb24"
      ];
      ffmpeg('-i','plate.png','-i','title.png','-filter_complex',grade.join(';'),'-frames:v','1','poster.png');
      image = 'poster.png';
    }
    ffmpeg('-i',image,...jpeg,filename);
  }
  const files = frames.map(f=>f[2]);
  execFileSync('zip',['-X','-0','-q',packageName,...files],{cwd:scratch});
  execFileSync('unzip',['-tq',packageName],{cwd:scratch});
  for (const file of [...files,packageName]) copyFileSync(join(scratch,file),join(dest,file));
  console.log('Wrote ' + files.length + ' photographs and ' + packageName);
} finally {
  rmSync(scratch,{ recursive:true, force:true });
}
