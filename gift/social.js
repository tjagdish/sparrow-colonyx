'use strict';
(() => {
  const posts = {
    silence: {
      format: '12 seconds · MP4 · 1080 × 1920',
      caption: 'Three years underground and you’ve learned to sleep through the hum of the air vents. Then one morning the hum stops. How long would it take you to notice?\n\nSparrow by Dan English · Book one of ColonyX\n\n#BookTok #SciFiBooks #DystopianFiction',
    },
    'one-way': {
      format: '15 seconds · MP4 · 1080 × 1920',
      caption: 'You have a seat on a one-way flight off Earth. The person you love is staying. Do you board?\n\nSparrow by Dan English · Book one of ColonyX\n\n#BookTok #ScienceFiction #SpaceBooks',
    },
    orbit: {
      format: '4 stills · JPG · 3840 × 1600',
      caption: 'From up here, the lights are still on.\n\nImagine looking out this window, knowing you’ll never see Earth again. What would you look for?\n\nSparrow by Dan English · Book one of ColonyX\n\n#ScienceFiction #SpaceBooks #Sparrow',
    },
    photos: {
      format: '5 photos · JPG · 1080 × 1350',
      caption: 'If you could take one last photograph of Earth, where would you point the camera?\n\nIn my novel Sparrow, two thousand people are preparing to leave Earth for good. These five stills from the trailer show the world they’ll remember, starting with Lower Manhattan in 2126.\n\n#Bookstagram #ScienceFiction #SciFiBooks',
    }
  };
  const photos = [
    ['Sparrow-01-Manhattan.jpg', 'Manhattan', 'In a fictional New York in 2126, smoke drifts over a flooded Lower Manhattan. Water surrounds the bases of the towers.'],
    ['Sparrow-02-New-Mexico.jpg', 'New Mexico', 'Three growing domes cast long shadows across the New Mexico desert at sunset.'],
    ['Sparrow-03-Convoy.jpg', 'The convoy', 'A line of yellow school buses races toward a towering wall of dust on a desert road.'],
    ['Sparrow-04-Liftoff.jpg', 'Liftoff', 'A transport rocket marked C-14 rises beside its launch tower, trailing a column of fire through the steam.'],
    ['Sparrow-05-Night-Sky.jpg', 'Night sky', 'A lantern lights a rock under the Milky Way. Above it are a silver bird and the words “Sparrow, A ColonyX Series, Dan English.”'],
  ];
  const orbit = [
    ['Sparrow-Orbit-01.jpg', 'The window', 'A pair of crutches rests against the wall beside a round window. Lights along the Gulf Coast shine through clouds on the dark side of Earth.'],
    ['Sparrow-Orbit-02.jpg', 'The Eagle', 'As dawn reaches Earth’s curved horizon, the Eagle fires its seven engines. Four radiators spread out behind the rotating rings.'],
    ['Sparrow-Orbit-03.jpg', 'The loop', 'A thin circle of amber and blue light opens onto a dense band of stars in a dark sky.'],
    ['Sparrow-Orbit-04.jpg', 'Departure', 'Seen from behind, the Eagle accelerates toward the open loop. Blue exhaust lights up its hull.'],
  ];
  let slides = photos;
  const $ = id => document.getElementById(id);
  const preview = $('preview');
  const video = $('reel');
  const photoView = $('enlarged');
  const notes = preview.querySelector('.notes');
  let current = 0;
  const download = (id, file) => {
    $(id).setAttribute('href',file);
    $(id).setAttribute('download',file);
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
  for (const card of document.querySelectorAll('[data-item]')) {
    card.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey || !preview.showModal) return;
      event.preventDefault();
      const key = card.dataset.item;
      const { format, caption } = posts[key];
      const widescreen = key === 'orbit';
      const album = key === 'photos' || widescreen;
      slides = widescreen ? orbit : photos;
      preview.classList.toggle('cinemascope',widescreen);
      $('piece-title').textContent = card.querySelector('h2').textContent;
      $('format').textContent = format;
      $('caption').textContent = caption;
      $('feedback').textContent = '';
      $('hint').textContent = widescreen
        ? 'Tap a still to enlarge it. Save one for a Facebook post or download the set for a wide screen.'
        : album
        ? 'Unzip the set and select photos 01 to 05 in order for Instagram or Facebook.'
        : 'The video is ready for Instagram, Facebook or TikTok. Save the cover if you’d like a custom thumbnail.';
      download('download',card.getAttribute('href'));
      $('download').querySelector('span').textContent = widescreen ? 'Save all four (ZIP)' : album ? 'Save all five (ZIP)' : 'Download reel';
      $('photos').hidden = $('single').hidden = $('description').hidden = !album;
      video.hidden = $('poster').hidden = album;
      if (album) {
        changePhoto(0);
      } else {
        video.setAttribute('aria-label', $('piece-title').textContent + ' reel');
        download('poster',card.querySelector('img').getAttribute('src'));
        video.poster = card.querySelector('img').src;
        video.src = card.href;
      }
      preview.showModal();
      preview.scrollTop = notes.scrollTop = 0;
      if (!album) video.play().catch(() => {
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
