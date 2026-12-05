'use strict';
const $=s=>document.querySelector(s);
let detach;
try{if(!window.opener||window.opener.closed||!window.opener.letzAttachPlayer)throw new Error((window.letzT?.("Tab-Player über LETZ BEDJ BETA_V0.7.1 öffnen.") ?? "Tab-Player über LETZ BEDJ BETA_V0.7.1 öffnen."));detach=window.opener.letzAttachPlayer({canvas:$('#canvas'),empty:$('#empty'),label:$('#label')});}catch(e){$('#empty').textContent=e.message;}
$('#fullscreen').addEventListener('click',async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await $('#viewer').requestFullscreen();}catch(e){$('#status').textContent=(window.letzT?.("Vollbild nicht verfügbar: ") ?? "Vollbild nicht verfügbar: ")+e.message;}});
document.addEventListener('fullscreenchange',()=>{$('#fullscreen').lastChild.textContent=document.fullscreenElement?(window.letzT?.(" Vollbild verlassen") ?? " Vollbild verlassen"):' Vollbild';});
$('#close').addEventListener('click',()=>window.close());
window.addEventListener('pagehide',()=>detach?.(),{once:true});
