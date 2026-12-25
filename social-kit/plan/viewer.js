'use strict';
(() => {
  const {posts}=campaign;
  let slides = [];
  const $ = id => document.getElementById(id);
  const preview = $('preview');
  const video = $('reel');
  const photoView = $('enlarged');
  const notes = preview.querySelector('.notes');
  let current = 0;
  const films = [...document.querySelectorAll('[data-kind="Reels"]')];
  const next = $('next-reel');
  const start = $('start-reel');
  start.addEventListener('click',()=>{
    video.controls=true;
    video.play().then(()=>video.focus({preventScroll:true})).catch(()=>{
      $('feedback').textContent='Use the player controls or save the MP4 to watch the film.';
    });
    start.hidden=true;
  });
  let reelIndex = -1, entry = '', landing = false;
  next.addEventListener('click', () => {
    films[(reelIndex+1) % films.length].click();
  });
  function fromAddress(){
    const film = films.find(card=>'#'+card.dataset.item===location.hash);
    if(!film)return;
    entry = '#posts';
    landing = true;
    film.click();
    landing = false;
  }
  addEventListener('hashchange',fromAddress);
  addEventListener('DOMContentLoaded',fromAddress);
  const download = (id, file) => {
    $(id).setAttribute('href',file);
    $(id).setAttribute('download',file.split('?')[0]);
  };
  function changePhoto(number) {
    current = (number + slides.length) % slides.length;
    const [file, name, text] = slides[current];
    $('slide').src = $('full-size').src = file;
    $('slide').alt = $('full-size').alt = $('alt-text').textContent = text;
    $('photo-name').textContent = $('position').textContent = (current + 1) + ' of ' + slides.length + ' · ' + name;
    $('zoom-in').setAttribute('aria-label', 'Enlarge photo. ' + text);
    $('single').setAttribute('aria-label','Save this photo, ' + name);
    download('single',file);
    $('feedback').textContent = '';
    resetLabel(preview.querySelector('[data-copy="alt-text"]'));
  }
  for(const trigger of document.querySelectorAll('[data-play]')){
    trigger.addEventListener('click',()=>document.querySelector('[data-item="'+trigger.dataset.play+'"]').click())
  }
  for (const card of document.querySelectorAll('[data-item]')) {
    card.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || !preview.showModal) return;
      event.preventDefault();
      const key = card.dataset.item;
      const post=posts[key], album=!post.reel;
      slides=post.slides;
      next.hidden=album;
      start.hidden=album||!landing;
      video.controls=!landing;
      start.setAttribute('aria-label','Play '+post.title);
      if(!album){
        if(!landing&&!preview.open)entry=location.hash;
        reelIndex=films.indexOf(card);
        next.setAttribute('aria-label','Next film, '+posts[films[(reelIndex+1)%films.length].dataset.item].title);
        history.replaceState(null,'','#'+key);
      }
      const single=slides.length===1;
      preview.classList.toggle('cinemascope',!!post.wide);
      preview.classList.toggle('vertical-photo',post.story);
      $('piece-title').textContent=post.title;
      $('format').textContent=post.format+' · '+(post.reel?'MP4':post.wide?'JPG · 3840 × 1600':post.story?'JPG · 1080 × 1920':'JPG · 1080 × 1350');
      $('feedback').textContent='';
      $('purpose').textContent=post.why;
      $('hint').textContent=post.wide?'Save one full-width image or unzip the set.':!album?'Upload the MP4 and use the cover as an optional thumbnail.':single?'':'Unzip the set. Select photos 01 to 05 in order.';
      $('hint').hidden=!$('hint').textContent;
      $('networks').replaceChildren();
      $('capname').textContent=post.story?'Story text':'Caption';
      for (const [platform,caption] of Object.entries(post.captions)){
        const choice=document.createElement('button');choice.type='button';
        choice.textContent=platform;
        choice.addEventListener('click',()=>{
          for (const el of $('networks').children)el.setAttribute('aria-pressed',String(el===choice))
          $('caption').textContent=caption;
          resetLabel(preview.querySelector('[data-copy="caption"]'));
          $('feedback').textContent='';
          $('guide-note').textContent=platform==='Instagram'&&post.link?'Check the sample or purchase link on your profile before using this caption.':platform==='TikTok'?'Use the self-promotion disclosure when posting your book on TikTok.':platform==='Facebook'&&post.link?'The copy uses a plain US store link. For order tracking, replace it with your own tagged link.':'';
        });
        $('networks').append(choice);
      }
      $('networks').firstChild.click();
      preview.querySelector('.copylinks').open=false;
      download('download',card.getAttribute('href'));
      $('download').querySelector('span').textContent=post.reel?'Download reel':single?'Save image':post.wide?'Save all four (ZIP)':'Save all five (ZIP)';
      $('photos').hidden=$('description').hidden=!album;
      $('single').hidden=single||!album;
      $('photo-nav').hidden=single;
      photoView.querySelector('.strip-controls').hidden=single;
      video.hidden=$('poster').hidden=album;
      if (album) {
        changePhoto(0);
      } else {
        video.setAttribute('aria-label', $('piece-title').textContent + ' reel');
        download('poster',card.querySelector('img').getAttribute('src'));
        video.setAttribute('aria-description',post.alt);
        video.poster = card.querySelector('img').src;
        video.src = card.href;
      }
      if(!preview.open)preview.showModal();
      preview.scrollTop = notes.scrollTop = 0;
      if (!album && !landing) video.play().catch(() => {
        if (preview.open && !video.hidden && video.error) $('feedback').textContent = 'This browser could not play the reel. Download the MP4 to open it on your device.';
      });
    });
  }
  const timers = new Map();
  function resetLabel(button) {
    clearTimeout(timers.get(button));
    button.textContent = button.dataset.copy === 'caption' ? 'Copy caption' : 'Copy alt text';
  }
  const copies = preview.querySelectorAll('[data-copy]');
  copies.forEach(button => {
    button.addEventListener('click',async () => {
      const source = $(button.dataset.copy);
      $('feedback').textContent = '';
      try {
        await navigator.clipboard.writeText(source.textContent);
      } catch {
        const selection = window.getSelection();
        const range = document.createRange();
        source.focus({ preventScroll: true });
        range.selectNodeContents(source);
        selection.removeAllRanges();
        selection.addRange(range);
        let copied = false;
        try { copied = document.execCommand('copy'); } catch {}
        if (!copied) {
          $('feedback').textContent = 'Text selected. Use Copy on your device to save it.';
          source.scrollIntoView({block:'nearest'});
          return;
        }
        selection.removeAllRanges();
        button.focus({ preventScroll:true });
      }
      resetLabel(button);
      button.textContent = 'Copied';
      timers.set(button, setTimeout(() => resetLabel(button),2400));
    });
  });
  $('dismiss').addEventListener('click',()=>preview.close());
  preview.addEventListener('close',()=>{
    if(reelIndex!==-1&&location.hash==='#'+films[reelIndex].dataset.item){
      history.replaceState(null,'',location.pathname+location.search+entry);
    }
    start.hidden=true;
    reelIndex=-1;
    video.pause();
    video.removeAttribute('src');
    video.removeAttribute('poster');
    video.load();
    copies.forEach(resetLabel);
  });
  preview.addEventListener('click',event=>{
    if (event.target === preview) {
      const {top,bottom,left,right} = preview.getBoundingClientRect();
      if (event.clientY<top || event.clientY>bottom || event.clientX<left || event.clientX>right) preview.close();
    }
  });
  document.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click',() => changePhoto(current + Number(b.dataset.step))));
  document.addEventListener('keydown',event => {
    if (!preview.open || $('photos').hidden || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
      event.preventDefault();
      changePhoto(current + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  $('close-photo').addEventListener('click',() => photoView.close());
  for (const area of [$('zoom-in'),$('full-size')]) {
    let point;
    let finish = -Infinity;
    area.addEventListener('touchstart', e => {
      point = e.touches.length === 1 ? e.touches[0] : null;
    },{ passive:true });
    area.addEventListener('touchcancel', () => { point = null; }, {passive:true});
    area.addEventListener('touchend', e => {
      if (!point || e.touches.length || e.changedTouches.length!==1) return;
      const dx = e.changedTouches[0].clientX-point.clientX;
      const dy = e.changedTouches[0].clientY-point.clientY;
      point = null;
      if (Math.abs(dx) < 42 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
      finish = performance.now();
      changePhoto(current+(dx<0?1:-1));
    }, {passive:true});
    area.addEventListener('click',() => {
      if (performance.now() - finish < 350) return;
      if (photoView.open) photoView.close(); else photoView.showModal();
    });
  }
})();
