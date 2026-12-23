"use strict";
const $ = id => document.getElementById(id);
const standard = {C:192,T:192,g:1,eta:1,q:2,f:3,d:6,locked:false};
const cases = [
  ["192 · Two equally good plans",{}],
  ["48 · Savings without more output",{C:48,T:48,f:0,locked:true}],
  ["231 · Compatible minima",{C:231,T:231,f:1,d:3,locked:true}],
  ["232 · Conflicting minima",{C:232,T:232,f:1,d:3,locked:true}],
  ["65 · A gap in spending",{C:65,T:65,f:2,q:0,d:20}],
  ["14 of 17 · Spare time",{C:14,T:17,q:0,f:1,d:3}],
  ["17 of 17 · No spare time",{C:17,T:17,q:0,f:1,d:3}],
  ["109 · Full transfer",{C:109,T:109,q:0,f:0,d:0,g:"1/9"}],
  ["192 · Long open waits",{q:0,f:0,d:24}],
];
const fields = [
  ["limits","C","Compute budget",1,1000,1,"Active units available"],
  ["limits","T","Deadline",1,2000,1,"Elapsed time slots"],
  ["tech","g","Science gain",0.01,4,0.01,"Added output per upgrade · g"],
  ["tech","eta","Recursive efficiency",0,1,0.01,"Transfer to development · η"],
  ["cost","f","Setup cost",0,1000,1,"Active units per adoption"],
  ["cost","d","Adoption wait",0,2000,1,"Time slots per adoption"]
];
const policies = {A:["Direct science","#93a4c3"], B:["Fixed developer","#6684d4"],
  One:["Up to one adoption","#536bd8"], R:["Recursive","#354ff0"]};
