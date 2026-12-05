'use strict';
const $ = s => document.querySelector(s);
const library = [];
let libraryRevision=0;
const decks = {};
let ffReady = false;
let transitionOn=false, transitionSeconds=3, transitionMode=1, overlap=null, transitionTimer=0, transitionDeadline=0, fadeTimer=0, playSerial=0;
const transitionNames={1:"Crossfade",2:(window.letzT?.("Direkter Wechsel") ?? "Direkter Wechsel"),3:(window.letzT?.("Volle Überlappung") ?? "Volle Überlappung")};
let programSource=null, programLoad=-1, programFrame=null, programFrameKind=null;
const projectLogo=$('header .logo');projectLogo.addEventListener('load',()=>{if(programSource?.file?.type==='mp3')syncProgram();});
const externalViews=new Set();
let pipWindow=null, tabWindow=null;
let tabSession;
window.addEventListener('pageshow',()=>{
  tabSession??=new EventSource('api/session');
});
window.addEventListener('pagehide',()=>{
  tabSession?.close();
  tabSession=null;
});
const MEDIA_DRAG='application/x-letz-media', PLAYLIST_DRAG='application/x-letz-playlist';
const api = async (path, data, signal) => {
  const options = {cache:'no-store', signal};
  if (data !== undefined) Object.assign(options,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const res = await fetch(`api/${path}`, options);
  const out = await res.json();
  if (!res.ok) throw new Error(out.error || `HTTP ${res.status}`);
  return out;
};
const status = s => { $('#status').textContent = s; };
const time = v => { if (!Number.isFinite(v) || v < 0) return '00:00'; const n=Math.floor(v); const h=Math.floor(n/3600), m=Math.floor(n/60)%60, s=n%60; return (h?`${h}:`:'')+String(m).padStart(2,'0')+':'+String(s).padStart(2,'0'); };
class Deck {
  constructor(id) {
    this.id=id; this.file=null; this.peaks=[]; this.generation=0; this.raf=0; this.waveAbort=null; this.lastDrawPixel=-1; this.entry=null; this.loadId=0; this.playPending=null; this.wantsPlay=false; this.resumeTried=false; this.resumeAt=0; this.playOrder=0; this.wrap=false; this.retiring=false; this.transitionSent=false; this.manualHold=false; this.rulerKey=""; this.overlapKey=""; this.actuallyPlaying=false; this.waveNeeded=false;
    this.el=$('#deck-template').content.firstElementChild.cloneNode(true);
    this.wave=$('#wave-template').content.firstElementChild.cloneNode(true);
    for (const e of [this.el,this.wave]) e.querySelector('.letter').textContent=id;
    this.el.dataset.deck=id; this.wave.dataset.deck=id;
    if(id==='A')$('#decks').prepend(this.el);else $('#decks').append(this.el); $('#waves').append(this.wave);
    this.video=this.el.querySelector('video'); this.audio=this.el.querySelector('audio'); this.nativeMedia=embeddedBEDJ?new NativeDeckMedia(id):null; this.media=this.nativeMedia||this.audio;
    this.art=this.el.querySelector('.deck-artwork');
    this.art.addEventListener('load',()=>{if(this.file?.type==='mp3'&&(programSource===this||overlap?.from===this))syncProgram();});
    this.art.addEventListener('error',()=>{if(this.file?.type==='mp3'&&this.art.getAttribute('src')!=='Logo.png')this.art.src='Logo.png';});
    this.canvas=this.wave.querySelector('canvas');this.playedCanvas=this.wave.querySelector('.wave-played'); this.slider=this.wave.querySelector('input');
    this.slider.setAttribute('aria-label',((window.letzT?.("Wiedergabeposition Deck ") ?? "Wiedergabeposition Deck ") + String(id) + ""));
    this.slider.addEventListener('input',()=>{if(embeddedBEDJ)this.sliderPreview=true;else this.seekFromSlider();});
    this.slider.addEventListener('change',()=>{this.sliderPreview=false;if(embeddedBEDJ)this.seekFromSlider();});
    this.slider.addEventListener('blur',()=>{this.sliderPreview=false;});
    this.el.querySelectorAll('[data-action]').forEach(b=>b.addEventListener('click',()=>this[b.dataset.action]()));
    for(const media of this.nativeMedia?[this.nativeMedia]:[this.audio,this.video]){
      for(const event of ['loadedmetadata','loadeddata','progress','durationchange','timeupdate','seeking','seeked','play','playing','pause','ended','waiting','stalled','canplay','error','emptied']){
        media.addEventListener(event,()=>this.onMediaEvent(media,event));
      }
    }
    this.el.addEventListener('dragover',e=>{if(e.dataTransfer.types.includes(MEDIA_DRAG)||e.dataTransfer.types.includes(PLAYLIST_DRAG)){e.preventDefault();e.dataTransfer.dropEffect='copy';this.el.classList.add('dragover');}});
    this.el.addEventListener('dragleave',e=>{if(!this.el.contains(e.relatedTarget))this.el.classList.remove('dragover');});
    this.el.addEventListener('drop',e=>{e.preventDefault();this.el.classList.remove('dragover');const entry=playlist.find(x=>x.id===e.dataTransfer.getData(PLAYLIST_DRAG));if(entry){startPlaylist(entry,this.id);return;}const key=e.dataTransfer.getData(MEDIA_DRAG);const f=library.find(x=>x.key===key);if(f)startPlaylist(addPlaylist(f),this.id);});
    // Coalesce overlapping viewport and canvas resize events into one redraw.
    let resizeFrame=0;
    const scheduleDraw=()=>{if(!resizeFrame)resizeFrame=requestAnimationFrame(()=>{resizeFrame=0;this.draw();this.updateRuler();});};
    new ResizeObserver(scheduleDraw).observe(this.canvas);
    window.addEventListener('resize',scheduleDraw);
    this.update();
  }
  onMediaEvent(media,event){
    if(media!==this.media||!this.file||!media.hasAttribute('src'))return;
    if(event==='error'&&media.error)this.note((window.letzT?.("Wiedergabefehler: ") ?? "Wiedergabefehler: ")+(media.error.message||(window.letzT?.("Datei oder Codec wird nicht unterstützt.") ?? "Datei oder Codec wird nicht unterstützt.")));
    if(event==='loadedmetadata'&&this.entry?.state==='error'){this.entry.state='loaded';updatePlaylistRow(this.entry);updatePlaylistOverview();}
    if(event==='playing'&&!media.paused&&!media.ended){
      this.actuallyPlaying=true;
      if(!this.playOrder)this.playOrder=++playSerial;
      this.wasPlaying=true;
    }
    if(['pause','ended','error','emptied'].includes(event))this.wasPlaying=false;
    if(['pause','ended','error','emptied','waiting','seeking'].includes(event))this.actuallyPlaying=false;
    if(event==='seeked'&&!media.paused&&media.readyState>=3)this.actuallyPlaying=true;
    const ended=event==='ended'&&media.ended;
    const id=this.loadId;
    if(ended||event==='error'&&media.error)this.wantsPlay=false;
    if(ended)transitionEnded(this);
    if(event==='timeupdate'&&!media.paused&&Math.abs(media.currentTime-this.resumeAt)>.5)this.resumeTried=false;
    playlistEvent(this,event,media);
    if(ended&&id===this.loadId&&this.file?.type==='mp4'){
      this.releaseMedia();
      this.note(this.entry?(window.letzT?.("Video beendet.") ?? "Video beendet."):(window.letzT?.("Video beendet. Play lädt es erneut.") ?? "Video beendet. Play lädt es erneut."));
    }
    this.update();
    if(event==='pause'&&media.paused)this.resumeInterrupted();
    if(['play','playing','pause','ended','error','emptied','loadedmetadata','loadeddata','canplay','seeked'].includes(event))syncProgram();
    if(['playing','timeupdate','durationchange','loadedmetadata','seeked','ended','pause','error','waiting','canplay'].includes(event))checkTransition();
    if(['canplay','playing','progress','timeupdate','pause','ended','error'].includes(event)){
      for(const deck of Object.values(decks)){
        deck.maybeAnalyze();
      }
      pumpMetadata();
    }
  }
  releaseMedia(){
    this.media.pause();this.media.volume=1;this.media.removeAttribute('src');this.media.load();
  }
  loadSource(){
    if(this.nativeMedia)this.nativeMedia.setFile(this.file);
    else{this.media.preload='auto';this.media.src='media?'+new URLSearchParams({path:this.file.path,key:this.file.key});}
  }
  ensureSource(){if(!this.media.hasAttribute('src')){this.loadSource();this.playOrder=0;}return Promise.resolve(true);}
  seekFromSlider(){const duration=this.media.duration;if(Number.isFinite(duration)&&duration>0)this.seek(Number(this.slider.value)/1000*duration);}
  seek(position){if(Number.isFinite(this.media.duration))this.media.currentTime=position;this.update();checkTransition();}
  note(t){this.el.querySelector('.deck-note').textContent=t;}
  waveNote(t){this.wave.querySelector('.wave-info').textContent=t;}
  load(file,entry=null){
    if(overlap&&(overlap.from===this||overlap.to===this))resetOverlap();
    this.wantsPlay=false;this.actuallyPlaying=false;this.waveNeeded=false;this.resumeTried=false;this.entry=null;this.wrap=false;this.retiring=false;this.wasPlaying=false;this.playOrder=0;this.transitionSent=false;this.manualHold=false;this.loadId++;
    this.generation++; this.waveAbort?.abort();
    this.file=null;
    this.releaseMedia();
    this.file=file;this.entry=entry;this.peaks=[];this.lastDrawPixel=-1;this.media=this.nativeMedia||(file.type==='mp4'?this.video:this.audio);
    this.video.hidden=embeddedBEDJ||file.type!=='mp4';this.el.querySelector('.disc-label').hidden=true;
    this.art.hidden=file.type!=='mp3';this.art.removeAttribute('src');
    if(file.type==='mp3')this.art.src='artwork?'+new URLSearchParams({path:file.path,key:file.key});
    this.el.classList.add('loaded');const track=this.el.querySelector('.track');track.textContent=file.name;track.title=file.path;
    this.loadSource();this.note((window.letzT?.("Geladen. Play startet die Wiedergabe.") ?? "Geladen. Play startet die Wiedergabe."));
    this.update();this.draw();syncProgram();
    if(ffReady)this.requestAnalysis();else this.waveNote((window.letzT?.("FFmpeg-Ordner fehlt") ?? "FFmpeg-Ordner fehlt"));
  }
  requestAnalysis(){
    this.waveNeeded=true;
    this.waveNote((window.letzT?.("Waveform wartet auf Medienbereitschaft …") ?? "Waveform wartet auf Medienbereitschaft …"));
    this.maybeAnalyze();
  }
  maybeAnalyze(){
    if(!this.waveNeeded||!this.file||!ffReady||mediaNeedsBuffer())return;
    if(this.media.hasAttribute('src')&&this.media.readyState<3&&!this.media.error)return;
    this.waveNeeded=false;
    this.analyze();
  }
  async analyze(){
    if(!this.file)return;
    const generation=++this.generation;this.waveAbort?.abort();this.waveAbort=new AbortController();
    const file=this.file;this.peaks=[];this.waveNote((window.letzT?.("Waveform wird berechnet …") ?? "Waveform wird berechnet …"));this.draw();
    try{const r=await api('wave',{deck:this.id,path:file.path,key:file.key},this.waveAbort.signal);if(generation!==this.generation)return;this.peaks=r.peaks;this.waveNote((window.letzT?.("Waveform bereit") ?? "Waveform bereit"));this.draw();}
    catch(e){if(generation!==this.generation||e.name==='AbortError')return;this.waveNote(e.message);}
    finally{if(generation===this.generation)this.waveAbort=null;}
  }
  async play(automatic=false,asTransition=false){
    if(!this.file||!allowPlaylistPlay(this,asTransition))return false;
    if(!automatic){if(this.entry)playlistHeld=false;this.resumeTried=false;this.manualHold=false;if(this.media.paused)this.playOrder=0;}
    if(this.playPending===this.loadId){if(!automatic)this.wantsPlay=true;return false;}
    if(!overlap||overlap.from!==this&&overlap.to!==this)this.media.volume=1;
    if(!automatic&&(this.media.ended||this.media.currentTime<.05)&&!overlap)this.transitionSent=false;
    this.wantsPlay=true;
    if(embeddedBEDJ&&!this.actuallyPlaying){
      for(const d of Object.values(decks)){if(d.waveAbort){d.generation++;d.waveAbort.abort();d.waveAbort=null;if(!d.peaks.length)d.waveNeeded=true;}}
      cancelMetadata?.(true);
    }
    const id=this.loadId, attempt={};this.playAttempt=attempt;this.playPending=id;
    const current=()=>this.loadId===id&&this.playAttempt===attempt&&this.wantsPlay;
    try{
      if(!await this.ensureSource()||!current())return false;
      await this.media.play();
      if(current())this.note((window.letzT?.("Wiedergabe") ?? "Wiedergabe")+(this.nativeMedia&&this.media.hwdec&&this.media.hwdec!=='no'?' · GPU: '+this.media.hwdec:''));return current();
    }
    catch(e){if(current()){this.note((window.letzT?.("Wiedergabe nicht möglich: ") ?? "Wiedergabe nicht möglich: ")+e.message);if(this.entry)playlistMessage((window.letzT?.("AUTOPLAY ggf. per Play fortsetzen: ") ?? "AUTOPLAY ggf. per Play fortsetzen: ")+e.message);this.wantsPlay=false;syncProgram();}return false;}
    finally{if(this.playAttempt===attempt&&this.playPending===id){this.playPending=null;if(embeddedBEDJ){for(const d of Object.values(decks))d.maybeAnalyze();pumpMetadata();}}}
  }
  resumeInterrupted(newVisibility=false){
    if(newVisibility)this.resumeTried=false;
    if(!this.file||!this.wantsPlay||!this.media.paused||this.media.ended||this.media.error||this.resumeTried||this.playPending===this.loadId)return;
    // One recovery attempt per interruption/visibility change; no polling or forced restart after Stop.
    this.resumeTried=true;this.resumeAt=this.media.currentTime;this.play(true,true);
  }
  pause(){this.wantsPlay=false;this.manualHold=true;if(this.entry){playlistHeld=true;holdOtherDeck(this);}else if(overlap&&(overlap.from===this||overlap.to===this))resetOverlap();this.media.pause();this.note((window.letzT?.("Pausiert") ?? "Pausiert"));if(this.retiring){clearDeck(this);fillDeck(this);}checkTransition();}
  stop(){this.wantsPlay=false;this.manualHold=true;if(this.entry){playlistHeld=true;holdOtherDeck(this);}else if(overlap&&(overlap.from===this||overlap.to===this))resetOverlap();this.media.pause();if(Number.isFinite(this.media.duration))this.seek(0);this.note((window.letzT?.("Gestoppt") ?? "Gestoppt"));if(this.retiring){clearDeck(this);fillDeck(this);}this.update();checkTransition();if(this.entry&&this.entry.started&&this.entry.state!=='played'){this.entry.state='paused';updatePlaylistRow(this.entry);updatePlaylistOverview();}}
  update(){
    const m=this.media, playing=!!this.file&&!m.paused&&!m.ended&&!m.error;
    this.el.classList.toggle('actually-playing',playing&&this.actuallyPlaying&&m.readyState>=2&&!m.seeking);this.el.classList.toggle('playing',playing);const state=this.el.querySelector('.state'),label=playing?'PLAY':this.file?(window.letzT?.("GELADEN") ?? "GELADEN"):(window.letzT?.("BEREIT") ?? "BEREIT");if(state.textContent!==label)state.textContent=label;
    for(const b of this.el.querySelectorAll('[data-action]'))if(b.disabled!==!this.file)b.disabled=!this.file;
    this.slider.disabled=!this.file||!Number.isFinite(m.duration)||m.duration<=0;
    if(!document.hidden){this.progress();this.updateRuler();}
    if(playing&&!document.hidden&&!this.raf)this.raf=requestAnimationFrame(()=>this.tick());
    if((!playing||document.hidden)&&this.raf){cancelAnimationFrame(this.raf);this.raf=0;}
  }
  tick(){
    this.raf=0;
    if(document.hidden||!this.file||this.media.paused||this.media.ended||this.media.error)return;
    this.progress();
    this.raf=requestAnimationFrame(()=>this.tick());
  }
  progress(){
    const m=this.media,ratio=this.slider.disabled?0:Math.min(1,Math.max(0,m.currentTime/m.duration));
    const value=String(Math.round(ratio*1000));if(!this.sliderPreview&&this.slider.value!==value)this.slider.value=value;
    const current=time(m.currentTime),duration=time(m.duration),label=`${current} von ${duration}`;
    if(this.slider.getAttribute('aria-valuetext')!==label)this.slider.setAttribute('aria-valuetext',label);
    const display=this.wave.querySelector('.wave-time'),text=`${current} / ${duration}`;
    if(display.textContent!==text)display.textContent=text;
    const pixel=Math.round(ratio*this.canvas.clientWidth);if(pixel!==this.lastDrawPixel){this.lastDrawPixel=pixel;this.wave.querySelector('.wave-track').style.setProperty('--wave-progress',`${ratio*100}%`);}
  }
  updateRuler(){
    const duration=this.file?this.media.duration:NaN,w=this.canvas.clientWidth;
    if(!w)return;
    const divisions=Math.max(1,Math.min(10,Math.floor(w/64),Number.isFinite(duration)?Math.floor(duration):1));
    const key=`${duration}:${divisions}`;
    if(key!==this.rulerKey){this.rulerKey=key;const ruler=this.wave.querySelector('.wave-ruler');const frag=document.createDocumentFragment();if(Number.isFinite(duration)&&duration>0){for(let i=0;i<=divisions;i++){const t=document.createElement('span');t.textContent=time(duration*i/divisions);t.style.left=`${i/divisions*100}%`;frag.append(t);}}else{for(const [i,text] of ['00:00','--:--'].entries()){const t=document.createElement('span');t.textContent=text;t.style.left=`${i*100}%`;frag.append(t);}}ruler.replaceChildren(frag);}
  }
  draw(){
    const c=this.canvas,w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;
    const dpr=window.devicePixelRatio||1;const pw=Math.round(w*dpr),ph=Math.round(h*dpr);
    const canvases=[c,this.playedCanvas];
    const contexts=canvases.map(surface=>{if(surface.width!==pw||surface.height!==ph){surface.width=pw;surface.height=ph;}const ctx=surface.getContext('2d');ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,w,h);ctx.strokeStyle='#282828';ctx.beginPath();ctx.moveTo(0,h/2);ctx.lineTo(w,h/2);ctx.stroke();return ctx;});
    if(!this.peaks.length)return;
    const count=Math.min(this.peaks.length,Math.max(1,Math.floor(w/2))),dx=w/count,bars=new Path2D();
    for(let i=0;i<count;i++){const a=Math.floor(i*this.peaks.length/count),b=Math.floor((i+1)*this.peaks.length/count);let peak=0;for(let j=a;j<b;j++)peak=Math.max(peak,this.peaks[j]);const bar=Math.max(1,peak*(h-5));bars.rect(i*dx,(h-bar)/2,Math.max(1,dx-1),bar);}
    for(const [i,ctx] of contexts.entries()){ctx.fillStyle=i?'#ff8b16':'#77502f';ctx.fill(bars);}
  }
}
for(const id of ['A','B'])decks[id]=new Deck(id);
function restorePlayback(){for(const d of Object.values(decks)){d.update();d.resumeInterrupted(true);}syncProgram();if(programSource?.file?.type==='mp3'&&!document.hidden)drawProgram();checkTransition();}
document.addEventListener('visibilitychange',restorePlayback);
window.addEventListener('focus',restorePlayback);

