
"use strict";
const $=s=>document.getElementById(s);
const text=(id,s)=>{$(id).textContent=s};
const svg=(path,fill,attrs="")=>`<path d="${path}" fill="${fill}" ${attrs}/>`;
const titles=["Smoke test","Learn failure","Replay load","Verify fix"];
const names=["Preview","Recorded","Blocked","Approved"];
const notes=["Check one order","Store the first incident","Test the same build","Restore capacity"];
let n=4, active=-1, data=null, busy=false;
const grad=(id,a,b)=>`<linearGradient id="${id}" x2="0.35" y2="1"><stop stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
function draw(q,p,served){
 const done=served!==undefined, fail=done&&served<q;
 const tint=done?(fail?"#e65c45":"#0b9873"):"#3761ef";
 const isGate=active===2||active===3;
 const gateColor=done?tint:"#536687";
 const fill=done?(fail?"#ffede5":"#dcfbef"):"#eef2fb";
 let out=`<defs>${grad("db","#6389ff","#2143ce")}${grad("blue","#83a5ff","#4164eb")}${grad("back","#ffffff","#e4ecfb")}${grad("face","#3f73ff","#2540cc")}
 <filter id="shade" x="-50%" y="-50%" width="200%" height="220%"><feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#15377e" flood-opacity=".13"/></filter></defs>`;
 const line=(d,col)=>`<path d="${d}" stroke="${col}" fill="none" stroke-opacity=".45" stroke-width="2.5"/><path d="${d}" stroke="${col}" class="pulse" fill="none" stroke-width="4.5"/>`;
 const pitch=Math.min(46,176/Math.max(q-1,1));
 for(let i=0;i<q;i++){
  const y=118+pitch*(i-(q-1)/2);
  const ty=118+(y-118)*.38;
  const col=done?(i>=served?"#ed6550":"#119870"):"#4e73ef";
  out+=line(`M204 ${y}H270 C325 ${y} 319 ${ty} 372 ${ty} H444`,col);
  const scale=Math.min(1,pitch/39);
  out+=`<g transform="translate(150,${y}) scale(1,${scale})">
  <path d="M-48 -17h96q5 0 5 5v6a6 6 0 0 0 0 12v6q0 5-5 5h-96q-5 0-5-5v-6a6 6 0 0 0 0-12v-6q0-5 5-5Z" fill="${done?(i>=served?'#ffedea':'#e0f9ef'):'#e8efff'}" stroke="${col}" stroke-width="1.7"/>
  <path d="M-21 -16V16" stroke="${col}" stroke-dasharray="4 3" stroke-width="1.6"/>
  <circle cx="-36" cy="0" r="5" fill="${col}"/>
  <g stroke="${col}" stroke-width="3" stroke-linecap="round"><path d="M-10 -4h24m-24 9H6"/>${done?`<path d="${i>=served?'M27 -5l10 10m0-10L27 5':'M25 0l5 5 9-10'}" fill="none"/>`:'<path d="M27 -5V5m5-10V5m6-10V5"/>'}</g></g>`;
 }
 out+=line("M559 118H792",tint);
 out+=`<circle cx="672" cy="118" r="16" fill="white" stroke="${tint}" stroke-width="2"/><path d="M665 118h14m-6-6 6 6-6 6" stroke="${tint}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>`;
 out+=`<g filter="url(#shade)"><path d="M403 167Q388 176 404 185L484 219Q500 225 516 219L596 185Q612 176 597 167L516 134Q500 127 484 134Z" fill="#dce6ff" stroke="#b7ceff" stroke-width="2"/>`;
 for(let i=0;i<3;i++){
  const y=143-39*i;
  out+=`<g transform="translate(500 ${y})"><path d="M-70 0V28C-70 60 70 60 70 28V0Z" fill="url(#db)" stroke="#213fc5" stroke-width="1.5"/><ellipse rx="70" ry="24" fill="url(#blue)" stroke="#2b50d3" stroke-width="1.8"/><path d="M-59 14Q-55 17-47 19V40Q-55 38-59 35Z" fill="#b4cbff" opacity=".24"/><circle cx="45" cy="31" r="3.5" fill="#eefbff"/><circle cx="56" cy="26" r="3.5" fill="#8ad5ff"/></g>`;
 }
 out+=`<ellipse cx="500" cy="64" rx="54" ry="16" stroke="#a1bbff" stroke-width="2" fill="none"/></g>`;
 out+=`<g transform="translate(850 119)" filter="url(#shade)">
 <path d="M0-80 72-53V-7Q72 53 0 86-72 53-72-7V-53Z" fill="url(#back)" stroke="#bac9e2" stroke-width="2.4"/>
 <path d="M0-68 61-45V-6Q61 45 0 73-61 45-61-6V-45Z" fill="${fill}" stroke="${gateColor}" stroke-width="3"/>
 <path d="M0-65 58-43V-5Q58 41 0 70Z" fill="${gateColor}" opacity=".09"/>
 ${done?svg(fail?"M-18-19 18 17M-18 17 18-19":"M-24 0-7 18 28-21","none",`stroke="${gateColor}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"`):[-19,0,19].map(x=>`<circle cx="${x}" cy="-2" r="5" fill="${gateColor}"/>`).join("")}</g>`;
 $("network").innerHTML=out;
 text("requests",q===1?"1 shopper":`${q} shoppers`);text("pool",p+" connections");
 text("gate",isGate?names[active]:done?names[active]:"Release gate");
 text("gateHint",done?`${served} of ${q} served`:"Waiting for results");
}
function render(){
 const step=data?.steps[active], check=step?.checks.at(-1);
 const mood=step?(check.missed?'bad':'good'):'neutral';
 document.body.dataset.mood=mood;
 document.body.classList.toggle("running",busy);
 text('amount',n);
 $('less').disabled=busy||n===4;$('more').disabled=busy||n===10;$('go').disabled=busy;
 $('go').querySelector('span').textContent=busy?'Running…':data?'Run again':'Run pipeline';
 text('badge',busy?"Testing":step?names[active]:"Ready to test");
 text('symbol',mood==='bad'?"!":mood==='good'?"✓":"i");
 text('title',busy?"Running isolated checkout tests…":step?[
 "A single order passes with three connections.",
 `The agent stored a failed test with ${n} shoppers.`,
 `The agent predicted ${step.forecast} missed ${step.forecast===1?'order':'orders'}. The replay confirmed it.`,
 `All ${n} shoppers got through after the fix.`
 ][active]:"One shopper can pass. Can "+n+"?");
 text('detail', busy?"The agent starts a new process for each stage.":step?[
 "The first test checks one shopper. Select Replay load to see how this build handles a crowd.",
 `${check.missed} requests missed a connection. The incident was saved as ${step.id}.`,
 `It recalled ${step.incident} and stopped the release. Select Verify fix to check the repair.`,
 `The gate approved the ten-connection build for temporary staging. The test environment was then cleared.`
 ][active]:"Run the pipeline to see which test a previous failure brings back.");
 text('progress',data?"Select a stage to inspect":"4 stages");
 $('download').hidden=!data;
 draw(check?.shoppers||n,step?.pool||3,check?.served);
 $('stages').innerHTML=titles.map((name,i)=>{
  let c=data?.steps[i]?.checks.at(-1);
  return `<button type="button" data-i="${i}" class="stage ${c?(c.missed?'bad':'good'):''}" aria-pressed="${i===active}" ${!data?"disabled":""}><span class="top"><span class="num">0${i+1}</span><span class="result">${c?names[i]:""}</span></span><strong>${name}</strong><span class="desc">${c?`${c.served}/${c.shoppers} served · ${data.steps[i].pool} connections`:notes[i]}</span></button>`;
 }).join('');
}
$('stages').onclick=e=>{
 const b=e.target.closest('button');
 if(!b||!data)return;
 active=+b.dataset.i;
 render();
 $('stages').children[active].focus({preventScroll:true});
};
for(const [id,d] of [['less',-1],['more',1]])$(id).onclick=()=>{
 n=Math.max(4,Math.min(10,n+d));data=null;active=-1;$('error').hidden=true;render();
};
$('go').onclick=async()=>{
 if(busy)return;
 busy=true; data=null; active=-1;$('error').hidden=true;render();
 try{
  const r=await fetch('/api/run?shoppers='+n,{method:"POST",headers:{"X-Sentinel-Lab":"1"},signal:AbortSignal.timeout(50000)});
  const result=await r.json();
  if(!r.ok)throw Error(result.error);
  data=result;active=2;
 }catch(err){
  text("error",err.message?.startsWith("A test is")?err.message:"The run did not finish. Wait a moment and try again.");
  $('error').hidden=false;
 }finally{busy=false;render()}
};
$('download').onclick=()=>{
 if(!data)return;
 const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));
 a.download="sentinel-"+data.steps[1].id+".json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
function show(watch){
 $('video').hidden=!watch;$('help').hidden=watch;
 text("heading",watch?"Hindsight replay":"How memory works");
 if(!$('modal').open)$('modal').showModal();
 if(watch)document.querySelector('video').play().catch(()=>{});
}
$('modal').onclose=()=>document.querySelector('video').pause();
$('watch').onclick=$('showVideo').onclick=()=>show(true);
$('how').onclick=()=>show(false);
$('close').onclick=()=>$('modal').close();

render();
