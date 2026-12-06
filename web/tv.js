/* ---------- TV: LRT Radijas fone + ekranas neužgęsta ---------- */
(()=>{
const Q=new URLSearchParams(location.search);
const STREAM="https://stream-live.lrt.lt/radijas/master.m3u8";
const VOL=Math.max(0,Math.min(1,parseFloat(Q.get("vol")??"1")||0));
const ON=Q.get("radio")!=="0";
const ind=document.getElementById("radio-ind"), go=document.getElementById("radio-go"), v=document.getElementById("radio-v");
function state(s){ ind.className=s==="groja"?"ok":"wait"; ind.innerHTML=`📻 LRT Radijas · <b>${s}</b>`; }

/* --- ekranas neužgęsta --- */
let lock=null;
async function wake(){ try{ if("wakeLock" in navigator && !lock && document.visibilityState==="visible"){
  lock=await navigator.wakeLock.request("screen"); lock.addEventListener("release",()=>{lock=null;}); } }catch(e){} }
document.addEventListener("visibilitychange",wake); wake(); setInterval(wake,60e3);

if(!ON){ ind.style.display="none"; return; }

/* --- grotuvas --- */
let hls=null, retry=null, blocked=false, lastT=0, lastMove=Date.now(), useNative=false, fails=0;
const NATIVE=!!v.canPlayType("application/vnd.apple.mpegurl");
v.volume=VOL; v.muted=false;
function clean(){ if(hls){ try{hls.destroy();}catch(e){} hls=null; } v.removeAttribute("src"); try{v.load();}catch(e){} }
function again(why){
  if(blocked) return;
  // jei naršyklė moka HLS ir pati – kas antrą kartą bandom kitu būdu (padeda nuo CORS / MSE bėdų)
  fails++; if(NATIVE && window.Hls && Hls.isSupported()) useNative = fails%2===1;
  state("jungiasi"); clearTimeout(retry); retry=setTimeout(start,10e3);
}
function play(){
  const p=v.play();
  if(p&&p.catch) p.catch(e=>{
    if(e&&e.name==="NotAllowedError"){ blocked=true; state("laukia OK"); go.classList.add("show"); go.focus(); }
    else again(e&&e.name);
  });
}
function start(){
  clearTimeout(retry); clean(); state("jungiasi"); lastMove=Date.now();
  if(window.Hls && Hls.isSupported() && !useNative){
    hls=new Hls({lowLatencyMode:false,capLevelToPlayerSize:false,startLevel:0,maxBufferLength:20,manifestLoadingMaxRetry:2,levelLoadingMaxRetry:2,fragLoadingMaxRetry:3});
    hls.on(Hls.Events.MANIFEST_PARSED,(_,d)=>{          // silpniausias variantas (540p) – reikia tik garso
      let lo=0; d.levels.forEach((l,i)=>{ if((l.bitrate||1e12)<(d.levels[lo].bitrate||1e12)) lo=i; });
      hls.autoLevelCapping=lo; hls.currentLevel=lo; hls.nextLevel=lo; play();
    });
    hls.on(Hls.Events.ERROR,(_,d)=>{ if(d.fatal) again(d.details); });
    hls.loadSource(STREAM); hls.attachMedia(v);
  } else if(NATIVE){
    v.src=STREAM; play();
  } else { state("nepalaikoma"); }
}
v.addEventListener("playing",()=>{ blocked=false; fails=0; go.classList.remove("show"); state("groja"); lastMove=Date.now(); });
v.addEventListener("timeupdate",()=>{ if(v.currentTime!==lastT){ lastT=v.currentTime; lastMove=Date.now(); } });
v.addEventListener("error",()=>again("error"));
v.addEventListener("ended",()=>again("ended"));
v.addEventListener("waiting",()=>{ if(!blocked) state("jungiasi"); });
// sargas: jei garsas „užstrigo“ >20 s – jungiamės iš naujo
setInterval(()=>{ if(!blocked && !v.paused && Date.now()-lastMove>20e3){ lastMove=Date.now(); again("stall"); } },5e3);

/* --- pultas: OK / Enter / Play --- */
function unlock(){ if(!blocked) return; blocked=false; go.classList.remove("show"); v.muted=false; v.volume=VOL; play(); }
go.addEventListener("click",unlock);
addEventListener("keydown",e=>{
  if(blocked && ["Enter"," ","MediaPlayPause","MediaPlay","Select","Accept"].includes(e.key) || blocked && [13,23,32,179,415].includes(e.keyCode)){
    e.preventDefault(); unlock(); }
  else if(blocked && /^Arrow/.test(e.key)){ e.preventDefault(); go.focus(); }
});
addEventListener("pointerdown",unlock);

start();
})();
/* ---------- pultas: rodyklės tarp kortelių, OK – priartinti / atitolinti, Atgal – atitolinti ---------- */
(()=>{
const box=document.getElementById("cards"); let fid=null;
const cards=()=>[...box.querySelectorAll(".card")];
box.addEventListener("focusin",e=>{ const c=e.target.closest(".card"); if(c) fid=c.dataset.id; });
// kortelės perpiešiamos kas 20 s – grąžinam fokusą
new MutationObserver(()=>{ if(fid && (!document.activeElement || document.activeElement===document.body)){
  const c=box.querySelector(`.card[data-id="${fid}"]`); c&&c.focus({preventScroll:true}); } }).observe(box,{childList:true});
addEventListener("keydown",e=>{
  if(e.defaultPrevented) return;
  const go=document.getElementById("radio-go"); if(go && go.classList.contains("show")) return;   // radijas laukia OK
  const L=cards(); if(!L.length) return;
  const cur=document.activeElement&&document.activeElement.closest?document.activeElement.closest(".card"):null;
  const i=cur?L.indexOf(cur):-1;
  const k=e.key, kc=e.keyCode;
  if(/^Arrow/.test(k)){
    e.preventDefault();
    if(i<0){ L[0].focus(); return; }
    // tinklelis: LT per visą plotį, kitos – 2 stulpeliai
    let j=i;
    if(k==="ArrowDown") j = i===0?1:Math.min(L.length-1,i+2);
    if(k==="ArrowUp")   j = i<=2?0:i-2;
    if(k==="ArrowRight") j = i===0?1:(i%2===1&&i+1<L.length?i+1:i);
    if(k==="ArrowLeft")  j = i===0?0:(i%2===0?i-1:i);
    L[j].focus();
  } else if((k==="Enter"||kc===13||kc===23) && cur){
    e.preventDefault(); cur.click();
  } else if(k==="Escape"||k==="Backspace"||k==="GoBack"||k==="BrowserBack"||kc===4){
    const open=document.querySelector(".card.sel");
    if(open){ e.preventDefault(); open.click(); }
  }
});
})();