// Playlist entries represent the current, editable session; no disk storage or index.
const playlist=[];
let serial=0, active=false, autoplay=false, autoRemove=false, lastStarted=null, playlistHeld=false;
const metadataQueue=[];
let metadataEntry=null, cancelMetadata=null;
const RETRY_METADATA=Symbol();
const playlistMessage=t=>{$('#playlist-status').textContent=t;};
function makeButton(icon,label,action){const b=document.createElement('button');b.type='button';const span=document.createElement('span');span.textContent=icon;span.setAttribute('aria-hidden','true');b.append(span,label);b.addEventListener('click',action);return b;}
function mediaDuration(file){
  if(embeddedBEDJ||file.type==='mp4'&&ffReady)return new Promise(resolve=>{
    const controller=new AbortController();let settled=false;
    const finish=value=>{if(settled)return;settled=true;cancelMetadata=null;resolve(value);};
    cancelMetadata=retry=>{controller.abort();finish(retry?RETRY_METADATA:null);};
    api('duration',{path:file.path,key:file.key},controller.signal).then(r=>finish(r.duration)).catch(()=>finish(null));
  });
  return new Promise(resolve=>{
  const m=document.createElement(file.type==='mp4'?'video':'audio');let settled=false;
  const finish=value=>{if(settled)return;settled=true;clearTimeout(timer);cancelMetadata=null;m.removeAttribute('src');m.load();resolve(value);};
  cancelMetadata=retry=>finish(retry?RETRY_METADATA:null);
  const timer=setTimeout(()=>finish(null),15000);
  m.preload='metadata';m.onloadedmetadata=()=>finish(Number.isFinite(m.duration)?m.duration:null);m.onerror=()=>finish(null);
  m.src='media?'+new URLSearchParams({path:file.path,key:file.key});
});}
function mediaNeedsBuffer(only){
  return (only?[only]:Object.values(decks)).some(d=>{
    const m=d.media;
    if(!d.file||m.error||m.ended)return false;
    if(embeddedBEDJ&&d.playPending===d.loadId&&!d.actuallyPlaying)return true;
    if(m.readyState<3&&(d.wantsPlay||m.networkState===2))return true;
    if(embeddedBEDJ)return false;
    if(d.file.type!=='mp4'||!d.wantsPlay||m.paused||m.readyState>=4)return false;
    const time=m.currentTime, goal=Math.min(m.duration,time+4);
    for(let i=0, ranges=m.buffered;i<ranges.length;i++){
      if(ranges.start(i)<=time&&ranges.end(i)>=goal-.05)return false;
    }
    return true;
  });
}
function pumpMetadata(){
  if(mediaNeedsBuffer()){
    cancelMetadata?.(true);
    return;
  }
  if(metadataEntry)return;
  while(metadataQueue.length){
    const entry=metadataQueue.shift();
    if(!entry.row||entry.duration!==null)continue;
    metadataEntry=entry;
    mediaDuration(entry.file).then(value=>{
      if(!entry.row)return;
      if(value===RETRY_METADATA){
        metadataQueue.unshift(entry);
        return;
      }
      if(entry.duration===null)entry.duration=value;
      entry.metadataDone=true;
      updatePlaylistRow(entry);
    }).finally(()=>{metadataEntry=null;pumpMetadata();});
    break;
  }
}
function addPlaylist(file,before=null,defer=false){
  const entry={id:String(++serial),file,duration:null,metadataDone:false,
    state:'pending',eligible:active,lane:null,started:false,row:null};
  const at=before?playlist.indexOf(before):-1;
  const previousEdges=[playlist[0],playlist.at(-1)];
  playlist.splice(at<0?playlist.length:at,0,entry);
  $('#playlist').insertBefore(buildPlaylistRow(entry),at<0?null:before.row);
  updatePlaylistEdges(...previousEdges);
  file.row?.classList.add('in-playlist');
  metadataQueue.push(entry);
  if(!defer)finishPlaylistBatch();
  return entry;
}
function finishPlaylistBatch(){
  if(active)replan();
  else updatePlaylistOverview();
  pumpMetadata();
  playlistMessage(("" + String(playlist.length) + (window.letzT?.(" Titel in der Playlist.") ?? " Titel in der Playlist.")));
}
const stateLabels={
  pending:(window.letzT?.("Wartet") ?? "Wartet"),loaded:(window.letzT?.("Bereit") ?? "Bereit"),playing:(window.letzT?.("Läuft") ?? "Läuft"),buffering:(window.letzT?.("Puffert") ?? "Puffert"),
  paused:(window.letzT?.("Pausiert") ?? "Pausiert"),played:(window.letzT?.("Gespielt") ?? "Gespielt"),error:(window.letzT?.("Fehler") ?? "Fehler")
};
function setText(node,value){
  if(node.textContent!==value)node.textContent=value;
}
function updatePlaylistRow(e){
  if(!e.row)return;
  const retiring=Object.values(decks).find(d=>d.retiring&&d.entry===e);
  const state=retiring?'playing':e.state;
  const lane=retiring?.id??e.lane;
  if(e.row.dataset.state!==state)e.row.dataset.state=state;
  setText(e.row.querySelector('.playlist-state-label'),stateLabels[state]);
  setText(e.row.querySelector('.playlist-lane'),lane&&state!=='played'?`Deck ${lane}`:'');
  setText(e.row.querySelector('.playlist-duration'),e.duration!==null?time(e.duration):e.metadataDone?'–':'…');
}
function updatePlaylistOverview(){
  let next=null, played=0;
  const live=[];
  for(const entry of playlist){
    if(entry.state==='played')played++;
    const state=entry.row.dataset.state;
    if(state==='playing'||state==='buffering')live.push(entry.file.name);
    if(!next&&state!=='playing'&&(!active||entry.eligible)&&(entry.state==='pending'||entry.state==='loaded'))next=entry;
  }
  if(!next&&active&&autoplay&&!autoRemove&&playlist.length>1&&live.length===1){
    const first=playlist[0];
    if(first.state==='played')next=first;
  }
  const old=$('#playlist .is-next');
  if(old&&old!==next?.row)old.classList.remove('is-next');
  next?.row?.classList.add('is-next');
  setText($('#playlist-count'),("" + String(playlist.length) + (window.letzT?.(" Titel") ?? " Titel")));
  setText($('#playlist-live'),live.join(' / ')||'—');
  setText($('#playlist-next'),next?.file.name||'—');
  setText($('#playlist-played'),String(played));
  $('#playlist-clear').disabled=!playlist.length;
  $('#playlist-empty').hidden=!!playlist.length;
}
function updatePlaylistEdges(...previousEdges){
  const first=playlist[0],last=playlist.at(-1);
  for(const entry of [...previousEdges,first,last]){
    if(!entry?.row)continue;
    entry.row.querySelector('[data-move=up]').disabled=entry===first;
    entry.row.querySelector('[data-move=down]').disabled=entry===last;
  }
}
function movePlaylist(entry,target,after=false){
  if(entry===target)return;
  const old=playlist.indexOf(entry);
  if(old<0)return;
  const previousEdges=[playlist[0],playlist.at(-1)];
  const focused=entry.row.contains(document.activeElement)?document.activeElement:null;
  playlist.splice(old,1);
  const targetIndex=target?playlist.indexOf(target):-1;
  const at=targetIndex<0?playlist.length:targetIndex+Number(after);
  playlist.splice(at,0,entry);
  $('#playlist').insertBefore(entry.row,playlist[at+1]?.row??null);
  updatePlaylistEdges(...previousEdges);
  if(focused)(focused.disabled?entry.row.querySelector('.playlist-start'):focused).focus({preventScroll:true});
  if(active)replan();
  else updatePlaylistOverview();
}
function buildPlaylistRow(e){
  const row=document.createElement('tr');
  e.row=row;
  row.draggable=true;
  row.dataset.entry=e.id;
  row.setAttribute('role','row');
  row.addEventListener('dragstart',ev=>{
    ev.dataTransfer.setData(PLAYLIST_DRAG,e.id);
    ev.dataTransfer.effectAllowed='copyMove';
  });
  const name=row.insertCell();
  name.className='playlist-title-cell';
  const title=document.createElement('span');
  title.className='filename';
  title.textContent=e.file.name;
  title.title=e.file.path;
  const type=document.createElement('span');
  type.className='media-type';
  type.textContent=e.file.type.toUpperCase();
  name.append(type,title);
  row.insertCell().className='playlist-duration';
  const state=row.insertCell();
  state.className='playlist-state';
  for(const [className,text] of [['playlist-state-label',''],['playlist-lane',''],['playlist-next-badge',(window.letzT?.("Als Nächstes") ?? "Als Nächstes")]]){
    const label=document.createElement('span');
    label.className=className;
    label.textContent=text;
    state.append(label);
  }
  const actions=row.insertCell();
  actions.className='playlist-row-actions';
  const group=document.createElement('div');
  group.className='assign';
  const up=makeButton('↑',(window.letzT?.("Hoch") ?? "Hoch"),()=>movePlaylist(e,playlist[playlist.indexOf(e)-1]));
  up.dataset.move='up';
  const down=makeButton('↓',(window.letzT?.("Runter") ?? "Runter"),()=>movePlaylist(e,playlist[playlist.indexOf(e)+1],true));
  down.dataset.move='down';
  const start=makeButton('▶','Start',()=>startPlaylist(e));
  start.className='playlist-start';
  const remove=makeButton('×',(window.letzT?.("Entfernen") ?? "Entfernen"),()=>removePlaylistEntry(e));
  remove.className='playlist-remove';
  remove.setAttribute('aria-label',("" + String(e.file.name) + (window.letzT?.(" entfernen") ?? " entfernen")));
  group.append(up,down,start,remove);
  actions.append(group);
  for(const cell of row.cells)cell.setAttribute('role','cell');
  updatePlaylistRow(e);
  return row;
}
function removePlaylistEntry(entry){
  const at=playlist.indexOf(entry);
  if(at<0)return;
  const restoreFocus=entry.row.contains(document.activeElement);
  const previousEdges=[playlist[0],playlist.at(-1)];
  playlist.splice(at,1);
  entry.row.remove();
  entry.row=null;
  if(metadataEntry===entry)cancelMetadata?.();
  const deck=Object.values(decks).find(d=>d.entry===entry);
  const outgoing=deck&&overlap?.to===deck?overlap.from:null;
  if(deck)clearDeck(deck);
  if(outgoing){
    outgoing.transitionSent=false;
    lastStarted=outgoing.id;
  }
  if(!playlist.length){
    active=false;
    playlistHeld=false;
    lastStarted=null;
    for(const d of Object.values(decks))if(d.entry)clearDeck(d);
  }
  updatePlaylistEdges(...previousEdges);
  markLibrary(entry.file.key);
  if(active)replan();
  else updatePlaylistOverview();
  playlistMessage(("" + String(entry.file.name) + (window.letzT?.(" aus der Playlist entfernt.") ?? " aus der Playlist entfernt.")));
  if(restoreFocus){
    const next=playlist[Math.min(at,playlist.length-1)];
    (next?.row.querySelector('.playlist-remove')??$('#autoplay')).focus({preventScroll:true});
  }
}
function markLibrary(key){const marked=playlist.some(e=>e.file.key===key);for(const file of library)if(file.key===key)file.row?.classList.toggle('in-playlist',marked);}
function clearPlaylist(){
  // Stop only playlist-owned decks; independent manual playback is unaffected.
  resetOverlap();active=false;playlistHeld=false;lastStarted=null;
  metadataQueue.length=0;cancelMetadata?.();
  for(const e of playlist)e.row=null;
  playlist.length=0;
  for(const d of Object.values(decks))if(d.entry)clearDeck(d);
  for(const row of $('#library').querySelectorAll('.in-playlist'))row.classList.remove('in-playlist');
  $('#playlist').replaceChildren();
  updatePlaylistOverview();
  playlistMessage((window.letzT?.("Playlist geleert.") ?? "Playlist geleert."));
}
$('#playlist-clear').addEventListener('click',clearPlaylist);
const drop=$('#playlist-drop');
drop.addEventListener('dragover',ev=>{const types=ev.dataTransfer.types;if(!types.includes(PLAYLIST_DRAG)&&!types.includes(MEDIA_DRAG))return;ev.preventDefault();ev.dataTransfer.dropEffect=types.includes(PLAYLIST_DRAG)?'move':'copy';drop.classList.add('dragover');});
drop.addEventListener('dragleave',ev=>{if(!drop.contains(ev.relatedTarget))drop.classList.remove('dragover');});
drop.addEventListener('drop',ev=>{ev.preventDefault();drop.classList.remove('dragover');const row=ev.target.closest('tr[data-entry]');const target=row?playlist.find(e=>e.id===row.dataset.entry):null;const after=row?ev.clientY>row.getBoundingClientRect().top+row.getBoundingClientRect().height/2:false;const e=playlist.find(x=>x.id===ev.dataTransfer.getData(PLAYLIST_DRAG));if(e){movePlaylist(e,target,after);return;}const file=library.find(x=>x.key===ev.dataTransfer.getData(MEDIA_DRAG));if(file)addPlaylist(file,target&&!after?target:target?playlist[playlist.indexOf(target)+1]:null);});
function clearDeck(d){if(overlap&&(overlap.from===d||overlap.to===d))resetOverlap();d.wrap=false;d.retiring=false;d.actuallyPlaying=false;d.waveNeeded=false;d.wasPlaying=false;d.playOrder=0;d.transitionSent=false;d.manualHold=false;d.wantsPlay=false;d.resumeTried=false;d.entry=null;d.loadId++;d.generation++;d.waveAbort?.abort();d.file=null;d.releaseMedia();d.video.hidden=true;d.art.hidden=true;d.art.removeAttribute('src');d.el.querySelector('.disc-label').hidden=false;d.el.classList.remove('loaded');const track=d.el.querySelector('.track');track.textContent=(window.letzT?.("Keine Datei geladen") ?? "Keine Datei geladen");track.title='';d.peaks=[];d.lastDrawPixel=-1;d.waveNote((window.letzT?.("Keine Datei") ?? "Keine Datei"));d.note((window.letzT?.("Keine Datei geladen.") ?? "Keine Datei geladen."));d.update();d.draw();syncProgram();pumpMetadata();}
function detachPlaylist(){resetOverlap();active=false;playlistHeld=false;lastStarted=null;for(const d of Object.values(decks)){const e=d.entry;if(e&&e.state!=='played'){e.state='pending';e.started=false;e.lane=null;updatePlaylistRow(e);}d.entry=null;d.wrap=false;d.retiring=false;}updatePlaylistOverview();playlistMessage((window.letzT?.("Playlist beendet · manuelle Deck-Zuweisung.") ?? "Playlist beendet · manuelle Deck-Zuweisung."));}
function loadManual(d,file){if(active)detachPlaylist();d.load(file);}
function startPlaylist(entry, firstDeck="A"){resetOverlap();active=true;playlistHeld=false;lastStarted=null;const start=playlist.indexOf(entry);for(const d of Object.values(decks))clearDeck(d);for(const [i,e] of playlist.entries()){e.eligible=i>=start;e.started=false;e.lane=e.eligible?((i-start)%2?(firstDeck==='A'?'B':'A'):firstDeck):null;if(e.eligible)e.state='pending';else if(e.state!=='played')e.state='pending';}fillDeck(decks.A);fillDeck(decks.B);for(const e of playlist)updatePlaylistRow(e);updatePlaylistOverview();playlistMessage(((window.letzT?.("Playlist geladen · Start in Deck ") ?? "Playlist geladen · Start in Deck ") + String(firstDeck) + "."));if(autoplay)advance();checkTransition();}
function fillDeck(d){if(!active||d.wrap||d.retiring)return;const e=playlist.find(x=>x.eligible&&x.state==='pending'&&x.lane===d.id);if(!e)return; e.state='loaded';d.load(e.file,e);updatePlaylistRow(e);}
function replan(){for(const d of Object.values(decks))if(d.wrap&&!d.wantsPlay)clearDeck(d); // Keep already started tracks in their deck; reschedule only unstarted titles.
  let lane=lastStarted==='A'?'B':'A';for(const e of playlist){if(!e.eligible||e.started||e.state==='played')continue;e.lane=lane;lane=lane==='A'?'B':'A';}
  for(const d of Object.values(decks)){const e=d.entry;if(e&&!d.retiring&&!e.started&&e.state!=='played'){const wanted=playlist.find(x=>x.eligible&&!x.started&&x.state!=='played'&&x.lane===d.id);if(wanted!==e){e.state='pending';clearDeck(d);}}}
  for(const d of Object.values(decks))if(!d.retiring&&(!d.entry||d.entry.state==='played'))fillDeck(d);
  for(const e of playlist)updatePlaylistRow(e);updatePlaylistOverview();if(autoplay)advance();checkTransition();
}
function nextEntry(){return playlist.find(e=>e.eligible&&e.started&&e.state!=='played')||playlist.find(e=>e.eligible&&e.state!=='played');}
function allowPlaylistPlay(d,asTransition=false){if(!active||!d.entry)return true;
  if(asTransition&&(d.wantsPlay||overlap?.to===d))return true;
  if(d.entry.state==='played'||d.wrap||d.retiring){d.note((window.letzT?.("Zum Wiederholen Titel erneut aus der Playlist starten.") ?? "Zum Wiederholen Titel erneut aus der Playlist starten."));return false;}
  if(!autoplay)return true;const next=nextEntry();if(next!==d.entry||Object.values(decks).some(other=>other!==d&&!other.media.paused&&!other.media.ended)){d.note((window.letzT?.("AUTOPLAY: Reihenfolge abwarten.") ?? "AUTOPLAY: Reihenfolge abwarten."));return false;}return true;
}
function restartCycle(){
  resetOverlap();
  if(!active||playlistHeld)return false;
  if(!playlist.length){active=false;playlistMessage((window.letzT?.("Playlist leer · AUTO_ENTFERNEN hat alle Titel entfernt.") ?? "Playlist leer · AUTO_ENTFERNEN hat alle Titel entfernt."));return false;}
  // Continue alternation even when the previous cycle had an odd number of titles.
  let lane=lastStarted==='A'?'B':'A';
  for(const d of Object.values(decks))clearDeck(d);
  for(const e of playlist){e.eligible=true;e.started=false;e.state='pending';e.lane=lane;lane=lane==='A'?'B':'A';}
  fillDeck(decks.A);fillDeck(decks.B);for(const e of playlist)updatePlaylistRow(e);
  updatePlaylistOverview();
  playlistMessage((window.letzT?.("Playlist beginnt von vorne.") ?? "Playlist beginnt von vorne."));return true;
}
function advance(){if(!active||!autoplay||playlistHeld)return;if(Object.values(decks).some(d=>d.file&&(!d.media.paused&&!d.media.ended||d.playPending===d.loadId)))return;let e=nextEntry();if(!e){if(!restartCycle())return;e=nextEntry();}const d=Object.values(decks).find(d=>d.entry===e);if(d&&e.state!=='error')d.play(true);else playlistMessage((window.letzT?.("Nächster Titel noch nicht spielbereit.") ?? "Nächster Titel noch nicht spielbereit."));}
function removePlayed(){
  const previousEdges=[playlist[0],playlist.at(-1)];
  const removed=[];
  let kept=0;
  for(const entry of playlist){
    if(entry.state==='played'){
      entry.row.remove();
      entry.row=null;
      if(!removed.includes(entry.file.key))removed.push(entry.file.key);
    }else playlist[kept++]=entry;
  }
  playlist.length=kept;
  for(const key of removed)markLibrary(key);
  updatePlaylistEdges(...previousEdges);
  updatePlaylistOverview();
}
function playlistEvent(d,event,media){
  const e=d.entry;
  if(!active||!e)return;
  if(d.retiring){
    if(event==='ended'&&media.ended||event==='error'&&media.error){
      clearDeck(d);
      fillDeck(d);
      updatePlaylistRow(e);
      updatePlaylistOverview();
      if(autoplay)advance();
    }
    return;
  }
  if(d.wrap){
    if(event==='playing'&&!media.paused&&!media.ended)promoteWrap(d);
    else return;
  }
  if((event==='loadedmetadata'||event==='durationchange')&&Number.isFinite(media.duration)){
    e.duration=media.duration;
    updatePlaylistRow(e);
  }
  let state=e.state;
  if(event==='playing'&&!media.paused&&!media.ended){
    if(!e.started)lastStarted=d.id;
    e.started=true;
    state='playing';
  }
  if((event==='waiting'||event==='seeking')&&state==='playing'&&d.wantsPlay&&!media.ended)state='buffering';
  if(event==='seeked'&&state==='buffering'&&d.actuallyPlaying)state='playing';
  if(event==='pause'&&media.paused&&!media.ended&&(state==='playing'||state==='buffering'))state='paused';
  if(event==='error'&&media.error){
    state='error';
    playlistMessage((window.letzT?.("Wiedergabefehler: ") ?? "Wiedergabefehler: ")+e.file.name);
  }
  if(event==='ended'&&media.ended){
    state='played';
    e.started=true;
  }
  if(state===e.state)return;
  e.state=state;
  updatePlaylistRow(e);
  if(state==='played'){
    if(autoRemove)removePlayed();
    const incoming=Object.values(decks).find(x=>x.wrap);
    if(incoming&&!incoming.wantsPlay)clearDeck(incoming);
    fillDeck(d);
    if(!nextEntry()&&!playlistHeld&&!incoming?.wantsPlay)restartCycle();
    if(autoplay)advance();
  }
  updatePlaylistOverview();
}
function toggleButton(button,value){button.setAttribute('aria-pressed',String(value));button.querySelector('strong').textContent=value?(window.letzT?.("AN") ?? "AN"):(window.letzT?.("AUS") ?? "AUS");}
$('#autoplay').addEventListener('click',()=>{autoplay=!autoplay;toggleButton($('#autoplay'),autoplay);if(autoplay){playlistHeld=false;advance();}else for(const d of Object.values(decks))if(d.wrap&&!d.wantsPlay)clearDeck(d);updatePlaylistOverview();checkTransition();});
$('#auto-remove').addEventListener('click',()=>{autoRemove=!autoRemove;toggleButton($('#auto-remove'),autoRemove);if(autoRemove){for(const d of Object.values(decks))if(d.wrap&&!d.wantsPlay)clearDeck(d);removePlayed();}checkTransition();});
// A single transition timer follows media time, not elapsed wall time. Timeupdate/seeked
// also check the threshold when background timers are throttled.
function running(d){return !!d.file&&!d.media.paused&&!d.media.ended&&!d.media.error;}
function otherDeck(d){return decks[d.id==='A'?'B':'A'];}
function holdOtherDeck(d){if(!overlap)return;const other=otherDeck(d);other.wantsPlay=false;other.manualHold=true;other.media.pause();other.note((window.letzT?.("Playlist angehalten.") ?? "Playlist angehalten."));resetOverlap();if(other.retiring){clearDeck(other);fillDeck(other);}}
function clearTransitionTimer(){clearTimeout(transitionTimer);transitionTimer=0;transitionDeadline=0;}
function setVolume(d,value){if(d.media.volume!==value)d.media.volume=value;}
function pairValid(p){return p&&p.from.loadId===p.fromId&&p.to.loadId===p.toId&&p.from.file&&p.to.file;}
function resetOverlap(completed=false){
  clearTransitionTimer();clearTimeout(fadeTimer);fadeTimer=0;
  const p=overlap;overlap=null;if(p)p.finished=completed;
  if(p?.mode===1){
    if(p.from.loadId===p.fromId)setVolume(p.from,completed?0:1);
    if(p.to.loadId===p.toId)setVolume(p.to,1);
  }
}
// Only the active crossfade uses a short timer; the media clock, not the timer,
// determines the complementary gains. Events also update it in background tabs.
function updateFade(){
  const p=overlap;if(!p||p.mode!==1||!pairValid(p))return;
  if(!p.fadeStarted){
    if(!p.to.actuallyPlaying||p.to.media.paused)return;
    p.fadeStarted=true;p.fromStart=p.from.media.currentTime;p.toStart=p.to.media.currentTime;
    p.length=Math.max(0,p.from.media.duration-p.fromStart);
  }
  const fraction=p.length>0?Math.max(0,Math.min(1,(p.from.media.currentTime-p.fromStart)/p.length)):1;
  p.fraction=fraction;
  setVolume(p.from,1-fraction);setVolume(p.to,fraction);
  if(embeddedBEDJ)nativeProgram();
  else if(p.from.file.type==='mp3'&&p.to.file.type==='mp3'){
    if(!document.hidden&&!$('#dj').hidden)drawProgram();
    for(const view of externalViews)drawProgram(view.canvas);
  }
  if(fraction<1&&!fadeTimer&&!p.from.media.paused&&!p.from.media.seeking&&p.from.media.readyState>=3)fadeTimer=setTimeout(()=>{fadeTimer=0;updateFade();},25);
}
function transitionEnded(d){
  if(overlap?.from===d){resetOverlap(true);return;}
  if(overlap?.to===d){resetOverlap();return;}
  // Playlist handoffs already use the native ended event. For manually loaded
  // decks, enabled modes also hand off here if no overlap was possible.
  if(!active&&transitionOn&&!d.transitionSent&&!d.manualHold){
    const next=pendingTarget(d);if(next){d.transitionSent=true;next.play(true);}
  }
}
function pendingTarget(d){
  const other=otherDeck(d);if(!other||running(other)||other.wantsPlay||other.playPending===other.loadId)return null;
  if(!active)return other.file&&other.media.hasAttribute('src')&&!other.manualHold&&!other.transitionSent&&!other.wasPlaying&&!other.media.ended&&other.media.currentTime<.1?other:null;
  if(!autoplay||playlistHeld||!d.entry||d.retiring)return null;
  const next=playlist.find(e=>e.eligible&&!e.started&&e.state!=='played'&&e.state!=='error');
  if(next)return other.entry===next&&!other.wrap&&!other.manualHold?other:null;
  // Preload the next pass while the final title plays; don't repeat a single title over itself.
  if(!autoRemove&&playlist.length>1&&playlist.every(e=>e===d.entry||!e.eligible||e.state==='played')){
    const first=playlist[0];if(first===d.entry)return null;
    if(!other.wrap&&(!other.entry||other.entry.state==='played')){other.load(first.file,first);other.wrap=true;}
    if(other.wrap&&other.entry===first)return other;
  }
  return null;
}
function promoteWrap(d){
  const old=otherDeck(d);if(old.entry&&!old.media.ended)old.retiring=true;
  d.wrap=false;let lane=d.id;
  for(const e of playlist){e.eligible=true;e.started=false;e.state='pending';e.lane=lane;lane=lane==='A'?'B':'A';}
  d.entry.state='loaded';for(const e of playlist)updatePlaylistRow(e);
  if(old.media.ended){clearDeck(old);fillDeck(old);}
  updatePlaylistOverview();
  playlistMessage((window.letzT?.("Playlist beginnt von vorne.") ?? "Playlist beginnt von vorne."));
}
function overlapLength(d,target){const a=d.media.duration,b=target?.media.duration;return Number.isFinite(a)&&a>0?Math.min(transitionSeconds,a/2,Number.isFinite(b)&&b>0?b/2:Infinity):0;}
function markWave(d,start,end,label){
  const duration=d.media.duration,box=d.wave.querySelector('.wave-overlap');
  const valid=(transitionOn||!!overlap)&&d.file&&Number.isFinite(duration)&&duration>0&&end>start;
  const key=valid?`${start}:${end}:${duration}:${label}`:'off';if(key===d.overlapKey)return;d.overlapKey=key;box.hidden=!valid;
  if(valid){box.style.left=`${Math.max(0,start/duration*100)}%`;box.style.width=`${Math.min(100,(end-start)/duration*100)}%`;box.firstElementChild.textContent=label;}
}
function checkTransition(){
  if(!decks.A||!decks.B)return;
  const all=Object.values(decks), playing=all.filter(running);
  if(overlap&&(!pairValid(overlap)||overlap.from.media.ended||overlap.to.media.ended||overlap.from.media.error||overlap.to.media.error||(!overlap.from.wantsPlay&&!overlap.to.wantsPlay)))resetOverlap(!!overlap.from.media.ended);
  updateFade();
  let target=null,source=null,seconds=0;
  if(transitionOn&&transitionMode!==2&&playing.length===1&&!overlap&&(!active||autoplay&&!playlistHeld)){
    source=playing[0];if(source.wantsPlay&&!source.transitionSent){target=pendingTarget(source);seconds=overlapLength(source,target);}
  }
  // With two loaded but idle decks, preview the planned pair; never mark an unavailable transition.
  let previewSource=source,previewTarget=target,previewSeconds=seconds;
  if(transitionOn&&transitionMode!==2&&!playing.length&&!overlap&&!playlistHeld&&(!active||autoplay)){
    const first=active?nextEntry():null;const a=active?all.find(d=>d.entry===first):all.find(d=>d.file&&!d.manualHold&&!d.media.ended);const b=a&&otherDeck(a);
    if(a?.file&&b?.file&&!b.manualHold&&!b.media.ended&&(!active||b.entry&&!b.entry.started)){previewSource=a;previewTarget=b;previewSeconds=overlapLength(a,b);}
  }
  for(const d of all){const duration=d.media.duration;
    if(overlap&&d===overlap.to)markWave(d,overlap.toStart,Math.min(duration,overlap.toStart+overlap.length),(window.letzT?.("Übergang hinein") ?? "Übergang hinein"));
    else if(overlap&&d===overlap.from)markWave(d,overlap.fromStart,duration,(window.letzT?.("Übergang hinaus") ?? "Übergang hinaus"));
    else if(d===previewTarget&&previewSeconds>0)markWave(d,0,previewSeconds,(window.letzT?.("Übergang hinein") ?? "Übergang hinein"));
    else if(d===previewSource&&previewTarget&&previewSeconds>0)markWave(d,duration-previewSeconds,duration,(window.letzT?.("Übergang hinaus") ?? "Übergang hinaus"));
    else markWave(d,0,0,'');
  }
  const info=$('#transition-status');let message=transitionOn?(transitionMode===2?(window.letzT?.("Direkter Wechsel · am Titelende") ?? "Direkter Wechsel · am Titelende"):transitionNames[transitionMode]+' · '+transitionSeconds+' s'):(window.letzT?.("Übergang ausgeschaltet · ") ?? "Übergang ausgeschaltet · ")+transitionNames[transitionMode];
  if(overlap)message=`${transitionNames[overlap.mode]} ${overlap.from.id} → ${overlap.to.id} · ${overlap.length.toFixed(1)} s`;
  else if(target&&seconds>0)message=("Deck " + String(source.id) + " → " + String(target.id) + (window.letzT?.(" ab ") ?? " ab ") + String(time(source.media.duration-seconds)) + "");
  if(info.textContent!==message)info.textContent=message;
  if(!source||!target||!seconds){clearTransitionTimer();return;}
  const remaining=source.media.duration-source.media.currentTime;
  if(remaining>seconds+.02){const delay=Math.max(25,Math.min(2147483647,(remaining-seconds)*1000)),deadline=performance.now()+delay;if(!transitionTimer||Math.abs(deadline-transitionDeadline)>40){clearTransitionTimer();transitionDeadline=deadline;transitionTimer=setTimeout(()=>{transitionTimer=0;transitionDeadline=0;checkTransition();},delay);}return;}
  clearTransitionTimer();
  if(remaining<=0||target.media.readyState<3)return;
  source.transitionSent=true;
  const pair={from:source,to:target,fromId:source.loadId,toId:target.loadId,fromStart:source.media.currentTime,toStart:target.media.currentTime,length:Math.min(seconds,remaining),mode:transitionMode,fadeStarted:false,fraction:0};overlap=pair;
  if(pair.mode===1){setVolume(source,1);setVolume(target,0);}else{setVolume(source,1);setVolume(target,1);}
  target.play(true,true).then(ok=>{if(ok&&overlap===pair)updateFade();if(!ok&&(overlap===pair||pair.finished&&target.loadId===pair.toId)){if(overlap===pair)resetOverlap();if(target.loadId===pair.toId)target.wantsPlay=false; // no retry loop on autoplay/codec rejection
    if(source.media.ended&&active&&autoplay&&!playlistHeld){if(target.wrap)clearDeck(target);advance();}} });
}
$('#transition-toggle').addEventListener('click',()=>{transitionOn=!transitionOn;toggleButton($('#transition-toggle'),transitionOn);if(!transitionOn){for(const d of Object.values(decks))if(d.wrap&&!d.wantsPlay)clearDeck(d);}checkTransition();});
for(const b of document.querySelectorAll('[data-transition-mode]'))b.addEventListener('click',()=>{transitionMode=Number(b.dataset.transitionMode);for(const option of document.querySelectorAll('[data-transition-mode]'))option.setAttribute('aria-pressed',String(option===b));$('#transition-seconds').disabled=transitionMode===2;if(!overlap&&transitionMode===2)for(const d of Object.values(decks))if(d.wrap&&!d.wantsPlay)clearDeck(d);checkTransition();});
$('#transition-seconds').addEventListener('input',e=>{transitionSeconds=Number(e.target.value);$('#transition-value').textContent=transitionSeconds+' s';checkTransition();});
// Every surface uses the same decoded frames and complementary audio gains.
function drawProgram(canvas=$('#program-canvas')){
  if(embeddedBEDJ){nativeProgram();return;}
  if(!programSource||!canvas.clientWidth||!canvas.clientHeight)return;
  const scale=canvas.ownerDocument.defaultView.devicePixelRatio||1;
  const width=Math.max(1,Math.round(canvas.clientWidth*scale));
  const height=Math.max(1,Math.round(canvas.clientHeight*scale));
  if(canvas.width!==width)canvas.width=width;
  if(canvas.height!==height)canvas.height=height;
  const ctx=canvas.getContext('2d',{alpha:false});
  ctx.fillStyle='#000';
  ctx.fillRect(0,0,width,height);
  const pair=overlap?.mode===1&&pairValid(overlap)?overlap:null;
  if(pair){
    ctx.globalCompositeOperation='lighter';
    drawDeckFrame(ctx,pair.from,1-pair.fraction);
    drawDeckFrame(ctx,pair.to,pair.fraction);
    ctx.globalAlpha=1;
    ctx.globalCompositeOperation='source-over';
  }else drawDeckFrame(ctx,programSource,1);
}
function drawDeckFrame(ctx,deck,opacity){
  if(opacity<=0)return;
  const art=deck.file.type==='mp3';
  const image=art?(deck.art.complete&&deck.art.naturalWidth?deck.art:projectLogo):deck.video;
  const width=art?image.naturalWidth:image.videoWidth;
  const height=art?image.naturalHeight:image.videoHeight;
  if(!width||!height||!art&&image.readyState<2)return;
  const scale=Math.min(ctx.canvas.width/width,ctx.canvas.height/height);
  const w=width*scale,h=height*scale;
  ctx.globalAlpha=opacity;
  ctx.drawImage(image,(ctx.canvas.width-w)/2,(ctx.canvas.height-h)/2,w,h);
}
function programVideo(){
  if(embeddedBEDJ)return null;
  const pair=overlap?.mode===1&&pairValid(overlap)?overlap:null;
  const candidates=pair?[pair.to,pair.from]:[programSource];
  return candidates.find(d=>d?.file.type==='mp4'&&d.actuallyPlaying&&running(d))?.video;
}
function cancelProgramFrame(){
  if(programFrame!==null){
    if(programFrameKind)programFrameKind.cancelVideoFrameCallback(programFrame);
    else cancelAnimationFrame(programFrame);
  }
  programFrame=null;
  programFrameKind=null;
}
function scheduleProgramFrame(){
  if(programFrame!==null||document.hidden||$('#dj').hidden)return;
  const video=programVideo();
  if(!video)return;
  const callback=()=>{
    programFrame=null;
    programFrameKind=null;
    drawProgram();
    scheduleProgramFrame();
  };
  if(typeof video.requestVideoFrameCallback==='function'){
    programFrameKind=video;
    programFrame=video.requestVideoFrameCallback(callback);
  }else programFrame=requestAnimationFrame(callback);
}
function syncProgram(){
  if(!decks.A||!decks.B)return;
  const candidates=Object.values(decks).filter(d=>d.file&&(running(d)||d.wantsPlay&&d.playOrder>0&&!d.media.ended&&!d.media.error));
  const next=candidates.sort((a,b)=>b.playOrder-a.playOrder)[0]||null;
  const changed=next!==programSource||(next?.loadId??-1)!==programLoad;
  programSource=next;
  programLoad=next?.loadId??-1;
  const canvas=$('#program-canvas');
  canvas.hidden=embeddedBEDJ||!next;
  $('#program-empty').hidden=!!next;
  const label=next?`${next.file.type==='mp3'?(window.letzT?.("TITELBILD") ?? "TITELBILD"):'LIVE-VIDEO'} · DECK ${next.id} · ${next.file.name}`:'LIVE-VIDEO';
  if($('#program-label').textContent!==label)$('#program-label').textContent=label;
  if(embeddedBEDJ){nativeProgram();return;}
  if(changed||programFrameKind&&programFrameKind!==programVideo()||document.hidden||$('#dj').hidden)cancelProgramFrame();
  if(!document.hidden&&!$('#dj').hidden&&programFrame===null)drawProgram();
  scheduleProgramFrame();
  for(const view of externalViews)updateExternal(view,changed);
}
new ResizeObserver(()=>{if(!document.hidden)drawProgram();}).observe($('.program-video'));