const labels = {science:"Science",setup:"Setup",work:"Development",locked:"Locked",idle:"Idle"};
const num = v => {const [a,b=1]=String(v).split("/");return Number(a)/Number(b)};
const fmt = n => n && Math.abs(n)<0.001 ? n.toPrecision(3) : n.toLocaleString("en-US",{maximumFractionDigits:3});
const percent = x => x>0 && x<0.00005 ? "<0.01%" : (100*x).toFixed(2)+"%";
const signed = x => (x>0?"+":"")+fmt(x);
const text = (id,value) => {$(id).textContent=value};
const key = (kind,name,value="")=>`<span><i class="${kind}"></i>${name} <b>${value}</b></span>`;
let project, policy, plan, path, last, pending, seq=0, timer;
const mobile=matchMedia("(max-width:810px)");
$("controls").open=!mobile.matches;
mobile.addEventListener("change",e=>$("controls").open=!e.matches);
function drawWave(){
  let lines='<defs><linearGradient id="ink"><stop stop-color="#879ff0" stop-opacity="0"/><stop offset=".4" stop-color="#5d79ea"/><stop offset="1" stop-color="#314df4"/></linearGradient></defs>';
  for(let i=0;i<39;i++){
    const a=i/38;
    lines+=`<path d="M0 ${112+28*a} C135 ${110-75*a}, 130 ${12+153*a}, 242 ${70+52*a} S355 ${180-202*a}, 460 ${13+69*a}" fill="none" stroke="url(#ink)" stroke-width=".96" opacity="${0.44+a*.43}"/>`;
  }
  $("wave").innerHTML=lines;
}
function resetView(){policy="R";plan=0;path=0}
function sync(k){
  const r=$(k+"Range");
  $(k).value=project[k];
  r.value=num(project[k]);
  r.style.setProperty("--fill",(100*(+r.value-r.min)/(r.max-r.min))+"%");
}
function load(i){
  project={...standard,...cases[i][1]};
  resetView();
  $("preset").value=i;
  for(const [,k] of fields)sync(k);
  $("q").value=project.q;
  document.querySelector(`input[value="${project.locked?'locked':'open'}"]`).checked=true;
  run();
}
function manual(){
  resetView();
  $("preset").value="custom";
  run(100);
}
function buildInputs(){
  cases.forEach(([title],i)=>$("preset").add(new Option(title,i)));
  const custom=new Option("Custom project","custom");
  custom.disabled=true;
  $("preset").add(custom);
  $("preset").onchange=e=>load(+e.target.value);
  $("reset").onclick=()=>load(0);
  for(const [group,k,name,min,max,step,hint] of fields){
    const unit=step===1;
    $(group).insertAdjacentHTML("beforeend",`<div class="control"><div class="line">
      <label for="${k}">${name}</label><input id="${k}" type="${unit?'number':'text'}" inputmode="${unit?'numeric':'decimal'}" min="${min}" max="${max}" step="${step}" aria-describedby="${k}help"></div>
      <input type="range" id="${k}Range" aria-label="${name} slider" min="${min}" max="${max}" step="${step}">
      <small id="${k}help">${hint}</small></div>`);
    const box=$(k),slider=$(k+"Range");
    slider.oninput=()=>{project[k]=+slider.value;sync(k);manual()};
    box.oninput=()=>{
      let val=box.value.trim(), x=num(val);
      const valid=/^(?:\d+(?:\.\d{1,6}|\/\d{1,6})?|\.\d{1,6})$/.test(val);
      if(!valid || !(x>=min && x<=max) || (unit && !Number.isInteger(x))){
        clearTimeout(timer);seq++;fail(`${name} must be ${unit?"an integer ":""}between ${min} and ${max}.`);return;
      }
      project[k]=unit?x:val;
      slider.value=x;
      slider.style.setProperty("--fill",(100*(x-min)/(max-min))+"%");
      manual();
    };
    box.onchange=()=>{sync(k);run()};
    box.onblur=()=>{if(box.value!==String(project[k])){sync(k);run()}};
  }
  $("q").onchange=e=>{project.q=+e.target.value;manual()};
  document.querySelectorAll('input[name=mode]').forEach(r=>r.onchange=()=>{
    project.locked=r.value==="locked";manual()
  });
  $("path").oninput=e=>{
    const current=last.plans[plan], val=+e.target.value;
    if(!Number.isInteger(val)||val<1||val>current.count)return;
    path=val-1;run();
  };
  $("path").onblur=()=>$("path").value=path+1;
  for(const id of ["learn","about"])$(id).onclick=()=>$("guide").showModal();
  $("close").onclick=()=>$("guide").close();
  $("csv").onclick=download;
}
function fail(msg){
  text("err",msg);$("err").hidden=false;text("live","Check inputs");
  $("report").inert=true;$("report").setAttribute("aria-busy","false");
}
function run(delay=0){
  clearTimeout(timer);
  const id=++seq;
  pending?.abort();
  $("err").hidden=true;
  text("limitsSummary",project.C+" compute · "+project.T+" slots");
  text("modehint",project.locked?"Science stops during adoption waits.":"Science can continue during adoption waits.");
  if(project.T<project.C){fail("The deadline must cover the compute budget. Increase the deadline or reduce the budget.");return}
  text("live","Solving…");
  $("report").setAttribute("aria-busy","true");
  $("csv").disabled=true;
  timer=setTimeout(async()=>{
    pending=new AbortController();
    try{
      const result=await calculate({project,policy,plan,path},pending.signal);
      if(id!==seq)return;
      if(result.error){fail(result.error);return}
      last=result;draw(result);$("report").inert=false;
      $("report").setAttribute("aria-busy","false");$("csv").disabled=false;text("live","Exact optimum");
    }catch(err){if(id===seq && err.name!=="AbortError")fail("Could not compute. Reload the page and check that the runtime is available.")}
  },delay);
}
function draw(data){
  const {values,plans}=data;
  const v=Object.fromEntries(Object.entries(values).map(([k,n])=>[k,num(n)]));
  text("score",fmt(v.R));$("score").title=values.R+" exact";
  text("gain",signed(num(data.premium)));$("gain").title=data.premium+" exact";
  text("lift",percent(num(data.lift))+" over fixed development");
  $("bars").innerHTML=Object.entries(policies).map(([k,[name,color]])=>`<button class="strategy" data-k="${k}" aria-pressed="${policy===k}" title="Inspect ${k} · ${values[k]} output">
    <b>${k}</b><span>${name}</span><i class="track"><i style="--bar:${color};width:${100*v[k]/v.R}%"></i></i><strong>${fmt(v[k])}</strong></button>`).join("");
  $("bars").querySelectorAll("button").forEach(btn=>btn.onclick=()=>{
    policy=btn.dataset.k;plan=0;path=0;run();
    if(mobile.matches)$("allocation").scrollIntoView({block:"start"});
  });
  text("insight",values.R===values.B?"Recursion adds no output here. The original developer can already reach the maximum.":
    values.R===values.One?"One new developer is enough to capture the entire recursive gain.":
    `One adoption adds ${fmt(v.One-v.B)} units over B. Allowing repeated adoption adds ${fmt(v.R-v.One)} more.`);
  text("planhead","Optimal allocations · "+policy);
  text("badge",plans.length+(plans.length===1?" plan":" tied plans"));
  text("explain",`${policies[policy][0]} · ${fmt(v[policy])} output. ${plans.length>1?"Select a row to replay its schedule.":"Select any strategy above to switch plans."}`);
  $("plans").innerHTML=plans.map((r,i)=>`<tr class="${plan===i?'chosen':''}"><td><button aria-label="Select plan ${i+1}" aria-pressed="${plan===i}">${i+1}</button></td><td>${r.n}</td><td>${r.J}</td><td>${r.D}</td><td>${percent(r.D/project.C)}</td></tr>`).join("");
  Array.from($("plans").rows).forEach((row,i)=>row.onclick=()=>{plan=i;path=0;run()});
  const j=Math.min(...plans.map(r=>r.J)), d=Math.min(...plans.map(r=>r.D));
  text("pairnote",plans.some(r=>r.J===j&&r.D===d)?"":`The smallest bill (${d}) and fewest adoptions (${j}) cannot be combined at this output.`);
  const r=plans[plan],unused=project.C-r.D-r.S;
  $("resource").innerHTML=`<div class="stack" aria-hidden="true"><i class="work" style="width:${100*r.D/project.C}%"></i><i class="science" style="width:${100*r.S/project.C}%"></i><i class="idle" style="width:${100*unused/project.C}%"></i></div>
    <div class="key">${key('work','Dev. incl. setup',r.D)}${key('science','Science',r.S)}${key('idle','Unused',unused)}</div>`;
  text("cuttext",data.cuts.length?`Adopt version${data.cuts.length>1?"s":""} ${data.cuts.join(", ")} · Last release at slot ${data.release}`:
    r.n?`Keep developer 0 · Last release at slot ${data.release}`:"No upgrades · Use version 0");
  $("chooser").hidden=r.count===1;$("path").max=r.count;$("path").value=path+1;text("of","of "+r.count);
  timeline(data.calendar);
}
function spanText(s){
  const slots=s.start+1===s.end?String(s.end):`${s.start+1}–${s.end}`;
  const context={work:`Build v${s.job} with v${s.developer}`,setup:`Adopt v${s.developer}`,open:"Open wait",locked:"Adoption wait",validation:`Validate v${s.job}`,tail:s.version?"After final release":"Direct science"}[s.context];
  const science=s.activity==="science";
  return [slots,labels[s.activity]+(science?` · v${s.version}`:""),context,science?fmt((s.end-s.start)*(1+num(project.g)*s.version)):"0"];
}
function timeline(cal){
  const rows=cal.map(spanText);
  $("timeline").innerHTML=`<div class="strip">${cal.map((s,i)=>`<button class="${s.activity}" style="width:${100*(s.end-s.start)/project.T}%" aria-label="${rows[i].join(', ')}"></button>`).join("")}</div><div class="axis"><span>Start</span>${project.T>3?`<span>Slot ${Math.floor(project.T/2)}</span>`:""}<span>${project.T} · Deadline</span></div>`;
  $("legend").innerHTML=Object.keys(labels).filter(k=>cal.some(s=>s.activity===k)).map(k=>key(k,labels[k])).join("");
  const buttons=$("timeline").querySelectorAll("button");
  function show(i){
    const [slots,kind,context,out]=rows[i];
    buttons.forEach((b,k)=>b.classList.toggle("picked",k===i));
    $("inspect").innerHTML=`<strong>${kind} · ${context}</strong>Slots ${slots} · ${cal[i].end-cal[i].start} elapsed · ${out} science output`;
  }
  buttons.forEach((b,i)=>b.onfocus=b.onmouseenter=b.onclick=()=>show(i));show(cal.length-1);
  $("stages").innerHTML=rows.map(row=>`<tr>${row.map(x=>`<td>${x}</td>`).join("")}</tr>`).join("");
}
function download(){
  const {C,T,q,g,eta,f,d,locked}=project;
  const header="policy,plan,path,C,T,q,g,eta,f,d,locked,start_inclusive,end_inclusive,activity,context,version,job,developer,total_exact";
  const data=last.calendar.map(s=>[policy,plan+1,path+1,C,T,q,g,eta,f,d,+locked,s.start+1,s.end,s.activity,s.context,s.version,s.job,s.developer,last.values[policy]].join(","));
  const url=URL.createObjectURL(new Blob([[header,...data].join("\n")+"\n"],{type:"text/csv"}));
  const a=document.createElement("a");a.href=url;a.download=`schedule-${policy}-${plan+1}-${path+1}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
}
drawWave();buildInputs();load(0);
