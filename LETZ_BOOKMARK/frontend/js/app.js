import {$,status} from './dom.js';
import {state,copy,cleanTree} from './model.js';
import {getInfo,importFiles,downloadTree} from './api.js';
import {setupEditor,edit,closeContext} from './editor.js';
import {renderSources,renderTarget} from './render.js';
const embedded = new URLSearchParams(location.search).get('embedded') === '1';
if(embedded) {document.body.classList.add('embedded');window.letzExportStatus=status;}
function changed(message,error=false){renderTarget(changed);if(message)status(message,error);}
setupEditor(changed);renderSources(changed);renderTarget(changed);
$('upload').disabled=true;getInfo().then(info=>{state.workers=info.workers;$('upload').disabled=false;$('runtime').textContent=`● Lokal · ${info.workers}/${info.threads} Threads`;}).catch(error=>status(error.message,true));
$('upload').addEventListener('click',()=>$('files').click());
$('files').addEventListener('change',async()=>{const files=Array.from($('files').files);$('files').value='';if(!files.length)return;$('upload').disabled=true;status(`Importiere ${files.length} Datei(en) …`);try{const results=await importFiles(files,state.workers,(done,total)=>status(`Import ${done}/${total} …`));const good=results.filter(item=>!item.error),bad=results.filter(item=>item.error);state.sources.push(...good);renderSources(changed);status(`${good.length} Datei(en) importiert.${bad.length?' Fehler: '+bad.map(item=>`${item.name}: ${item.error}`).join(' | '):''}`,!!bad.length);}catch(error){status(error.message,true);}finally{$('upload').disabled=false;}});
$('copy-all').addEventListener('click',()=>{for(const source of state.sources)copy(source.tree,null);changed('Alle Quelldateien in die Hauptebene übernommen.');});
$('new-folder').addEventListener('click',()=>edit('new',state.folder));
$('export').addEventListener('click',async()=>{$('export').disabled=true;try{if(embedded)status('Export wird vorbereitet …');await downloadTree(cleanTree(state.target));if(!embedded)status('Bookmark-HTML exportiert.');}catch(error){status(error.message,true);}finally{$('export').disabled=!state.target.length;}});
document.addEventListener('click',event=>{if(!$('context').contains(event.target))closeContext();});
document.addEventListener('keydown',event=>{if(event.key==='Escape')closeContext();if(event.ctrlKey&&!event.altKey&&!event.shiftKey&&event.key.toLowerCase()==='y'&&!$('editor').open&&!['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)&&state.selected?.type==='folder'){event.preventDefault();closeContext();edit('rename',state.selected);}});