const externalStatus=t=>{$('#external-status').textContent=t;};
function updateExternal(view,force=false){
  view.canvas.hidden=!programSource;
  view.empty.hidden=!!programSource;
  const label=$('#program-label').textContent;
  if(view.label.textContent!==label)view.label.textContent=label;
  if(programSource&&(force||!view.frame)&&!view.win.document.hidden)drawProgram(view.canvas);
  scheduleExternal(view);
}
function scheduleExternal(view){
  if(!programVideo()||view.frame||view.win.document.hidden)return;
  view.frame=view.win.requestAnimationFrame(now=>{
    view.frame=0;
    drawProgram(view.canvas);
    scheduleExternal(view);
  });
}
function addExternalView(view){
  view.win=view.canvas.ownerDocument.defaultView;
  view.frame=0;
  view.paintedAt=-Infinity;
  const update=()=>updateExternal(view,true);
  const resize=new view.win.ResizeObserver(update);
  resize.observe(view.canvas.parentElement);
  view.win.document.addEventListener('visibilitychange',update);
  externalViews.add(view);
  update();
  return ()=>{
    externalViews.delete(view);
    if(view.frame)view.win.cancelAnimationFrame(view.frame);
    resize.disconnect();
    view.win.document.removeEventListener('visibilitychange',update);
  };
}
window.letzAttachPlayer=addExternalView;
function openTabPlayer(){
  if(embeddedBEDJ){nativeBEDJ.ready.then(b=>b.openPlayer('tab')).catch(e=>externalStatus(e.message));return;}
  if(tabWindow&&!tabWindow.closed){tabWindow.focus();return;}
  tabWindow=window.open('player.html','letz-tab-player');
  if(!tabWindow)externalStatus((window.letzT?.("Tab wurde vom Browser blockiert. Pop-ups für dieses Projekt erlauben.") ?? "Tab wurde vom Browser blockiert. Pop-ups für dieses Projekt erlauben."));else externalStatus('');
}
$('#tab-player').addEventListener('click',openTabPlayer);
function buildPipView(win){
  const doc=win.document;doc.title=(window.letzT?.("LETZ BEDJ · BETA_V0.7.1 – Bild in Bild") ?? "LETZ BEDJ · BETA_V0.7.1 – Bild in Bild");
  const stylesheet=doc.createElement('link');stylesheet.rel='stylesheet';stylesheet.href=new URL('player.css',location.href).href;doc.head.append(stylesheet);
  const wrapper=doc.createElement('main');wrapper.className='viewer';const canvas=doc.createElement('canvas');canvas.setAttribute('role','img');canvas.setAttribute('aria-label',(window.letzT?.("Aktuell laufendes Video") ?? "Aktuell laufendes Video"));
  const empty=doc.createElement('p');empty.className='viewer-empty';empty.textContent=(window.letzT?.("Kein Video aktiv") ?? "Kein Video aktiv");
  const controls=doc.createElement('div');controls.className='viewer-controls';const label=doc.createElement('span');const full=doc.createElement('button');full.type='button';full.textContent=(window.letzT?.("⛶ Vollbild im Tab") ?? "⛶ Vollbild im Tab");full.title=(window.letzT?.("Browser erlauben kein echtes Vollbild in einem Always-on-top-PiP-Fenster") ?? "Browser erlauben kein echtes Vollbild in einem Always-on-top-PiP-Fenster");full.addEventListener('click',openTabPlayer);const badge=doc.createElement('span');badge.className='beta-badge';badge.textContent='BETA_V0.7.1';controls.append(badge,label,full);wrapper.append(canvas,empty,controls);doc.body.append(wrapper);
  const detach=addExternalView({canvas,empty,label});win.addEventListener('pagehide',()=>{detach();pipWindow=null;},{once:true});
}
$('#pip-player').addEventListener('click',async()=>{
  if(embeddedBEDJ){nativeBEDJ.ready.then(b=>b.openPlayer('pip')).catch(e=>externalStatus(e.message));return;}
  if(pipWindow&&!pipWindow.closed){pipWindow.focus();return;}
  if(!window.documentPictureInPicture){externalStatus((window.letzT?.("Bild in Bild benötigt einen Browser mit Document Picture-in-Picture (z. B. Chrome oder Edge). Tab-Player bleibt verfügbar.") ?? "Bild in Bild benötigt einen Browser mit Document Picture-in-Picture (z. B. Chrome oder Edge). Tab-Player bleibt verfügbar."));return;}
  try{pipWindow=await window.documentPictureInPicture.requestWindow({width:640,height:400});buildPipView(pipWindow);externalStatus('');}catch(e){externalStatus((window.letzT?.("Bild in Bild konnte nicht geöffnet werden: ") ?? "Bild in Bild konnte nicht geöffnet werden: ")+e.message);}
});
window.addEventListener('pagehide',()=>{pipWindow?.close();tabWindow?.close();for(const d of Object.values(decks))d.releaseMedia();});

