'use strict';
(() => {
  const audio=$('trim-audio'), canvas=$('trim-wave'), wave=$('wave-inner');
  const handles={a:$('wave-start-handle'),b:$('wave-end-handle'),cursor:$('wave-play-handle')};
  let position=0, manualPosition=false, drag=null, dragFrame=0;
  let track=null, waveform=null, requested=null, a=0, b=0, playing='', origin=0, playSerial=0, raf=0, waveFault='', playFault='';
  const els=['trim-in','trim-out','trim-start','trim-end'];
  const format=s=>{const ms=Math.max(0,Math.round(s*1000));const h=Math.floor(ms/3600000),m=Math.floor(ms/60000)%60, sec=Math.floor(ms/1000)%60;return (h?String(h).padStart(2,'0')+':':'')+String(m).padStart(2,'0')+':'+String(sec).padStart(2,'0')+'.'+String(ms%1000).padStart(3,'0');};
  const sample=n=>Math.min(track.frames,Math.max(0,Math.round(n*track.rate)));
  function value(n){return (n/track.rate).toFixed(9).replace(/0+$/,'').replace(/\.$/,'');}
  function stop(reset=true){playSerial++;cancelAnimationFrame(raf);playing='';audio.pause();audio.removeAttribute('src');audio.load();if(reset){origin=0;manualPosition=false;cursor(0);}text('trim-mode',(window.letzT?.("STOPP") ?? "STOPP"));render();}
  function handlePosition(which,n,min,max){const el=handles[which];el.style.setProperty('--wave-pos',`${100*n/track.frames}%`);for(const [key,val] of [['aria-valuemin',value(min)],['aria-valuemax',value(max)],['aria-valuenow',value(n)],['aria-valuetext',format(n/track.rate)]])if(el.getAttribute(key)!==val)el.setAttribute(key,val);}
  function cursor(s){if(!track?.frames)return;position=sample(s);$('wave-cursor').style.left=`${100*position/track.frames}%`;handlePosition('cursor',position,0,track.frames);text('trim-playtime',format(position/track.rate));}
  function playbackCursor(){if(playing&&drag?.which!=='cursor')cursor(origin+audio.currentTime);}
  function tick(){if(!playing)return;playbackCursor();if(!audio.paused)raf=requestAnimationFrame(tick);}
  function marks(){if(!track?.frames)return;const x=a/track.frames*100,y=b/track.frames*100;
    $('wave-select').style.left=x+'%';$('wave-select').style.width=(y-x)+'%';
    handlePosition('a',a,0,b-1);handlePosition('b',b,a+1,track.frames);
    $('trim-start').value=String(a);$('trim-end').value=String(b);
    if(document.activeElement!==$('trim-in'))$('trim-in').value=value(a);
    if(document.activeElement!==$('trim-out'))$('trim-out').value=value(b);
    text('trim-in-label',format(a/track.rate));text('trim-out-label',format(b/track.rate));text('trim-length',format((b-a)/track.rate));
    updateExportButton();
  }
  function mark(which,n){if(!track?.frames||!Number.isFinite(n))return;if(playing==='range')stop(false);if(which==='a')a=Math.max(0,Math.min(b-1,n));else b=Math.min(track.frames,Math.max(a+1,n));marks();}
  function canDrag(){return Boolean(track?.frames&&waveform&&state?.tools_ready&&!pending&&!state.active&&!state.queued&&!state.analyzing&&(!state.busy||(state.trim_previewing&&(playing==='range'||playing==='full-wav'||drag))));}
  function seek(n){if(!track?.frames)return;cursor(n/track.rate);const t=position/track.rate;
    if(!playing){manualPosition=true;return;}
    if(playing==='range'||playing==='full-wav'){
      const target=t-origin;
      // A sequential WAV preview cannot be sought outside its available data.
      let available=false;for(let i=0;i<audio.seekable.length;i++)if(target>=audio.seekable.start(i)&&target<=audio.seekable.end(i))available=true;
      if(t>=(playing==='range'?b/track.rate:track.duration)||t<origin||!available){stop(false);manualPosition=true;return;}
      try{audio.currentTime=target;}catch(e){stop(false);manualPosition=true;}return;
    }
    try{audio.currentTime=t;}catch(e){stop(false);manualPosition=true;}
  }
  function applyDrag(){if(!drag||!track?.frames)return;const n=Math.round(drag.base+(drag.x-drag.startX)/drag.width*track.frames);if(drag.which==='cursor')cursor(n/track.rate);else mark(drag.which,n);}
  function finishDrag(e,commit){if(!drag||drag.id!==e.pointerId)return;cancelAnimationFrame(dragFrame);dragFrame=0;
    const d=drag;if(commit&&e.type==='pointerup'){d.x=e.clientX;applyDrag();}else if(commit)applyDrag();
    const n=position;handles[d.which].classList.remove('dragging');drag=null;if(wave.hasPointerCapture(d.id))wave.releasePointerCapture(d.id);
    if(d.which==='cursor'){if(commit)seek(n);else if(playing)playbackCursor();else cursor(d.original/track.rate);
      if(d.resume&&playing&&playSerial===d.serial){const seq=playSerial;audio.play().catch(e=>{if(seq===playSerial){playFault=(window.letzT?.("Wiedergabe fehlgeschlagen: ") ?? "Wiedergabe fehlgeschlagen: ")+e.message;stop(false);}});}}
    render();
  }
  function cancelDrag(){if(drag)finishDrag({pointerId:drag.id},false);}
  wave.addEventListener('pointerdown',e=>{if(!canDrag()||drag||e.button!==0||!e.isPrimary)return;const rect=canvas.getBoundingClientRect();if(!rect.width)return;
    const h=e.target.closest('[data-wave-control]'),which=h?h.dataset.waveControl:'cursor';const original=which==='a'?a:which==='b'?b:position;
    const base=h?original:Math.round((e.clientX-rect.left)/rect.width*track.frames);drag={id:e.pointerId,which,original,base,startX:e.clientX,x:e.clientX,width:rect.width,resume:which==='cursor'&&Boolean(playing)&&!audio.paused&&audio.readyState>=2,serial:playSerial};
    if(drag.resume)audio.pause();
    e.preventDefault();handles[which].focus({preventScroll:true});handles[which].classList.add('dragging');wave.setPointerCapture(e.pointerId);if(!h)applyDrag();
  });
  wave.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;drag.x=e.clientX;if(!dragFrame)dragFrame=requestAnimationFrame(()=>{dragFrame=0;applyDrag();});});
  wave.addEventListener('pointerup',e=>finishDrag(e,true));wave.addEventListener('pointercancel',e=>finishDrag(e,true));wave.addEventListener('lostpointercapture',e=>finishDrag(e,true));
  for(const [which,el] of Object.entries(handles))el.addEventListener('keydown',e=>{if(!canDrag()||drag)return;const n=which==='a'?a:which==='b'?b:position,step=Math.max(1,Math.round(track.rate/10));let next;
    switch(e.key){case 'ArrowLeft':case 'ArrowDown':next=n-step;break;case 'ArrowRight':case 'ArrowUp':next=n+step;break;case 'PageDown':next=n-track.rate*5;break;case 'PageUp':next=n+track.rate*5;break;case 'Home':next=0;break;case 'End':next=track.frames;break;default:return;}
    e.preventDefault();if(which==='cursor')seek(next);else mark(which,next);
  });
  $('trim-start').addEventListener('input',e=>mark('a',Math.round(Number(e.target.value))));
  $('trim-end').addEventListener('input',e=>mark('b',Math.round(Number(e.target.value))));
  for(const [id,which] of [['trim-in','a'],['trim-out','b']])$(id).addEventListener('change',e=>{if(track?.frames&&e.target.value.trim()!=='')mark(which,sample(Number(e.target.value)));e.target.value=track?.frames?value(which==='a'?a:b):'';});
  function draw(){if(!waveform||!track?.frames||$('trimmer-view').hidden)return;const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
    const dpr=Math.min(window.devicePixelRatio||1,2),pw=Math.round(w*dpr),ph=Math.round(h*dpr);canvas.width=pw;canvas.height=ph;const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);
    ctx.fillStyle=embedded?'#09090a':'#101113';ctx.fillRect(0,0,w,h);ctx.strokeStyle=embedded?'#26262a':'#292b2e';ctx.lineWidth=1;ctx.beginPath();for(let i=0;i<=10;i++){let x=i*w/10;ctx.moveTo(x,0);ctx.lineTo(x,h);}for(let i=1;i<4;i++){ctx.moveTo(0,h*i/4);ctx.lineTo(w,h*i/4);}ctx.stroke();
    const mid=h/2, scale=(h/2-8)/32768, bins=waveform.peaks, block=waveform.block, n=Math.max(1,Math.floor(w));
    ctx.strokeStyle=embedded?'#b9b6b0':'#a1a4a8';ctx.lineWidth=1;ctx.beginPath();for(let x=0;x<n;x++){const first=Math.min(bins.length-1,Math.floor(x/n*track.frames/block)),last=Math.min(bins.length-1,Math.ceil((x+1)/n*track.frames/block)-1);let low=32767,high=-32768;for(let i=first;i<=Math.max(first,last);i++){low=Math.min(low,bins[i][0]);high=Math.max(high,bins[i][1]);}ctx.moveTo(x+.5,mid-high*scale);ctx.lineTo(x+.5,mid-low*scale+.4);}ctx.stroke();
    const ruler=$('trim-ruler');ruler.replaceChildren();for(let i=0;i<=10;i++){const span=document.createElement('span');span.textContent=format(track.duration*i/10);ruler.append(span);}marks();
  }
  function updateExportButton(){if(!state||!track?.frames)return;const tooShort=b-a<track.minimum_frames;const blocked=pending||state.busy||state.active>0||state.queued>0||state.analyzing>0||!waveform||Boolean(playing)||!state.tools_ready; $('trim-export').disabled=blocked||tooShort;text('trim-minimum',tooShort?(window.letzT?.("Für MP3-Export mindestens 50 ms wählen (bei kürzeren Quellen: gesamte Datei).") ?? "Für MP3-Export mindestens 50 ms wählen (bei kürzeren Quellen: gesamte Datei)."):'');}
  async function loadWave(id){requested=id;waveFault='';try{const r=await fetch('api/trim/waveform/'+id,{cache:'no-store'});if(!r.ok)throw Error((window.letzT?.("Wellenform konnte nicht geladen werden.") ?? "Wellenform konnte nicht geladen werden."));const data=await r.json();if(track?.id!==id)return;waveform=data;draw();}catch(e){if(track?.id===id)waveFault=e.message;}finally{render();}}
  function render(){if(!state)return;const next=state.trim||{status:'empty'};
    if(next.id!==track?.id){if(drag){const d=drag;drag=null;cancelAnimationFrame(dragFrame);dragFrame=0;handles[d.which].classList.remove('dragging');if(wave.hasPointerCapture(d.id))wave.releasePointerCapture(d.id);}position=0;manualPosition=false;track=next;waveform=null;requested=null;waveFault='';playFault='';a=0;b=0;if(playing)stop();}
    else track=next;
    const valid=Boolean(track.frames), active=Boolean(track.id), globalBusy=pending||state.busy||state.active>0||state.queued>0||state.analyzing>0;
    $('trim-tools').disabled=globalBusy||Boolean(playing);$('trim-select').disabled=globalBusy||!state.tools_ready||Boolean(playing);
    $('trim-source').hidden=!active;$('trim-editor').hidden=!valid;$('trim-export-panel').hidden=!valid;
    if(active){text('trim-name',track.title);text('trim-path',track.path);text('trim-format',valid?`MP3 · ${track.rate.toLocaleString('de-DE')} Hz · ${track.channels===2?'Stereo':'Mono'} · ${format(track.duration)}`:'MP3');const src=valid?'api/trim/cover/'+track.id:'placeholder.png';if($('trim-cover').getAttribute('src')!==src)$('trim-cover').src=src;}
    const message=fault||track.error||waveFault||(track.status==='analyzing'?(window.letzT?.("Audiodaten werden analysiert …") ?? "Audiodaten werden analysiert …"):track.status==='trimming'?(window.letzT?.("Schnitt wird exportiert …") ?? "Schnitt wird exportiert …"):state.trim_previewing?(window.letzT?.("Markierter Bereich wird für die Wiedergabe dekodiert …") ?? "Markierter Bereich wird für die Wiedergabe dekodiert …"):valid?(window.letzT?.("MP3 bereit. Start und Ende festlegen.") ?? "MP3 bereit. Start und Ende festlegen."):state.tools_ready?(window.letzT?.("MP3-Datei auswählen.") ?? "MP3-Datei auswählen."):state.notice);
    text('trim-notice',message);$('trim-notice').classList.toggle('error',Boolean(fault||track.error||waveFault));
    if(valid&&requested!==track.id){a=0;b=track.frames;for(const id of ['trim-start','trim-end']){const el=$(id);el.max=String(track.frames);el.step='1';}for(const id of ['trim-in','trim-out'])$(id).max=String(track.duration);$('trim-in').value=value(a);$('trim-out').value=value(b);cursor(0);marks();loadWave(track.id);}
    text('trim-total',valid?format(track.duration):'00:00.000');
    const disabled=!valid||!waveform||globalBusy||Boolean(playing)||!state.tools_ready;
    const editable=canDrag();for(const id of els)$(id).disabled=!editable;
    wave.classList.toggle('wave-disabled',!editable);for(const el of Object.values(handles)){el.setAttribute('aria-disabled',String(!editable));el.tabIndex=editable?0:-1;}
    $('trim-play-all').disabled=disabled;$('trim-play-range').disabled=disabled;$('trim-export').disabled=disabled;$('trim-stop').disabled=!playing;updateExportButton();
    text('trim-play-error',playFault);$('trim-play-error').classList.toggle('error',Boolean(playFault));
    const pct=Number(track.progress)||0; $('trim-bar').style.transform=`scaleX(${pct/100})`;$('trim-progress').setAttribute('aria-valuenow',String(pct));text('trim-percent',pct.toFixed(1)+' %');
    text('trim-export-status',({trimming:(window.letzT?.("Export läuft") ?? "Export läuft"),done:(window.letzT?.("MP3 erfolgreich gespeichert") ?? "MP3 erfolgreich gespeichert"),failed:(window.letzT?.("Export fehlgeschlagen") ?? "Export fehlgeschlagen")})[track.status]||(window.letzT?.("Bereit") ?? "Bereit"));
    const path=track.path||'';const separator=path.includes('\\')?'\\':'/';text('trim-target',path.substring(0,path.lastIndexOf(separator)+1)+'TRIMMED');text('trim-result',track.output||'');
  }
  async function play(range){if(!track?.frames||playing)return;playFault='';const id=track.id;const seq=++playSerial;const startAt=!range&&manualPosition&&position<track.frames?position/track.rate:0;manualPosition=false;const wavFallback=!range&&!audio.canPlayType('audio/mpeg');origin=range?a/track.rate:wavFallback?startAt:0;playing=range?'range':wavFallback?'full-wav':'full';audio.src=(range||wavFallback)?`api/trim/preview/${id}?start=${origin}&end=${range?b/track.rate:track.duration}`:`api/trim/audio/${id}`;text('trim-mode',range?(window.letzT?.("BEREICH") ?? "BEREICH"):(window.letzT?.("VOLLSTÄNDIG") ?? "VOLLSTÄNDIG"));cursor(range?origin:startAt);render();try{if(!range&&!wavFallback&&startAt)audio.currentTime=startAt;await audio.play();if(seq===playSerial){cancelAnimationFrame(raf);tick();}}catch(e){if(seq===playSerial){playFault=(window.letzT?.("Wiedergabe fehlgeschlagen: ") ?? "Wiedergabe fehlgeschlagen: ")+e.message;stop(false);}}}
  audio.addEventListener('timeupdate',playbackCursor);audio.addEventListener('playing',()=>{if(playing){cancelAnimationFrame(raf);tick();}});audio.addEventListener('ended',()=>{if(playing){if(drag?.which!=='cursor')cursor(playing==='range'?b/track.rate:track.duration);stop(false);}});audio.addEventListener('error',()=>{if(playing){playFault=(window.letzT?.("Audiodatei konnte nicht abgespielt werden.") ?? "Audiodatei konnte nicht abgespielt werden.");stop(false);}});
  $('trim-tools').addEventListener('click',()=>action('select',{kind:'tools'}));$('trim-select').addEventListener('click',()=>action('trim/select',{}));$('trim-play-all').addEventListener('click',()=>play(false));$('trim-play-range').addEventListener('click',()=>play(true));$('trim-stop').addEventListener('click',()=>stop());$('trim-export').addEventListener('click',()=>{if(track?.frames)action('trim/start',{id:track.id,start:a/track.rate,end:b/track.rate});});
  window.addEventListener('letz-state',render);window.addEventListener('letz-view',()=>{if($('trimmer-view').hidden){cancelDrag();if(playing)stop();}else draw();});window.addEventListener('pagehide',()=>{cancelDrag();if(playing)stop();});window.addEventListener('letz-tool-hidden',()=>{cancelDrag();if(playing)stop(false);});new ResizeObserver(draw).observe(canvas);render();
})();
