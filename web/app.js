'use strict';
const $=id=>document.getElementById(id);
const tv=location.hostname==='dadflix.invalid',video=$('movie');
const store={
 get(key,otherwise=0){try{return JSON.parse(localStorage.getItem('dadflix-'+key))??otherwise}catch{return otherwise}},
 set(key,value){try{localStorage.setItem('dadflix-'+key,JSON.stringify(value))}catch{}}
};
let openings=[],afterIntro=null;
let items=[],page='Start',active=null,group=[],playing=null,serial=0,at=0,duration=0;
let paused=true,timer,previous,readyFile,marks=[],lastSaved=0;
const clock=s=>Math.floor(s/60)+':'+String(Math.floor(s%60)).padStart(2,'0');
const key=f=>f.sha256;
const saved=f=>store.get('pos-'+key(f));
const liked=f=>store.get('list-'+key(f));
const type=f=>f.series?f.series+' · Staffel '+f.season:f.kind;
const description=f=>[type(f),f.year,clock(f.duration),f.width>=3800?'4K':f.height>=1080?'HD':''].filter(Boolean).join('   ·   ');
function button(root,title,action,style=''){
 const el=document.createElement('button');
 el.textContent=title;el.className=style;el.onclick=action;root.appendChild(el);return el
}
function hero(f){
 active=f;
 $('actions').replaceChildren();$('steps').replaceChildren();
 $('cover').hidden=!f;
 $('type').textContent=f?description(f):'DADFLIX';
 $('title').textContent=f?f.title:'Meine Liste';
 $('summary').textContent=f?f.description||'':'Füge deiner Liste einen Film oder eine Folge hinzu.';
 if(!f)return;
 $('cover').src=f.id+'.jpg';
 button($('actions'),saved(f)>0?'▶  Fortsetzen':'▶  Abspielen',()=>start(f));
 if(saved(f)>0)button($('actions'),'Von vorn',()=>start(f,true));
 button($('actions'),liked(f)?'✓  Meine Liste':'＋  Meine Liste',()=>{
  store.set('list-'+key(f),!liked(f));render(page,page==='Meine Liste'?null:f);
  ($('actions').lastChild||document.querySelector('nav button')).focus()
 });
 for(const x of group.slice(0,5)){
  const b=button($('steps'),'',()=>{hero(x);$('actions').firstChild.focus()},x===f?'current':'');
  b.setAttribute('aria-label',x.title)
 }
}
function shelf(label,entries){
 if(!entries.length)return;
 const root=$('shelves'),h=document.createElement('h2'),line=document.createElement('div');
 h.textContent=label;line.className='strip';root.append(h,line);
 for(const f of entries){
  const b=button(line,'',()=>start(f),f.kind==='Short'?'tile portrait':'tile');
  const img=document.createElement('img'),t=document.createElement('strong'),sub=document.createElement('span');
  img.alt='';img.src=f.id+'.jpg';img.loading='lazy';
  t.textContent=f.title;sub.textContent=description(f);b.append(img,t,sub)
 }
}
function render(tab,choice){
 page=tab;
 for(const el of document.querySelectorAll('nav button'))el.setAttribute('aria-current',tab===el.textContent?'page':'false');
 group=items.filter(f=>tab==='Start'||(tab==='Meine Liste'?liked(f):f.kind===({'Filme':'Film','Serien':'Folge','Shorts':'Short'})[tab]));
 $('shelves').replaceChildren();
 hero(choice||group[0]);
 if(tab==='Start')shelf('Weiterschauen',group.filter(f=>saved(f)>0));
 if(tab==='Serien'){
  for(const label of new Set(group.map(type)))shelf(label,group.filter(f=>type(f)===label))
 }else{
  shelf(tab==='Start'?'Heute im Familienkino':tab,group.filter(f=>f.kind!=='Short'));
  shelf('Shorts',group.filter(f=>f.kind==='Short'))
 }
}
function send(action,fields={}){
 return prompt('dadflix-video',JSON.stringify({action,id:serial,...fields}))==='1'
}
function reveal(){
 clearTimeout(timer);$('shade').classList.remove('quiet');
 if(playing&&!paused)timer=setTimeout(()=>$('shade').classList.add('quiet'),3600)
}
function update(time,length){
 at=time;duration=length||playing.duration;
 $('time').textContent=clock(duration);$('elapsed').textContent=clock(at);
 $('track').max=duration;$('track').value=at;
 if(Math.abs(time-lastSaved)>1){save();lastSaved=time}
}
function save(){if(playing&&playing.kind!=='Intro')store.set('pos-'+key(playing),at>2&&at<duration-2?at:0)}
function state(value){
 paused=value;$('play').textContent=value?'▶':'Ⅱ';reveal()
}
function closePlayer(){
 if(!playing)return;
 const f=afterIntro||playing;afterIntro=null;
 save();if(tv)send('stop');else{video.pause();video.removeAttribute('src');video.load()}
 playing=null;readyFile=null;serial++;clearTimeout(timer);
 $('viewer').hidden=true;$('home').hidden=false;document.documentElement.classList.remove('native');
 if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 render(page,f);(previous?.isConnected?previous:$('actions').firstChild)?.focus({preventScroll:true})
}
window.dadflixBack=()=>{if(!playing)return false;closePlayer();return true};
function toggle(){
 if(tv)send(paused?'play':'pause');
 else if(video.paused)video.play().catch(fail);else video.pause()
}
function seek(to,coarse=false){
 to=Math.max(0,Math.min(duration-.04,to));
 if(tv)send('seek',{ms:Math.round(to*1000),coarse});else video.currentTime=to;
 reveal()
}
function fail(){state(true);$('message').textContent='Wiedergabe fehlgeschlagen. Prüfe Datei, Codec und Speicher.'}
window.dadflixState=(id,event,pos,len)=>{
 if(!playing||id!==serial)return;
 if(event==='error')return fail();
 if(event==='ended'&&afterIntro){finishIntro();return}
 if(event==='ended')pos=len;
 update(pos/1000,len/1000);
 if(event==='playing')state(false);
 if(event==='pause'||event==='ended')state(true)
};
video.onplaying=()=>state(false);
video.onpause=()=>{if(playing)state(true)};
video.ontimeupdate=()=>{if(playing&&!tv)update(video.currentTime,video.duration)};
video.onerror=()=>{if(playing&&video.hasAttribute('src'))fail()};
async function enableShare(f,id){
 $('download').hidden=$('share').hidden=true;
 if(tv||!f.share)return;
 $('download').href=f.id+'.mp4';$('download').download=f.id+'.mp4';$('download').hidden=false;
 if(!navigator.canShare||f.size>64*1024*1024)return;
 try{
  const response=await fetch(f.id+'.mp4');
  if(!response.ok)return;
  const file=new File([await response.blob()],f.id+'.mp4',{type:'video/mp4'});
  if(id===serial&&navigator.canShare({files:[file]})){readyFile=file;$('share').hidden=false}
 }catch{}
}
$('share').onclick=async()=>{
 if(!readyFile||!playing?.share)return;
 try{await navigator.share({files:[readyFile],title:playing.title})}
 catch(e){if(e.name!=='AbortError')$('message').textContent='Teilen nicht möglich. MP4 lokal speichern.'}
};
function finishIntro(){
 const next=afterIntro;
 if(!next)return;
 if(tv)send('stop');
 afterIntro=null;playing=null;
 start(next,true,true)
}
video.onended=finishIntro;
function start(f,restart=false,skipIntro=false){
 if(playing)return;
 if(!skipIntro)previous=document.activeElement;
 if(!skipIntro&&f.kind!=='Short'&&(restart||!saved(f))){
  const opening=openings.find(x=>x.winter===DadflixIntro.winter());
  if(opening){afterIntro=f;f=opening;restart=true}
 }
 playing=f;serial++;lastSaved=0;
 const t=restart?0:saved(f);
 marks=store.get('marks-'+key(f),[]);$('marks').hidden=!marks.length;$('marker').hidden=f.kind==='Short';
 $('marker').textContent=afterIntro?'Intro überspringen':'＋ Highlight';
 $('home').hidden=true;$('viewer').hidden=false;$('name').textContent=f.title;$('message').textContent='';
 $('play').focus();state(true);update(t,f.duration);enableShare(f,serial);
 if(tv){
  document.documentElement.classList.add('native');
  if(!send('open',{src:f.id+'.mp4',resuming:t>0,ms:Math.round(t*1000),go:true,volume:+$('volume').value}))fail()
 }else{
  video.volume=+$('volume').value;video.src=f.id+'.mp4';video.currentTime=t;video.play().catch(fail)
 }
}
$('marker').onclick=()=>{
 if(afterIntro)return finishIntro();
 if(!playing||at>=duration||marks.length>=12)return;
 marks=[...new Set([...marks,+at.toFixed(2)])].sort((a,b)=>a-b);
 store.set('marks-'+key(playing),marks);$('marks').hidden=false;
 $('message').textContent='Highlight bei '+clock(at)+' gespeichert';reveal()
};
$('marks').onclick=()=>{$('message').textContent=JSON.stringify({from:playing.id,marks});reveal()};
$('volume').oninput=e=>{if(tv)send('level',{volume:+e.target.value});else video.volume=+e.target.value;reveal()};
$('track').oninput=e=>seek(+e.target.value);
$('play').onclick=toggle;$('back').onclick=closePlayer;
$('plus').onclick=()=>seek(at+10,true);$('minus').onclick=()=>seek(at-10,true);
$('full').hidden=tv||!document.fullscreenEnabled;
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('viewer').requestFullscreen();
$('viewer').onmousemove=reveal;$('shade').onclick=e=>{if(e.target===$('shade')){reveal();toggle()}};
window.onpagehide=save;
document.onkeydown=e=>{
 const k=e.key;
 if(playing){
  const hidden=$('shade').classList.contains('quiet');reveal();
  if(k==='Escape'){e.preventDefault();return closePlayer()}
  if(k===' '||k==='MediaPlayPause'||hidden&&k==='Enter'){e.preventDefault();return toggle()}
  if((hidden||document.activeElement===$('play'))&&['ArrowLeft','ArrowRight'].includes(k)){
   e.preventDefault();return seek(at+(k==='ArrowLeft'?-10:10),true)
  }
  if(k.toLowerCase()==='s'&&!$('marker').hidden)$('marker').click()
 }
 if(!k.startsWith('Arrow')||e.target.tagName==='INPUT'&&['ArrowLeft','ArrowRight'].includes(k))return;
 const buttons=[...document.querySelectorAll('button,input,a[href]')].filter(el=>el.offsetWidth);
 const point=el=>{const r=el.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]};
 const [x,y]=point(document.activeElement);
 const [u,v]={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[k];
 let target,score=Infinity;
 for(const el of buttons){
  const [a,b]=point(el),forward=(a-x)*u+(b-y)*v,cross=Math.abs((a-x)*v+(b-y)*u);
  if(forward>3&&forward+3*cross<score){target=el;score=forward+3*cross}
 }
 e.preventDefault();(target||buttons[0])?.focus()
};
fetch('catalog.json').then(r=>r.json()).then(data=>{
 openings=data.titles.filter(f=>f.kind==='Intro');
 items=data.titles.filter(f=>f.kind!=='Intro');
 for(const name of ['Start','Serien','Filme','Shorts','Meine Liste']){
  button(document.querySelector('nav'),name,e=>{render(name);e.currentTarget.focus()})
 }
 render('Start');
 if(tv)$('actions').firstChild.focus();
}).catch(e=>{console.error(e);$('summary').textContent='Kein lesbarer DADFLIX-Katalog gefunden.'})