function renderLibrary(files){
  const tbody=$('#library');const fragment=document.createDocumentFragment();
  for(const file of files){const row=document.createElement('tr');file.row=row;row.classList.toggle('in-playlist',playlist.some(e=>e.file.key===file.key));row.draggable=true;row.addEventListener('dragstart',e=>{e.dataTransfer.setData('application/x-letz-media',file.key);e.dataTransfer.effectAllowed='copy';});
    const type=row.insertCell();type.className='type';type.textContent=file.type.toUpperCase();const title=row.insertCell();
    for(const [cls,text] of [['filename',file.name],['filepath',file.path]]){const el=document.createElement('span');el.className=cls;el.textContent=text;el.title=text;title.append(el);}
    const assign=row.insertCell();const group=document.createElement('div');group.className='assign';
    for(const id of ['A','B']){const b=document.createElement('button');const symbol=document.createElement('span');symbol.textContent='↗';symbol.setAttribute('aria-hidden','true');b.append(symbol,`Deck ${id}`);b.addEventListener('click',()=>loadManual(decks[id],file));group.append(b);}group.append(makeButton('＋','PLAYLIST',()=>addPlaylist(file)));assign.append(group);fragment.append(row);
  }tbody.append(fragment);updateLibrary();
}
function updateLibrary(){
  $('#empty').hidden=library.length>0;
  $('#library-clear').disabled=!library.length;
}
$('#library-clear').addEventListener('click',()=>{
  libraryRevision++;
  for(const file of library)file.row=null;
  library.length=0;
  $('#library').replaceChildren();
  updateLibrary();
  status((window.letzT?.("Medienbibliothek geleert.") ?? "Medienbibliothek geleert."));
});
async function importMedia(mode){
  const buttons=[$('#files'),$('#folder'),$('#ffmpeg')];buttons.forEach(b=>b.disabled=true);
  try{
    const {files}=await api('import',{mode});
    const revision=++libraryRevision;
    const batchSize=128;
    for(let offset=0;offset<files.length;offset+=batchSize){
      if(revision!==libraryRevision)return;
      const batch=files.slice(offset,offset+batchSize);
      library.push(...batch);
      renderLibrary(batch);
      if(offset+batchSize<files.length)await new Promise(resolve=>setTimeout(resolve,0));
    }
    status(("" + String(files.length) + (window.letzT?.(" Datei(en) hinzugefügt · ") ?? " Datei(en) hinzugefügt · ") + String(library.length) + (window.letzT?.(" insgesamt.") ?? " insgesamt.")));
  }
  catch(e){status(e.message);}finally{buttons.forEach(b=>b.disabled=false);restorePlayback();}
}
function setHeaderHidden(hidden){$('#app-header').hidden=hidden;document.body.classList.toggle('header-collapsed',hidden);$('#header-show').hidden=!hidden;(hidden?$('#header-show'):$('#header-hide')).focus({preventScroll:true});}
$('#header-hide').addEventListener('click',()=>setHeaderHidden(true));$('#header-show').addEventListener('click',()=>setHeaderHidden(false));
$('#files').addEventListener('click',()=>importMedia('files'));$('#folder').addEventListener('click',()=>importMedia('folder'));
$('#ffmpeg').addEventListener('click',async()=>{
  const buttons=[$('#files'),$('#folder'),$('#ffmpeg')];buttons.forEach(b=>b.disabled=true);
  try{const r=await api('ffmpeg',{});ffReady=!!r.ffmpeg;status(ffReady?`FFmpeg: ${r.ffmpeg}`:(window.letzT?.("FFmpeg-Auswahl abgebrochen.") ?? "FFmpeg-Auswahl abgebrochen."));if(ffReady)for(const d of Object.values(decks))if(d.file){d.requestAnalysis();}}
  catch(e){status(e.message);}finally{buttons.forEach(b=>b.disabled=false);restorePlayback();}
});
for(const b of document.querySelectorAll('.nav'))b.addEventListener('click',()=>{for(const n of document.querySelectorAll('.nav')){const active=n===b;n.classList.toggle('active',active);n.setAttribute('aria-pressed',String(active));}for(const id of ['dj','movie'])document.getElementById(id).hidden=id!==b.dataset.page;syncProgram();if(programSource?.file?.type==='mp3'&&!$('#dj').hidden)drawProgram();});
api('status').then(r=>{$('#cpu').textContent=("" + String(r.cpu) + (window.letzT?.(" CPU-Threads · ") ?? " CPU-Threads · ") + String(r.workers) + (window.letzT?.(" Rechen-Worker") ?? " Rechen-Worker"));ffReady=!!r.ffmpeg;if(!ffReady)status((window.letzT?.("Für Waveformen zuerst den FFmpeg-Ordner oben rechts auswählen.") ?? "Für Waveformen zuerst den FFmpeg-Ordner oben rechts auswählen."));else for(const d of Object.values(decks))if(d.file)d.requestAnalysis();}).catch(e=>status(e.message));

