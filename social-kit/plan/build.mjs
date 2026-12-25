import {posts,store,groups,weeks} from './posts.mjs'
import {letters} from './letters.mjs'
import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
import path from 'node:path'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const out=process.argv[2]||'../gallery/export'
fs.mkdirSync(out,{recursive:true})
const read=f=>fs.readFileSync(f,'utf8')
const save=(f,data)=>fs.writeFileSync(path.join(out,f),data)
const esc=s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const rows=o=>Object.entries(o)
const each=(o,fn)=>o.map(fn).join('\n')
const icon=k=>'<svg aria-hidden="true"><use href="#s-'+k+'"/></svg>'
const tabs=[['posts','Posts'],['strategy','Strategy'],['calendar','Calendar'],['measure','Results']]
const links=each(rows(store),([name,url])=>`<a target="_blank" rel="noreferrer" href="${url}">${name}</a>`)
const header=`<header id="mast">
<a href="index.html" class="brand" aria-label="ColonyX home">Colony<span>X</span></a>
<nav aria-label="Social media">${each(tabs,([key,title])=>`<a href="#${key}" data-tab="${key}">${title}</a>`)}</nav>
<a class="btn small rim" href="index.html">Back to Sparrow</a></header>`
const lead=`<div class="splash opener"><div class="bound"><h1>Finding readers<br>for Sparrow</h1>
<p>Mom’s due home in fourteen days. We leave in four. What should Dad tell her?</p>
<div class="buttons"><button class="btn light" data-play="four-names">${icon('play')}Play Four names</button><a class="btn rim" href="Sparrow-Reels.zip" download>Save four films (ZIP)</a></div></div></div>`
const filters=['All','Reels','Carousels','Photos','Stories']
const grid=each(groups,([group,title,desc])=>`<section class="shelf" id="shelf-${group}"><h2>${title}</h2><p>${desc}</p><div class="pieces">
${each(rows(posts).filter(([,v])=>v.group===group),([key,p])=>{
 const kind=p.reel?'Reels':p.story?'Stories':p.slides.length>1?'Carousels':'Photos'
 const action=p.reel?'Play':p.slides.length>1?'Browse':'Open'
 return `<a class="piece type-${kind}${p.wide?' wide':''}" href="${p.href}${p.reel?'?v=3':''}" data-kind="${kind}" data-item="${key}" aria-label="${action} ${p.title}, ${p.format}" aria-haspopup="dialog"><div class="art"><img src="${p.thumb}${p.reel?'?v=3':''}" alt="${esc(p.alt)}" loading="${group==='meet'?'eager':'lazy'}">${p.wide?each(p.slides.slice(1,3),s=>'<img loading="lazy" alt="" src="'+s[0]+'">'):""}</div>
<div class="piece-name"><div><h3>${p.title}</h3><p>${p.format}</p></div><span class="badge">${icon(p.reel?'play':p.slides.length>1?'pics':'expand')}</span></div></a>`
})}</div></section>`)
const gallery=lead+`<div class="bound"><div class="filterbar"><h2>Post library</h2><div class="filter" role="group" aria-label="Filter by format">${each(filters,(f,i)=>`<button data-filter="${f}" aria-pressed="${!i}">${f}</button>`)}</div></div>
<div class="grid">${grid}</div><div class="last"><a href="#calendar" class="btn light">View the calendar</a><button data-sheet="copy" class="btn rim">Save all captions</button></div></div>`
const calendar=`<div class="splash schedule-title"><div class="bound"><h1>Four weeks of posts</h1><p>Start on any Tuesday. Open a post for the artwork and caption. Add Thursday if you have time for a third post.</p><button class="btn light" data-sheet="calendar">Download calendar</button></div></div><div class="bound schedule">
<p class="callout">Use Tuesday and Sunday for a lighter schedule. Try Facebook first, then reuse the strongest ideas on Instagram. The two Stories are optional.</p>
${each(weeks,([name,note,ids],i)=>`<section><div class="week"><h2>Week ${i+1}</h2><p>${name}</p></div><div class="dates">${each(ids,(id,j)=>`<button data-play="${id}"><img loading="lazy" src="${posts[id].thumb}" alt=""><span><b>${posts[id].title}</b>${['Tuesday','Thursday','Sunday'][j]} · ${posts[id].format}</span>${icon(posts[id].reel?'play':'expand')}</button>`)}<p>${i===0?'On Wednesday try <button data-play="poll">The vote</button>. On Thursday use <button data-play="sample">The sample link</button>. ':''}${note}</p></div></section>`)}
<p class="journey"><a href="#measure">Compare results</a> · <a href="#strategy">Plan next month</a></p></div>`
const strategy=read('strategy.html').replace('{{stores}}',links).replace('{{letters}}',each(letters,([t,copy],i)=>`<details class="letter"><summary>${t}</summary><p id="letter-${i}" tabindex="-1">${esc(copy)}</p><button class="textbtn" data-draft="letter-${i}">Copy draft</button></details>`))
const measure=read('measure.html').replace('{{inputs}}',each(['Four names','Mile 208'],(name,i)=>`<fieldset><legend>${name}</legend>${each(['Reach','Store clicks','Attributed orders'],(label,j)=>`<label>${label}<input inputmode="numeric" min="0" step="1" type="number" name="f${i}${j}" aria-label="${name} ${label}" placeholder="—"></label>`)}<output id="rates-${i}"></output></fieldset>`))
let base=read('base.html')
const start=base.slice(0,base.indexOf('<header')).replace('Skip to gallery','Skip to content').replace('Two short films and nine stills from the world of Sparrow by Dan English.','A marketing plan, publishing calendar and social posts for Sparrow by Dan English.')
const modal=base.slice(base.indexOf('<dialog')).replace('<div class="strip-controls">','<div class="strip-controls" id="photo-nav">').replace('<section class="caption">','<p id="purpose"></p><section class="caption"><div class="choices" id="networks" role="group" aria-label="Caption options"></div>').replace('<h3>Caption</h3>','<h3 id="capname">Caption</h3>').replace('<p id="feedback"','<p id="guide-note"></p><p id="feedback"').replace('<p id="feedback"',`<details class="copylinks"><summary>Store links</summary><p>Open a format or copy its US link.</p>${each(rows(store),([name,url])=>`<div><a href="${url}" target="_blank" rel="noreferrer">${name}</a><button class="textbtn" data-url="${url}" aria-label="Copy ${name} link">Copy link</button></div>`)}</details><p id="feedback"`)
const html=start+header+'<main id="main">'+each(tabs,([key,title],i)=>`<div id="${key}" data-page="${key}" ${i?'hidden':''} aria-label="${title}">${[gallery,strategy,calendar,measure][i]}</div>`)+`<noscript>Turn on JavaScript for captions, the plan and slide previews. The post links open the artwork directly.</noscript><footer class="bound"><a href="index.html">Watch the trailer</a><a href="guide.html">Book club guide</a><a href="press.html">Press kit</a><span>© 2026 Dan English</span></footer></main>`+modal
save('social.html',html.replaceAll('media/mark.png','media/icon.webp').replace('type="image/png"','type="image/webp"'))
save('social.css',read('base.css')+'\n'+read('campaign.css'))
save('social.js',"'use strict';\nconst campaign="+JSON.stringify({posts,weeks})+';\n'+read('viewer.js')+'\n'+read('tools.js'))
console.log('Built',Object.keys(posts).length,'posts and',letters.length,'drafts in',out)
