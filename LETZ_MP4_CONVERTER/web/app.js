'use strict';
const $ = id => document.getElementById(id);
let state = null, pending = false, fault = '', stopped = false, requestNo = 0, appliedNo = 0;
const embedded = new URLSearchParams(location.search).get('embedded') === '1';
if(embedded) document.body.classList.add('letz-embedded');
let embeddedVisible = true, pollTimer = 0, polling = false;
const labels = {analyzing:(window.letzT?.("Analyse läuft") ?? "Analyse läuft"),ready:(window.letzT?.("Bereit") ?? "Bereit"),queued:(window.letzT?.("Wartet") ?? "Wartet"),converting:(window.letzT?.("Konvertierung läuft") ?? "Konvertierung läuft"),done:(window.letzT?.("Abgeschlossen") ?? "Abgeschlossen"),failed:(window.letzT?.("Konvertierung fehlgeschlagen") ?? "Konvertierung fehlgeschlagen"),invalid:(window.letzT?.("Datei nicht verwendbar") ?? "Datei nicht verwendbar")};
function make(tag, cls, text) { const e=document.createElement(tag); if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e; }
function createRow(job, output) {
  const row=make('article','file-row');row.id=(output?'out-':'in-')+job.id;
  const img=make('img','cover');img.alt='Cover';img.loading='lazy';row.append(img);
  const data=make('div','file-data');row.append(data);
  data.append(make('div','file-title'),make('div','file-name'),make('div','file-path'));
  if(output){data.append(make('div','output-badge',(window.letzT?.("✓  MP3 KONVERTIERT") ?? "✓  MP3 KONVERTIERT")));}
  else {const stat=make('div','file-status');stat.append(make('span','state-label'),make('span','pct'));data.append(stat);const progress=make('div','progress');progress.setAttribute('role','progressbar');progress.setAttribute('aria-valuemin','0');progress.setAttribute('aria-valuemax','100');progress.append(make('div','bar'));data.append(progress,make('div','file-error'));}
  $(output?'outputs':'inputs').append(row);return row;
}
function setText(el,value){if(el.textContent!==value)el.textContent=value;}
function updateRow(job, output=false) {
  const row=$( (output?'out-':'in-')+job.id ) || createRow(job,output);
  setText(row.querySelector('.file-title'),output?job.output_title:job.title);
  setText(row.querySelector('.file-name'),output?job.output.split(/[\\/]/).pop():job.name);
  setText(row.querySelector('.file-path'),output?job.output:job.path);
  const img=row.querySelector('img'); const src=(output?job.output_cover:job.cover)?`api/cover/${output?'output':'input'}/${job.id}?v=${job.cover_revision}`:'placeholder.png';
  if(img.getAttribute('src')!==src)img.src=src;
  if(!output){const pct=Number(job.progress)||0, label=labels[job.status]||job.status, value=pct.toFixed(1);
    setText(row.querySelector('.state-label'),label);setText(row.querySelector('.pct'),`${value} %`);
    const bar=row.querySelector('.bar'), progress=row.querySelector('.progress');
    if(progress.getAttribute('aria-valuenow')!==value){bar.style.transform=`scaleX(${pct/100})`;progress.setAttribute('aria-valuenow',value);}
    const aria=`${job.name}: ${label}`;if(progress.getAttribute('aria-label')!==aria)progress.setAttribute('aria-label',aria);
    setText(row.querySelector('.file-error'),job.error||'');}
}
function text(id,value){const el=$(id), next=String(value);if(el.textContent!==next)el.textContent=next;}
function render(){if(!state)return;const locked=pending||state.busy||state.analyzing>0||state.active>0||state.queued>0;
  text('cpu',state.cpu);text('budget',state.budget);text('limit',state.limit);text('limit-info',((window.letzT?.("Automatisch · ") ?? "Automatisch · ") + String(state.budget) + (window.letzT?.(" Worker (Threads − 1)") ?? " Worker (Threads − 1)")));
  text('tool-label',state.tools_ready?'FFMPEG ONLINE':'FFMPEG OFFLINE');$('tool-indicator').classList.toggle('online',state.tools_ready);
  $('tools').disabled=locked;for(const id of ['single','multiple','folder'])$(id).disabled=locked||!state.tools_ready;
  $('minus').disabled=true;$('plus').disabled=true;
  $('start').disabled=locked||!state.tools_ready||state.ready===0;
  $('clear-inputs').disabled=locked||state.total===0;
  $('clear-outputs').disabled=pending||state.done===0;
  text('notice',fault||state.notice);$('notice').classList.toggle('error',Boolean(fault)||state.notice.includes('fehlgeschlagen'));
  for(const [id,n] of [['count',state.total],['active',state.active],['done',state.done],['failed',state.failed]])text(id,String(n).padStart(2,'0'));
  text('output-dir',state.output_dir||(window.letzT?.("Wird bei der ersten MP4-Auswahl festgelegt.") ?? "Wird bei der ersten MP4-Auswahl festgelegt."));
  $('input-empty').hidden=state.total>0;$('output-empty').hidden=state.done>0;
  window.dispatchEvent(new Event('letz-state'));
}
async function refresh(){
  const seq=++requestNo, since=state?state.revision:-1;
  const r=await fetch(`api/state?since=${since}`,{cache:'no-store'});
  if(!r.ok)throw Error((window.letzT?.("Lokaler Server nicht erreichbar.") ?? "Lokaler Server nicht erreichbar."));
  const next=await r.json();
  if(seq<appliedNo||(state&&next.revision<state.revision))return;
  appliedNo=seq;const previous=state?state.revision:-1;state=next;
  if(fault===(window.letzT?.("Verbindung zum lokalen Tool unterbrochen.") ?? "Verbindung zum lokalen Tool unterbrochen."))fault='';
  // Revisions describe DOM synchronization, not cached media computations.
  if(next.reset){
    const inputs=new Set(),outputs=new Set();
    for(const j of next.jobs){if(j.input_visible)inputs.add('in-'+j.id);if(j.output)outputs.add('out-'+j.id);}
    for(const [id,keep] of [['inputs',inputs],['outputs',outputs]])$(id).querySelectorAll('.file-row').forEach(row=>{if(!keep.has(row.id))row.remove();});
  }
  for(const j of next.jobs){if(j.input_visible&&(j.revision>previous||!$('in-'+j.id)))updateRow(j);if(j.output&&(j.revision>previous||!$('out-'+j.id)))updateRow(j,true);}
  render();
}
async function poll(){if(stopped||!embeddedVisible||polling)return;polling=true;clearTimeout(pollTimer);try{await refresh();}catch(e){fault=(window.letzT?.("Verbindung zum lokalen Tool unterbrochen.") ?? "Verbindung zum lokalen Tool unterbrochen.");render();if(!state)$('notice').textContent=fault;}finally{polling=false;if(!stopped&&embeddedVisible)pollTimer=setTimeout(poll,document.hidden?2500:state&&(state.active||state.busy||state.analyzing)?350:1500);}}
window.letzSetEmbeddedVisible = visible => {
  embeddedVisible=Boolean(visible);
  if(!embeddedVisible){clearTimeout(pollTimer);window.dispatchEvent(new Event('letz-tool-hidden'));}
  else poll();
};
async function action(route,body){if(pending)return;pending=true;fault='';render();try{const r=await fetch('api/'+route,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});const result=await r.json();if(!r.ok)throw Error(result.error||(window.letzT?.("Anfrage fehlgeschlagen") ?? "Anfrage fehlgeschlagen"));await refresh();}catch(e){fault=e.message;}finally{pending=false;render();}}
for(const el of document.querySelectorAll('[data-kind]'))el.addEventListener('click',()=>action('select',{kind:el.dataset.kind}));
$('minus').addEventListener('click',()=>action('limit',{value:state.limit-1}));$('plus').addEventListener('click',()=>action('limit',{value:state.limit+1}));$('start').addEventListener('click',()=>action('start',{}));
$('clear-inputs').addEventListener('click',()=>action('clear-inputs',{}));$('clear-outputs').addEventListener('click',()=>action('clear-outputs',{}));
function showView(trimmer){$('converter-view').hidden=trimmer;$('trimmer-view').hidden=!trimmer;$('nav-converter').setAttribute('aria-pressed',String(!trimmer));$('nav-trimmer').setAttribute('aria-pressed',String(trimmer));window.dispatchEvent(new Event('letz-view'));}
$('nav-converter').addEventListener('click',()=>showView(false));$('nav-trimmer').addEventListener('click',()=>showView(true));
for(const el of document.querySelectorAll('#converter-view button'))el.disabled=true;window.addEventListener('pagehide',()=>{stopped=true;clearTimeout(pollTimer);});window.addEventListener('pageshow',e=>{if(e.persisted){stopped=false;poll();}});document.addEventListener('visibilitychange',()=>{if(!document.hidden&&!stopped&&embeddedVisible)poll();});poll();