window.letzDropTarget=(x,y)=>{
  const el=document.elementFromPoint(x,y); if(!el)return null;
  const deck=el.closest('.deck'); if(deck)return {kind:'deck',deck:deck.dataset.deck};
  if(el.closest('.playlist')){const row=el.closest('tr[data-entry]');const rect=row?.getBoundingClientRect();return {kind:'playlist',entry:row?.dataset.entry||null,after:rect?y>rect.top+rect.height/2:false};}
  if(el.closest('.library'))return {kind:'library'};
  return null;
};
window.letzImportDropped=(records,target)=>{
  if(!target||!records.length)return;
  const added=[], files=[];
  for(const record of records){let file=library.find(x=>x.key===record.key);if(!file){file=record;library.push(file);added.push(file);}files.push(file);}
  if(added.length)renderLibrary(added);
  if(target.kind==='playlist'){
    const row=playlist.find(e=>e.id===target.entry);const before=row?(target.after?playlist[playlist.indexOf(row)+1]:row):null;
    for(const file of files)addPlaylist(file,before,true);
    finishPlaylistBatch();
  }else if(target.kind==='deck'){
    const first=addPlaylist(files[0],null,true);for(const file of files.slice(1))addPlaylist(file,null,true);
    startPlaylist(first,target.deck);
    pumpMetadata();
  }
  status(("" + String(files.length) + (window.letzT?.(" Datei(en) hinzugefügt · ") ?? " Datei(en) hinzugefügt · ") + String(library.length) + (window.letzT?.(" insgesamt.") ?? " insgesamt.")));
};
initializeNativeGeometry();
