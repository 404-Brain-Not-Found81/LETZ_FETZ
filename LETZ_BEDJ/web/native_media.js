'use strict';
// QWebChannel carries only commands, playback state and geometry, never media bytes.
const embeddedBEDJ=new URLSearchParams(location.search).has('embedded');
const nativeBEDJ={bridge:null,media:{},failure:'',ready:null};
if(embeddedBEDJ){
  document.body.classList.add("embedded");
  nativeBEDJ.ready=new Promise((resolve,reject)=>{
    if(typeof QWebChannel!=='function'||!window.qt?.webChannelTransport){reject(new Error((window.letzT?.("Native Qt-WebChannel-Verbindung fehlt.") ?? "Native Qt-WebChannel-Verbindung fehlt.")));return;}
    new QWebChannel(qt.webChannelTransport,channel=>{
      const bridge=nativeBEDJ.bridge=channel.objects.bedj;
      bridge.stateChanged.connect((deck,state)=>nativeBEDJ.media[deck]?.accept(JSON.parse(state)));
      bridge.availabilityChanged.connect(message=>{
        nativeBEDJ.failure=message;
        if(!message)for(const m of Object.values(nativeBEDJ.media))if(m.file&&m.error)m.setFile(m.file);
      });
      bridge.availability(message=>{nativeBEDJ.failure=message;resolve(bridge);});
    });
  });
  // The actual command reports a missing bridge when the user selects a file.
  nativeBEDJ.ready.catch(()=>{});
}
class NativeDeckMedia extends EventTarget{
  constructor(deck){super();this.deck=deck;this.generation=0;this.file=null;this.reset();nativeBEDJ.media[deck]=this;}
  reset(){this.readyState=0;this.networkState=0;this.duration=NaN;this.position=0;this.stamp=performance.now();this.paused=true;this.ended=false;this.error=null;this.seeking=false;this.playing=false;this._volume=1;this._play=null;this.hwdec='';this.buffered={length:0};}
  event(name){this.dispatchEvent(new Event(name));}
  send(action,value=null,generation=this.generation){
    return nativeBEDJ.ready.then(bridge=>new Promise((resolve,reject)=>{
      if(generation!==this.generation){reject(new DOMException((window.letzT?.("Quelle gewechselt") ?? "Quelle gewechselt"),'AbortError'));return;}
      bridge.command(this.deck,generation,action,JSON.stringify(value),error=>error?reject(new Error(error)):resolve());
    }));
  }
  fail(error,generation){if(generation!==this.generation)return;this.error={code:4,message:error.message||String(error)};this.paused=true;this.playing=false;this.networkState=0;this.rejectPlay(error);this.event('error');}
  rejectPlay(error){if(this._play){const p=this._play;this._play=null;clearTimeout(p.timer);p.reject(error);}}
  setFile(file){
    this.rejectPlay(new DOMException((window.letzT?.("Quelle gewechselt") ?? "Quelle gewechselt"),'AbortError'));this.generation++;this.file=file;this.reset();this.networkState=2;
    const generation=this.generation;this.send('load',{path:file.path,key:file.key},generation).catch(e=>this.fail(e,generation));
  }
  hasAttribute(name){return name==='src'&&!!this.file;}
  removeAttribute(name){if(name!=='src'||!this.file)return;this.rejectPlay(new DOMException((window.letzT?.("Quelle entladen") ?? "Quelle entladen"),'AbortError'));this.generation++;this.file=null;this.reset();this.send('unload').catch(()=>{});}
  load(){} // native source is opened once via setFile, no HTML preload
  get currentTime(){const elapsed=this.playing&&!this.paused&&!this.seeking&&!this.ended?(performance.now()-this.stamp)/1000:0;return Math.max(0,Math.min(Number.isFinite(this.duration)?this.duration:Infinity,this.position+elapsed));}
  set currentTime(value){if(!this.file||!Number.isFinite(value))return;this.position=Math.max(0,value);this.stamp=performance.now();this.seeking=true;this.ended=false;this.event('seeking');const generation=this.generation;this.send('seek',this.position).catch(e=>this.fail(e,generation));}
  get volume(){return this._volume;}
  set volume(value){value=Math.max(0,Math.min(1,Number(value)));if(!Number.isFinite(value)||value===this._volume)return;this._volume=value;if(this.file){const generation=this.generation;this.send('volume',value).catch(e=>this.fail(e,generation));}}
  play(){
    if(!this.file)return Promise.reject(new Error((window.letzT?.("Keine Datei geladen.") ?? "Keine Datei geladen.")));
    if(this.error&&nativeBEDJ.failure)return Promise.reject(new Error(this.error.message));
    if(this.error)this.setFile(this.file);
    if(this.playing&&!this.paused&&!this.ended)return Promise.resolve();
    if(this._play)return this._play.promise;
    const generation=this.generation;let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});
    this._play={promise,resolve,reject,timer:setTimeout(()=>{if(generation===this.generation){this.rejectPlay(new Error((window.letzT?.("libmpv meldet keine Wiedergabebereitschaft.") ?? "libmpv meldet keine Wiedergabebereitschaft.")));this.pause();}},15000)};
    this.send('play').catch(e=>this.fail(e,generation));return promise;
  }
  pause(){if(!this.file)return;const wasPlaying=!this.paused;this.position=this.currentTime;this.stamp=performance.now();this.paused=true;this.playing=false;this.rejectPlay(new DOMException((window.letzT?.("Wiedergabe pausiert") ?? "Wiedergabe pausiert"),'AbortError'));const generation=this.generation;this.send('pause').catch(e=>this.fail(e,generation));if(wasPlaying)this.event('pause');}
  accept(s){
    if(!this.file||s.generation!==this.generation)return;
    const generation=this.generation,oldReady=this.readyState,oldDuration=this.duration,oldPaused=this.paused,oldEnded=this.ended,oldSeeking=this.seeking,oldPlaying=this.playing;
    const notify=name=>{if(generation===this.generation&&this.file)this.event(name);};
    if(s.error){if(!this.error)this.fail(new Error(s.error),generation);return;}
    this.error=null;this.readyState=s.loaded?4:0;this.networkState=s.loaded?1:2;this.duration=Number.isFinite(s.duration)?s.duration:NaN;this.position=Number.isFinite(s.position)?s.position:0;this.stamp=performance.now();this.paused=!!s.paused;this.ended=!!s.ended;this.seeking=!!s.seeking;this.playing=!!s.playing;this.hwdec=s.hwdec||'';
    if(!oldReady&&this.readyState){notify('loadedmetadata');notify('loadeddata');notify('canplay');}
    else if(this.duration!==oldDuration&&Number.isFinite(this.duration))notify('durationchange');
    if(this.seeking&&!oldSeeking)notify('seeking');
    if(!this.seeking&&oldSeeking)notify('seeked');
    if(this.playing&&!oldPlaying){notify('play');notify('playing');}
    if(this.playing&&this._play&&generation===this.generation){const p=this._play;this._play=null;clearTimeout(p.timer);p.resolve();}
    if(this.ended&&!oldEnded){this.rejectPlay(new Error('Dateiende'));notify('ended');}
    else if(this.paused&&!oldPaused)notify('pause');
    else if(!this.playing&&oldPlaying&&!this.paused)notify('waiting');
    if(this.readyState)notify('timeupdate');
  }
}
let nativeGeometryFrame=0,nativeGeometryLast='';
function scheduleNativeGeometry(){
  if(!embeddedBEDJ||nativeGeometryFrame)return;
  nativeGeometryFrame=requestAnimationFrame(()=>{
    nativeGeometryFrame=0;const rects={};
    const add=(key,element)=>{if(!element||element.closest('[hidden]')||document.hidden)return;const r=element.getBoundingClientRect();if(r.width&&r.height)rects[key]={x:r.x+1,y:r.y+1,w:r.width-2,h:r.height-2};};
    for(const id of ['A','B']){const d=decks[id];if(d?.file?.type==='mp4')add(id,d.el.querySelector('.center'));}
    if(programSource)add('program',$('.program-video'));
    const text=JSON.stringify(rects);if(text!==nativeGeometryLast){nativeGeometryLast=text;nativeBEDJ.ready.then(b=>b.geometry(text)).catch(()=>{});}
  });
}
function initializeNativeGeometry(){
  if(!embeddedBEDJ)return;
  const observer=new ResizeObserver(scheduleNativeGeometry);
  for(const node of [document.body,$('#dj'),$('.program-video'),...Object.values(decks).map(d=>d.el.querySelector('.center'))])observer.observe(node);
  window.addEventListener('resize',scheduleNativeGeometry);window.addEventListener('scroll',scheduleNativeGeometry,true);
  document.addEventListener('visibilitychange',()=>{nativeGeometryLast='';scheduleNativeGeometry();});
  nativeBEDJ.ready.then(b=>b.availabilityChanged.connect(()=>{nativeGeometryLast='';scheduleNativeGeometry();})).catch(()=>{});
  scheduleNativeGeometry();
}
let nativeProgramLast='';
function nativeProgram(){
  if(!embeddedBEDJ)return;
  const pair=overlap?.mode===1&&pairValid(overlap)?overlap:null;
  const layers=pair?[[pair.from.id,1-pair.fraction],[pair.to.id,pair.fraction]]:programSource?[[programSource.id,1]]:[];
  const encoded=JSON.stringify(layers),label=$('#program-label').textContent,key=encoded+'|'+label;
  if(key!==nativeProgramLast){nativeProgramLast=key;nativeBEDJ.ready.then(b=>b.setProgram(encoded,label)).catch(()=>{});}
  scheduleNativeGeometry();
}
