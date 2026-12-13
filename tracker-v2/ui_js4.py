"""Client-side JavaScript for the v2 screens: the Today plan (carry-over, push with a
reason, manager flag, pull-in), the Breakdown tree, subtasks, and finishing an item
with a one-line outcome."""

JS4 = r"""
// ---------- v2 helpers
let PUSH_OPEN=null;
function apiDom(){return (DOMAIN==="today"||DOMAIN==="breakdown")?"work":DOMAIN;}
// ---------- small in-page components: a text prompt and a searchable picker
const CHAN={note:"Note",email:"Email",slack:"Slack",meeting:"Meeting",verbal:"Verbal"};
const chanBadge=t=>t.channel?`<span class="pill chan">${esc(CHAN[t.channel]||t.channel)}</span> `:"";
const attChip=t=>t.attach_value?`<div class="att"><span class="k">${esc(t.attach_kind||"link")}</span><a onclick="openLink('${t.attach_kind==='local'||t.attach_kind==='excel'?'local':t.attach_kind==='obsidian'?'obsidian':'url'}','${encodeURIComponent(t.attach_value)}')">${esc(t.attach_label||t.attach_value)}</a></div>`:"";
// ask(): resolves to the typed text, "" if the skip button was used, or null if cancelled
function ask({title,label="",placeholder="",value="",okLabel="OK",skipLabel=""}){
  return new Promise(resolve=>{
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">${esc(title)}</div>${label?`<div class="asklabel">${esc(label)}</div>`:""}<input class="askin" placeholder="${esc(placeholder)}" value="${esc(value)}" autocomplete="off"><div class="askrow"><button class="btn sm ghost askcancel">Cancel</button>${skipLabel?`<button class="btn sm askskip">${esc(skipLabel)}</button>`:""}<button class="btn sm primary askok">${esc(okLabel)}</button></div></div>`;
    document.body.appendChild(root);
    const inp=root.querySelector(".askin");inp.focus();inp.select();
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const ok=()=>{const v=inp.value.trim();if(!v&&!skipLabel){inp.focus();return;}done(v);};
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}else if(e.key==="Enter"&&document.activeElement===inp){e.preventDefault();ok();}};
    document.addEventListener("keydown",key,true);
    root.querySelector(".askok").onclick=ok;
    root.querySelector(".askcancel").onclick=()=>done(null);
    root.querySelector(".askscrim").onclick=()=>done(null);
    const sk=root.querySelector(".askskip");if(sk)sk.onclick=()=>done("");
  });
}
// pick(): type to search chains or items; resolves to {id,title,hint} or null
function pick({title,placeholder="Search…",kind="item",exclude=0,options=null}){
  return new Promise(resolve=>{
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">${esc(title)}</div><input class="askin" placeholder="${esc(placeholder)}" autocomplete="off"><div class="pickres"></div></div>`;
    document.body.appendChild(root);
    const inp=root.querySelector(".askin"),box=root.querySelector(".pickres");let res=[],sel=0,tick=0;
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const paint=()=>{box.innerHTML=res.length?res.map((r,i)=>`<div class="pickrow ${i===sel?'sel':''}" data-i="${i}"><span>${esc(r.title)}</span><span class="h">${esc(r.hint||"")}</span></div>`).join(""):`<div class="pickrow" style="color:var(--faint)">No matches</div>`;box.querySelectorAll("[data-i]").forEach(el=>{el.onclick=()=>done(res[+el.dataset.i]);});};
    const search=async()=>{if(options){const q=inp.value.toLowerCase();res=options.filter(o=>!q||((o.title||"")+" "+(o.hint||"")).toLowerCase().includes(q));sel=0;paint();return;}const t=++tick;const r=await fetch(`/api/pick?kind=${kind}&exclude=${exclude}&q=${encodeURIComponent(inp.value)}`).then(x=>x.json());if(t!==tick)return;res=r;sel=0;paint();};
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}else if(e.key==="ArrowDown"){e.preventDefault();sel=Math.max(0,Math.min(sel+1,res.length-1));paint();}else if(e.key==="ArrowUp"){e.preventDefault();sel=Math.max(sel-1,0);paint();}else if(e.key==="Enter"){e.preventDefault();if(res[sel])done(res[sel]);}};
    document.addEventListener("keydown",key,true);
    root.querySelector(".askscrim").onclick=()=>done(null);
    inp.oninput=search;inp.focus();search();
  });
}

// ---------- workstreams: pick from a managed list instead of typing
let WORKSTREAMS=[];
async function refreshWs(){WORKSTREAMS=await fetch("/api/workstreams").then(r=>r.json());}
function wsOptions(cur){
  const c=(cur||"").toLowerCase(),has=!cur||WORKSTREAMS.some(w=>w.toLowerCase()===c);
  return `<option value="">— none —</option>`+(has?"":`<option value="${esc(cur)}" selected>${esc(cur)}</option>`)+WORKSTREAMS.map(w=>`<option value="${esc(w)}" ${w.toLowerCase()===c?"selected":""}>${esc(w)}</option>`).join("")+`<option value="__new__">+ new workstream…</option>`;
}
async function newWorkstream(){
  const n=await ask({title:"New workstream",label:"An area you own end to end.",placeholder:"e.g. Infrastructure",okLabel:"Create"});
  if(!n)return null;
  const name=await fetch("/api/workstreams",{method:"POST",body:JSON.stringify({name:n})}).then(r=>r.json());
  await refreshWs();return name;
}
async function wsPick(sel,id){
  let v=sel.value;
  if(v==="__new__"){v=await newWorkstream();if(!v){const it=ITEMS.find(i=>i.id===id);sel.value=(it&&it.workstream)||"";return;}}
  await saveField(id,"workstream",v);openDrawer(id);
}

// ---------- chains from the drawer
async function attachToChain(id){
  const c=await pick({title:"Add to which chain?",placeholder:"Search chains, e.g. onboarding",kind:"chain"});
  if(!c)return;
  await fetch(`/api/items/${id}/attach`,{method:"POST",body:JSON.stringify({project_id:c.id})});
  ITEMS=await api.list();openDrawer(id);
}
function goChain(pid){
  CHAIN_ID=pid;CHAIN_SEL=null;CHAIN_VIEW="chain";CONNECT_FROM=null;
  document.getElementById("drawer").classList.remove("open");document.getElementById("scrim").classList.remove("open");
  if(DOMAIN!=="breakdown")switchDomain("breakdown");else renderBreakdown();
}

// every step of a chain is done: offer to complete the chain. Leaving it alone (or clicking away) completes it.
function chainDonePrompt(title,kind){
  return new Promise(resolve=>{
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">${kind==="branch"?"Everything after this step is done":"All steps are done"}</div><div class="asklabel">Mark “${esc(trunc(title,60))}” ${kind==="branch"?"done":"complete"} as well?</div><div class="askrow"><button class="btn sm ghost no">Not yet, keep it open</button><button class="btn sm primary yes">Mark complete</button></div></div>`;
    document.body.appendChild(root);
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const key=e=>{if(e.key==="Escape"||e.key==="Enter"){e.stopPropagation();e.preventDefault();done(true);}};
    document.addEventListener("keydown",key,true);
    root.querySelector(".yes").onclick=()=>done(true);root.querySelector(".no").onclick=()=>done(false);
    root.querySelector(".askscrim").onclick=()=>done(true);root.querySelector(".yes").focus();
  });
}
async function offerChainDone(r){
  const c=r.chain_complete;delete r.chain_complete;
  if(await chainDonePrompt(c.title,c.kind)){
    const p=await api.update(c.id,{status:"done"});
    toast("“"+trunc(c.title,40)+"” marked "+(c.kind==="branch"?"done":"complete"));
    if(p&&p.next_cycle)toast("Next cycle planned for "+p.next_cycle.plan_date+". Push or prepone it any time.");
  }
  return r;
}
async function finishItem(id){
  const o=await ask({title:"Mark done",label:"What was the outcome? One line you'd want to quote in a review.",placeholder:"e.g. Scope agreed: golden images and pools",okLabel:"Done",skipLabel:"Skip outcome"});
  if(o===null)return false;
  const b={status:"done"};if(o)b.outcome=o;
  const r=await api.update(id,b);
  if(o)await api.addEntry(id,{body:"Outcome: "+o});
  if(r&&r.next_cycle)toast("Next cycle planned for "+r.next_cycle.plan_date+". Push or prepone it any time.");
  return true;
}
async function refreshAfter(){
  if(document.getElementById("drawer").classList.contains("open")){ITEMS=await api.list();openDrawer(CUR);}
  else load();
}
async function toToday(id){await api.update(id,{plan_date:isoToday()});const it=ITEMS.find(i=>i.id===id);if(it)it.plan_date=isoToday();refreshAfter();}
async function openWork(id){ITEMS=await api.list();openDrawer(id);}

// ---------- subtasks (drawer)
function fmtMeet(d){const x=new Date(d+"T00:00:00");return isNaN(x)?d:x.toLocaleDateString("en-GB",{weekday:"short",day:"numeric",month:"short"});}
// "Send the deck @fri", "Fix scanner @20/11", "Call vendor @2026-11-25", "Reply @tomorrow"
function parseWhen(s){
  s=(s||"").trim().toLowerCase();if(!s)return "";
  const t=new Date();t.setHours(12,0,0,0);const iso=d=>d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0");
  let m;
  if(s==="today")return iso(t);
  if(s==="tomorrow"||s==="tmr"){t.setDate(t.getDate()+1);return iso(t);}
  if(/^\d{4}-\d{2}-\d{2}$/.test(s))return s;
  if((m=s.match(/^(\d{1,2})[\/.-](\d{1,2})$/))){const d=new Date(t.getFullYear(),+m[2]-1,+m[1],12);if(d<new Date(t.getTime()-864e5*30))d.setFullYear(d.getFullYear()+1);return iso(d);}
  const days=["sun","mon","tue","wed","thu","fri","sat"],mons=["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"];
  if((m=s.match(/^(\d{1,2})\s*([a-z]{3})[a-z]*$/))&&mons.includes(m[2])){const d=new Date(t.getFullYear(),mons.indexOf(m[2]),+m[1],12);if(d<new Date(t.getTime()-864e5*30))d.setFullYear(d.getFullYear()+1);return iso(d);}
  const di=days.indexOf(s.slice(0,3));if(di>=0&&/^[a-z]+$/.test(s)){const d=new Date(t);d.setDate(d.getDate()+((di-d.getDay()+7)%7||7));return iso(d);}
  return "";
}
async function addActions(pid){
  const box=document.getElementById("actbox"),lines=box.value.split("\n").map(x=>x.trim()).filter(Boolean);if(!lines.length)return;
  const p=ITEMS.find(i=>i.id===pid)||{};let bad=[];
  for(const ln of lines){
    const m=ln.match(/^(.*?)\s*@\s*([^@]+)$/);let title=ln,date="";
    if(m){const dt=parseWhen(m[2]);if(dt){title=m[1].trim();date=dt;}else bad.push(m[2].trim());}
    if(!title)continue;
    const nw=await api.create({domain:"work",title,parent_id:pid,prev_id:0,workstream:p.workstream||"",status:"todo",work_type:"adhoc"});
    if(nw&&nw.id&&date)await api.update(nw.id,{due:date,plan_date:date});
  }
  ITEMS=await api.list();openDrawer(pid);
  if(bad.length)toast("Couldn't read the date: "+bad.join(", ")+" (added without one)");
}
function actionSection(it){
  const ch=ITEMS.filter(x=>x.parent_id===it.id);
  const row=c=>{const d=c.status==="done",t=isoToday();return `<div class="linkrow"><div class="bau-check ${d?'on':''}" style="width:20px;height:20px;flex:0 0 auto" onclick="subToggle(${c.id})">✓</div><span class="name" style="${d?'text-decoration:line-through;opacity:.6':''}" onclick="openWork(${c.id})">${esc(c.title)}</span>${c.due?`<span class="pill due ${!d&&c.due<t?'over':''}">${esc(c.due)}</span>`:`<span class="hint">no date</span>`}<span class="clab" onclick="detachAction(${c.id},${it.id})" title="Make this its own task on the Board">↗ own task</span></div>`;};
  return `<div class="sec"><h4>Action items <span class="hint">${ch.filter(c=>c.status==="done").length}/${ch.length} done</span></h4>
    <div id="subs">${ch.map(row).join("")||`<div class="empty" style="padding:6px 2px">Nothing yet. Type what came out of the meeting below.</div>`}</div>
    <textarea id="actbox" rows="4" style="width:100%;margin-top:8px" placeholder="One action item per line. Add a deadline with @, e.g.&#10;Send the owner list to Sam @fri&#10;Raise SNOW ticket for scanner @20/11&#10;Check Wiz coverage @tomorrow"></textarea>
    <button class="btn sm primary" style="margin-top:6px" onclick="addActions(${it.id})">Add action items</button> <span class="hint">dates: today, tomorrow, a weekday, 20/11, 20 Nov or 2026-11-20</span></div>`;
}
async function detachAction(id,pid){await api.update(id,{parent_id:0,prev_id:0});ITEMS=await api.list();openDrawer(pid);toast("Now its own task on the Board");}
function subsSection(it){
  if(it.work_type==="meeting"&&!it.parent_id)return actionSection(it);
  if(it.parent_id){const p=ITEMS.find(x=>x.id===it.parent_id);return `<div class="sec"><h4>Part of</h4><div class="linkrow"><span class="name" onclick="openWork(${it.parent_id})">${esc(p?p.title:"parent task")}</span><span class="clab" onclick="goChain(${it.parent_id})">open chain</span></div></div>`;}
  const ch=ITEMS.filter(x=>x.parent_id===it.id);
  const attach=(!ch.length&&it.work_type!=="project")?`<div class="sec"><h4>Chain</h4><button class="btn sm" onclick="attachToChain(${it.id})">Add to a chain…</button> <span class="hint">make this a step in a project, after its last block</span></div>`:"";
  return attach+`<div class="sec"><h4>Subtasks <span class="hint">${ch.filter(c=>c.status==="done").length}/${ch.length} done</span> <button class="btn sm" style="margin-left:8px" onclick="breakDown(${it.id})">⛓ ${ch.length?"Open as chain":"Break down as chain"}</button></h4>
    <div id="subs">${ch.map(subRow).join("")||`<div class="empty" style="padding:6px 2px">No subtasks yet. Break this down to track delivery step by step.</div>`}</div>
    <div class="addlink"><input id="subnew" placeholder="Add a subtask and press Enter" onkeydown="if(event.key==='Enter')addSub(${it.id})"><button class="btn sm" onclick="addSub(${it.id})">Add</button></div></div>`;
}
function subRow(c){
  const d=c.status==="done",t=isoToday();
  const when=d?"":(c.plan_date===t?`<span class="pill wt-bau">today</span>`:c.plan_date&&c.plan_date<t?`<span class="pill due over">carried</span>`:`<span class="clab" onclick="toToday(${c.id})">▶ today</span>`);
  return `<div class="linkrow"><div class="bau-check ${d?'on':''}" style="width:20px;height:20px;flex:0 0 auto" onclick="subToggle(${c.id})">✓</div><span class="name" style="${d?'text-decoration:line-through;opacity:.6':''}" onclick="openWork(${c.id})">${esc(c.title)}</span>${when}</div>`;
}
async function addSub(pid){
  const inp=document.getElementById("subnew"),v=inp.value.trim();if(!v)return;
  const p=ITEMS.find(i=>i.id===pid)||{};
  await api.create({domain:"work",title:v,parent_id:pid,workstream:p.workstream||"",status:"todo"});
  ITEMS=await api.list();openDrawer(pid);
}
async function subToggle(id){
  const c=ITEMS.find(i=>i.id===id);if(!c)return;
  if(c.status==="done")await api.update(id,{status:"todo"});else if(!(await finishItem(id)))return;
  ITEMS=await api.list();openDrawer(CUR);
}

// ---------- Today: the day plan
const trunc=(s,n)=>(s||"").length>n?(s||"").slice(0,n-1)+"…":(s||"");
async function renderPlanner(){
  document.getElementById("filterbar").innerHTML="";
  document.getElementById("capbar").style.display="none";
  const [data,bau]=await Promise.all([api.agenda(PLAN_DATE),api.bauList()]);
  const todayISO=isoToday(),isToday=PLAN_DATE===todayISO;
  const label=isToday?"Today":isoLabel(PLAN_DATE);
  const planned=data.planned||[],due=data.due||[],carried=data.carried||[],pull=data.pull||[];
  const doneN=planned.filter(p=>p.status==="done").length;
  const bauSoon=(bau||[]).filter(t=>t.ending_soon&&t.plan_date!==PLAN_DATE);
  const carriedBlock=carried.length?`<div class="carried"><h3>Unfinished from earlier days <span class="count">${carried.length}</span></h3><div class="sub">These stay here until you do them, push them with a reason, or drop them from the plan.</div>${carried.map(carriedRow).join("")}</div>`:"";
  const inboxRows=data.inbox||[],inboxTotal=data.inbox_total||0;
  const inboxBlock=inboxTotal?`<div class="tsection"><h3>To sort <span class="count">${inboxTotal}</span></h3><div class="sub">Captured but not decided yet: plan it, park it for later, or drop it.</div>${inboxRows.map(inboxRow).join("")}${inboxTotal>inboxRows.length?`<div class="hint" style="padding:6px 2px">…and ${inboxTotal-inboxRows.length} more in the Board's Inbox column. <a style="cursor:pointer;color:var(--accent)" onclick="switchDomain('work')">Open Board</a></div>`:""}</div>`:"";
  const waitAll=data.waiting||[],waiting=waitAll.filter(w=>!w.chase_date||w.chase_date<=PLAN_DATE),waitLater=waitAll.length-waiting.length,waitDue=waiting.some(w=>w.chase_date&&w.chase_date<=todayISO);
  const waitBlock=(waiting.length||waitLater)?`<div class="tsection"><h3>Waiting on others <span class="count">${waiting.length}</span></h3>${waiting.map(waitRow).join("")}${waitLater?`<div class="sub" style="margin-top:6px">${waitLater} more waiting, not due to chase yet. They'll show up on their chase date.</div>`:""}</div>`:"";
  const focusRows=planned.length?planned.map(p=>planRow(p)).join(""):`<div class="empty">Nothing planned yet. Pull something in below, or search for any note.</div>`;
  const pullBlock=pull.length?`<div class="tsection" style="margin-top:16px"><h3>Pull into ${isToday?"today":"this day"} <span class="count">${pull.length}</span></h3><div style="display:flex;flex-wrap:wrap;gap:8px">${pull.map(p=>`<button class="fchip pullchip" onclick="planAdd(${p.id})" title="${esc((p.workstream?p.workstream+" · ":"")+p.title)}">+ ${p.boss?"⚑ ":""}${esc(trunc(p.title,52))}</button>`).join("")}</div></div>`:"";
  const dueBlock=due.length?`<div class="tsection" style="margin-top:20px"><h3>Due this day <span class="count">${due.length}</span></h3>`+due.map(p=>`<div class="trow2">${domainBadge(p.domain)}<span class="ti" onclick="openWork(${p.id})" style="cursor:pointer">${esc(p.title)||"untitled"}</span><button class="btn ghost sm" onclick="planAdd(${p.id})">+ add to day</button></div>`).join("")+`</div>`:"";
  const bauRow=(t,showCad)=>`<div class="trow2 ${t.ending_soon?'soonrow':''}"><div class="bau-check ${t.done?'on':''}" style="width:22px;height:22px;flex:0 0 auto" onclick="event.stopPropagation();bauTickToday(${t.id})" title="Mark done for this period">✓</div><span class="ti" onclick="openBauDrawer(${t.id})" style="cursor:pointer">${esc(t.title)}</span>${t.ending_soon?`<span class="pill due over">⏳ ${t.days_left}d left</span>`:""}<span class="pill wt-bau">${esc(showCad?t.cadence:t.bau_group||t.cadence)}</span></div>`;
  const bauPlannedDay=(bau||[]).filter(t=>!t.done&&t.plan_date===PLAN_DATE);
  const bauPlannedBlock=bauPlannedDay.length?`<div class="tsection"><h3>BAU planned for this day <span class="count">${bauPlannedDay.length}</span></h3>`+bauPlannedDay.map(t=>bauRow(t,true)).join("")+`</div>`:"";
  const bauSoonBlock=(isToday&&bauSoon.length)?`<div class="tsection"><h3>BAU closing soon <span class="count">${bauSoon.length}</span></h3>`+bauSoon.map(t=>bauRow(t,true)).join("")+`</div>`:"";
  document.getElementById("view").innerHTML=`
    <div class="plan-nav"><button class="btn sm" onclick="planShift(-1)" title="Previous day (←)">◀</button><div class="plan-date">${esc(label)}<span>${esc(PLAN_DATE)}</span></div><button class="btn sm" onclick="planShift(1)" title="Next day (→)">▶</button><input type="date" value="${esc(PLAN_DATE)}" onchange="dc(this,v=>planGoto(v))" title="Jump to any date" style="padding:5px 8px">${isToday?"":`<button class="btn sm" onclick="planToday()">Jump to today</button>`}<span class="hint" style="margin-left:auto">← → arrow keys to move days</span></div>
    <div class="stats"><div class="stat good"><div class="n">${doneN}/${planned.length}</div><div class="l">done ${isToday?"today":"this day"}</div></div><div class="stat ${carried.length?'warn':''}"><div class="n">${carried.length}</div><div class="l">carried over</div></div><div class="stat ${bauSoon.length?'warn':''}"><div class="n">${bauSoon.length}</div><div class="l">BAU closing soon</div></div></div>
    <div class="tcap"><select id="tcapwt">${WT_OPTS.filter(o=>o[0]).map(([k,l])=>`<option value="${k}" ${k==="adhoc"?"selected":""}>${l}</option>`).join("")}</select><input type="time" id="tcaptime" title="Time (optional)" style="width:auto"><input id="tcap" placeholder="Capture something for ${esc(label.toLowerCase())}: type, press Enter" autocomplete="off" onkeydown="if(event.key==='Enter')todayCapture()"><button class="btn sm primary" onclick="todayCapture()">Add</button></div>
    ${carriedBlock}
    ${waitDue?waitBlock:""}
    <div class="tsection"><h3>Focus for ${esc(label.toLowerCase())} <span class="count">${planned.length}</span></h3>${focusRows}</div>
    ${waitDue?"":waitBlock}
    ${inboxBlock}
    ${pullBlock}
    ${bauPlannedBlock}${bauSoonBlock}
    <div style="position:relative;margin-top:14px"><input id="planq" placeholder="search any note to add to this day…" autocomplete="off" oninput="planSearch()" onfocus="planSearch()"><div id="planres" class="connres"></div></div>
    ${dueBlock}`;
}
let FROM_TODAY=null;
function chainBtn(p){return (p.parent_id||p.kid_count||p.work_type==="project")?`<button class="btn sm chainbtn" onclick="event.stopPropagation();jumpToChain(${p.id})" title="Go straight to this in its chain. A button there brings you back to Today.">⛓ chain</button>`:"";}
async function jumpToChain(id){
  FROM_TODAY={y:window.scrollY};
  const keep=FROM_TODAY;
  await openOther(id);
  FROM_TODAY=keep;if(CHAIN_ID)renderBreakdown();
  setTimeout(()=>{
    const all=[...document.querySelectorAll("#view .blk:not(.ghost)")];
    const pick=CHAIN_SEL?all.filter(e=>e.classList.contains("sel")):all;
    pick.forEach(e=>e.classList.add("flash"));
    if(pick[0])pick[0].scrollIntoView({block:"center",inline:"center",behavior:"smooth"});
    setTimeout(()=>pick.forEach(e=>e.classList.remove("flash")),2600);
  },350);
}
function backToToday(){const y=(FROM_TODAY||{}).y||0;FROM_TODAY=null;switchDomain("today");setTimeout(()=>window.scrollTo(0,y),150);}
function planRow(p,badge,primary){
  const done=p.status==="done",od=p.due&&p.due<isoToday()&&!done;
  const crumb=[p.workstream,p.parent_title].filter(Boolean).map(esc).join(" › ");
  const pills=(badge||"")+(p.plan_time?`<span class="pill wt-bau" title="Planned time">⏰ ${esc(p.plan_time)}</span>`:"")+(p.boss?`<span class="pill boss" onclick="event.stopPropagation();toggleBoss(${p.id},0)" title="Manager asked. Click to unflag">⚑ manager</span>`:"")
    +(p.priority?`<span class="pill ${p.priority.toLowerCase()}">${esc(p.priority)}</span>`:"")
    +(p.work_type?`<span class="pill wt-${p.work_type}">${WTLABEL[p.work_type]||p.work_type}</span>`:"")
    +(p.repeat_days?`<span class="pill wt-bau" title="Repeats; finishing it plans the next cycle">↻ ${repLabel(p.repeat_days)}</span>`:"")
    +(p.slip_count?`<span class="pill stale">pushed ${p.slip_count}×</span>`:"")
    +(od?`<span class="pill due over">overdue ${esc(p.due)}</span>`:"");
  const acts=done?"":`${primary||""}${chainBtn(p)}<button class="btn ghost sm" onclick="event.stopPropagation();pushOpen(${p.id})">push…</button><button class="btn ghost sm" onclick="event.stopPropagation();toggleBoss(${p.id},${p.boss?0:1})" title="Flag as a manager request">⚑</button><button class="btn ghost sm" onclick="event.stopPropagation();dropItem(${p.id})" title="Take this off my lists for good, with a reason">won't do</button>`;
  return `<div class="trow2 prow ${p.boss&&!done?'bossrow':''}" style="${done?'opacity:.55':''}"><div class="bau-check ${done?'on':''}" style="width:22px;height:22px;flex:0 0 auto" onclick="event.stopPropagation();planDone(${p.id})" title="${done?'Reopen':'Mark done'}">✓</div>
    <div class="pmain" onclick="openWork(${p.id})"><div class="ptitle" style="${done?'text-decoration:line-through':''}">${esc(p.title)||"untitled"}</div>${crumb?`<div class="pcrumb">${crumb}</div>`:""}${(p.slip_count&&p.last_reason&&!done)?`<div class="preason">last push: ${esc(p.last_reason)}</div>`:""}${(done&&p.outcome)?`<div class="pout">outcome: ${esc(p.outcome)}</div>`:""}</div>
    ${pills}${acts}<button class="btn ghost sm" onclick="event.stopPropagation();planRemove(${p.id})">${p.plan_date&&p.plan_date<isoToday()?"drop from plan":"remove"}</button></div>${PUSH_OPEN===p.id?pushPanel(p):""}`;
}
function carriedRow(p){
  const n=Math.round((new Date(isoToday()+"T00:00:00")-new Date(p.plan_date+"T00:00:00"))/86400000);
  return planRow(p,`<span class="pill due over">carried ${n}d</span>`,`<button class="btn sm primary" onclick="event.stopPropagation();toToday(${p.id})">do today</button>`);
}
function pushPanel(p){
  return `<div class="pushpanel"><div class="row"><span class="lbl">Push to</span><input type="date" id="pd-${p.id}" value="${isoShift(isoToday(),1)}" style="width:auto">
    <button class="btn sm" onclick="pushQuick(${p.id},1)">tomorrow</button><button class="btn sm" onclick="pushQuick(${p.id},2)">+2 days</button><button class="btn sm" onclick="pushQuick(${p.id},7)">+1 week</button></div>
    <input id="pr-${p.id}" placeholder="Why couldn't it get done? What's blocking it?" autocomplete="off" onkeydown="if(event.key==='Enter')pushGo(${p.id})">
    <div class="row"><button class="btn sm primary" onclick="pushGo(${p.id})">Push</button><button class="btn sm ghost" onclick="PUSH_OPEN=null;renderPlanner()">Cancel</button></div></div>`;
}
function pushOpen(id){PUSH_OPEN=PUSH_OPEN===id?null:id;renderPlanner().then(()=>{const e=document.getElementById("pr-"+id);if(e)e.focus();});}
function pushQuick(id,n){document.getElementById("pd-"+id).value=isoShift(isoToday(),n);}
async function pushGo(id){
  const date=document.getElementById("pd-"+id).value,reason=document.getElementById("pr-"+id).value.trim();
  if(!date){alert("Pick a day to push it to.");return;}
  if(!reason&&!confirm("No reason given. Push anyway? A reason is what lets you reflect later."))return;
  await api.push(id,{date,reason});PUSH_OPEN=null;renderPlanner();
}
async function toggleBoss(id,v){await api.update(id,{boss:v});renderPlanner();}
async function planDone(id){
  const it=ITEMS.find(i=>i.id===id);
  const d=await api.agenda(PLAN_DATE);const row=[...(d.planned||[]),...(d.carried||[])].find(p=>p.id===id);
  if(row&&row.status==="done")await api.update(id,{status:"todo"});else if(!(await finishItem(id)))return;
  renderPlanner();
}

// ---------- Breakdown: every project / routine as a chain of blocks
let BD_LINKS={}, BACK_STACK=[], BD_DONE=false, CHAIN_ID=null, CHAIN=null, CHAIN_SEL=null, CHAIN_VIEW="chain", CONNECT_FROM=null, CONNECT_TO=null, CONNECT_EXT=null, ADD_AFTER=null, TRACE_CH="all", BD_NEW=null, EDGE_SEL=null;
const BLK={w:188,h:88,gx:84,gy:26,pad:20};
let CHAIN_MC_LAST=0;
const CHAIN_HOVER={};
const ST_LABEL={done:"✓ done",doing:"▶ doing",waiting:"⏸ waiting"};
const stOf=b=>b.work_type==="label"?"label":b.dropped?"dropped":["done","doing","waiting"].includes(b.status)?b.status:"todo";
async function deleteChain(id){
  const n=(CHAIN&&CHAIN.blocks||[]).length,t=(CHAIN&&CHAIN.project&&CHAIN.project.title)||"this chain";
  if(!confirm(`Delete “${t}”${n?` and its ${n} step${n===1?"":"s"}`:""}, with their logs and links? This cannot be undone.`))return;
  await api.del(id);closeChain();
}
async function renameChain(id){
  const it=(CHAIN&&CHAIN.project&&CHAIN.project.id===id)?CHAIN.project:null;
  const n=await ask({title:"Rename",label:"",value:it?it.title:"",okLabel:"Rename"});
  if(n===null||n===undefined||!String(n).trim())return;
  await api.update(id,{title:String(n).trim()});
  ITEMS=await api.list();renderChain();
}
function openChain(id){BACK_STACK=[];CHAIN_ID=id;CHAIN_SEL=null;EDGE_SEL=null;CHAIN_VIEW="chain";CONNECT_FROM=null;renderBreakdown();}
function closeChain(){BACK_STACK=[];CHAIN_ID=null;CONNECT_FROM=null;renderBreakdown();}
async function renderBreakdown(){
  document.getElementById("capbar").style.display="none";
  if(CHAIN_ID){document.getElementById("filterbar").innerHTML="";return renderChain();}
  const [items,bau]=await Promise.all([api.list(),api.bauList(),refreshWs()]);
  try{BD_LINKS=await fetch("/api/chain_links").then(r=>r.json());}catch(e){BD_LINKS={};}
  ITEMS=items;BAU_NOW=bau;
  const kids={};items.forEach(i=>{if(i.parent_id)(kids[i.parent_id]=kids[i.parent_id]||[]).push(i);});
  BD_KIDS=kids;
  const chains=items.filter(i=>!i.parent_id&&!i.rec_id&&(i.work_type==="project"||kids[i.id])&&(BD_DONE||i.status!=="done"));
  const lc=s=>(s||"").toLowerCase();
  BD_CHAINS=chains;BD_ROUT=bau;
  const has=(S,v)=>[...S].some(x=>lc(x)===lc(v));
  const bdPass=(kind,id,ws)=>{const w=ws||"";if(has(BD_WS_EX,w)||(BD_WS_INC.size&&!has(BD_WS_INC,w)))return false;
    const k=kind==="c"?"chain":"routine";if(BD_KIND_EX.has(k)||(BD_KIND_INC.size&&!BD_KIND_INC.has(k)))return false;
    const p=kind+":"+id;return !BD_PR_EX.has(p)&&(!BD_PR_INC.size||BD_PR_INC.has(p));};
  const chainsF=chains.filter(c=>bdPass("c",c.id,c.workstream)),bauF=bau.filter(t=>bdPass("r",t.id,t.bau_group));
  // every workstream, plus any a chain or routine uses that isn't in the managed list yet
  const wsNames=[...WORKSTREAMS];
  [...chains.map(c=>c.workstream),...bau.map(t=>t.bau_group)].filter(Boolean).forEach(n=>{if(!wsNames.some(x=>lc(x)===lc(n)))wsNames.push(n);});
  const groups=wsNames.map(n=>({name:n,chains:chainsF.filter(i=>lc(i.workstream)===lc(n)),routines:bauF.filter(t=>lc(t.bau_group)===lc(n))}));
  const loose={name:"",chains:chainsF.filter(i=>!i.workstream),routines:bauF.filter(t=>!t.bau_group)};
  if(loose.chains.length||loose.routines.length)groups.push(loose);
  if(bdActive()){for(let i=groups.length-1;i>=0;i--)if(!groups[i].chains.length&&!groups[i].routines.length)groups.splice(i,1);}
  groups.sort((a,b)=>(a.chains.length?0:1)-(b.chains.length?0:1)||(a.name===""?1:b.name===""?-1:0));
  document.getElementById("view").innerHTML=`
    <div class="bdtools"><button class="btn sm primary" onclick="bdTop()">+ New mini project</button>
      <label style="font-size:12px;color:var(--muted);display:flex;gap:6px;align-items:center"><input type="checkbox" ${BD_DONE?"checked":""} onchange="BD_DONE=this.checked;renderBreakdown()">show finished</label>
      <span class="hint" style="margin-left:auto">chains: one square per step, open one to branch and connect · routines: one per period (green done, outline now, faint not ticked)</span></div>
    ${(BD_NEW&&BD_NEW.top)?bdForm(BD_NEW.ws,true):""}`
    +groups.map(g=>{const enc=encodeURIComponent(g.name);return `<div class="bdws"><div class="bdhead" style="cursor:default">${esc(g.name||"Unsorted")}<span class="meta2">${g.chains.length} chains · ${g.routines.length} routines</span>
      <span style="margin-left:auto;display:flex;gap:6px"><button class="btn ghost sm" onclick="bdNew('${enc}')">+ project</button>${g.name?`<button class="btn ghost sm" onclick="bdRename('${enc}')">rename</button>`:""}</span></div>
      ${(BD_NEW&&!BD_NEW.top&&BD_NEW.ws===g.name)?bdForm(g.name,false):""}`
      +g.chains.map(c=>chainRow(c,kids[c.id]||[])).join("")
      +g.routines.map(bauRow2).join("")
      +((g.chains.length||g.routines.length)?"":`<div class="hint" style="padding:6px 0">Nothing here yet.</div>`)+`</div>`;}).join("");
  renderFilters();
  if(BD_NEW){const e=document.getElementById("npname");if(e)e.focus();}
  if(bdActive()&&!groups.length)document.getElementById("view").innerHTML+=`<div class="hint" style="padding:14px 4px">Nothing matches this view. <a onclick="clearFilters()" style="cursor:pointer;color:var(--accent)">Clear filters</a></div>`;
}
function bdActive(){return [BD_WS_INC,BD_WS_EX,BD_PR_INC,BD_PR_EX,BD_KIND_INC,BD_KIND_EX].some(s=>s.size>0);}
function bdBar(){return msBox("bws","Workstream")+msBox("bproj","Project")+msBox("bkind","Show")+(bdActive()?` <button class="fchip" onclick="clearFilters()">clear all</button>`:"");}
function bdOptions(k){
  const lc=s=>(s||"").toLowerCase();
  if(k==="bkind")return [{v:"chain",l:"Mini projects (chains)",n:BD_CHAINS.length},{v:"routine",l:"Routines (BAU)",n:BD_ROUT.length}];
  if(k==="bws"){const all=[...WORKSTREAMS];[...BD_CHAINS.map(c=>c.workstream),...BD_ROUT.map(t=>t.bau_group)].filter(Boolean).forEach(n=>{if(!all.some(x=>lc(x)===lc(n)))all.push(n);});const o=all.map(n=>({v:n,l:n,n:BD_CHAINS.filter(c=>lc(c.workstream)===lc(n)).length+BD_ROUT.filter(t=>lc(t.bau_group)===lc(n)).length}));
    const u=BD_CHAINS.filter(c=>!c.workstream).length+BD_ROUT.filter(t=>!t.bau_group).length;if(u)o.push({v:"",l:"(unsorted)",n:u});return o;}
  return [...BD_CHAINS.map(c=>({v:"c:"+c.id,l:c.title+(c.workstream?" · "+c.workstream:""),n:(BD_KIDS[c.id]||[]).length})),...BD_ROUT.map(t=>({v:"r:"+t.id,l:t.title+" · BAU"+(t.bau_group?" · "+t.bau_group:""),n:0}))];
}
function bdForm(ws,top){
  const enc=encodeURIComponent(ws||"");
  return `<div class="bdform">${top?`<select id="npws" onchange="bdTopWs(this)">${wsOptions(ws)}</select>`:`<span class="hint">New mini project in ${esc(ws||"Unsorted")}</span>`}<input id="npname" placeholder="Name it, then press Enter" autocomplete="off" onkeydown="if(event.key==='Enter')bdCreate(${top?1:0},'${enc}');if(event.key==='Escape'){BD_NEW=null;renderBreakdown();}"><button class="btn sm primary" onclick="bdCreate(${top?1:0},'${enc}')">Create</button><button class="btn sm ghost" onclick="BD_NEW=null;renderBreakdown()">Cancel</button></div>`;
}
function bdTop(){BD_NEW={ws:"",top:true};renderBreakdown();}
function bdNew(enc){BD_NEW={ws:decodeURIComponent(enc),top:false};renderBreakdown();}
async function bdTopWs(sel){
  if(sel.value!=="__new__"){BD_NEW.ws=sel.value;return;}
  const n=await newWorkstream();BD_NEW.ws=n||"";renderBreakdown();
}
async function bdCreate(top,enc){
  const title=document.getElementById("npname").value.trim();if(!title)return;
  const ws=top?document.getElementById("npws").value:decodeURIComponent(enc);
  const nw=await api.create({domain:"work",title,work_type:"project",workstream:ws==="__new__"?"":ws,status:"doing"});
  BD_NEW=null;
  if(nw&&nw.id)openChain(nw.id);else renderBreakdown();
}
async function bdRename(enc){
  const old=decodeURIComponent(enc);
  const n=await ask({title:"Rename workstream",label:"Renames it everywhere it's used.",value:old,okLabel:"Rename"});
  if(!n||n===old)return;
  await fetch("/api/workstreams",{method:"PUT",body:JSON.stringify({old,new:n})});
  renderBreakdown();
}
function linkPill(id){const l=BD_LINKS[id]||[];return l.length?`<span class="pill lnk" title="Linked to: ${esc(l.map(x=>x.title).join(" · "))}">⛓ ${l.length}</span>`:"";}
function chainRow(c,blocks){
  const t0=isoToday(),allB=blocks;blocks=blocks.filter(b=>b.work_type!=="label");const done=blocks.filter(b=>b.status==="done").length,nextB=blocks.find(b=>b.status!=="done");
  const strip=blocks.slice(0,16).map(b=>`<i class="sq st-${stOf(b)}" title="${esc(b.title)}"></i>`).join("")+(blocks.length>16?`<span class="hint">+${blocks.length-16}</span>`:"");
  const waiting=blocks.filter(b=>b.status==="waiting"),carried=blocks.filter(b=>b.status!=="done"&&b.plan_date&&b.plan_date<t0);
  const last=[...blocks,c].filter(x=>x.last_entry).sort((a,b)=>b.last_entry_at-a.last_entry_at)[0];
  const nFiles=[c,...blocks].reduce((n,x)=>n+(x.link_count||0),0),nPush=blocks.reduce((n,x)=>n+(x.slip_count||0),0);
  CHAIN_HOVER[c.id]=`<div class="hc-title">${esc(c.title)}</div><div class="hc-meta"><span class="pill src">${done}/${blocks.length} steps done</span>${carried.length?`<span class="pill due over">${carried.length} carried</span>`:""}${nPush?`<span class="pill stale">pushed ${nPush}×</span>`:""}</div>`
    +(nextB?`<div class="hc-row"><span class="hint">Next</span> ${esc(trunc(nextB.title,60))}${nextB.plan_date?` <small>${esc(nextB.plan_date)}</small>`:""}</div>`:"")
    +(waiting.length?`<div class="hc-row"><span class="hint">Waiting on</span> ${waiting.map(b=>esc(trunc(b.title,40))).join(", ")}</div>`:"")
    +(last?`<div class="hc-log"><span>${esc(trunc(last.last_entry,120))}</span><small>${when(last.last_entry_at)}</small></div>`:"")
    +(nFiles?`<div class="hint">${nFiles} file${nFiles>1?"s":""} and links attached</div>`:"")
    +`<div class="hint">Click to open the chain</div>`;
  return `<div class="chrow" onclick="openChain(${c.id})" onmouseenter="hoverOn(CHAIN_HOVER[${c.id}],this,true)" onmouseleave="hoverOff()"><span class="chname">${esc(c.title)}${c.repeat_days?` <span class="pill wt-bau" style="margin-left:6px">↻ ${repLabel(c.repeat_days)}</span>`:""}</span>${linkPill(c.id)}<span class="strip">${strip||`<span class="hint">no steps yet</span>`}</span><span class="hint">${done}/${blocks.length}</span><span class="chnext">${nextB?"next: "+esc(trunc(nextB.title,34)):(blocks.length?"all steps done":"")}</span></div>`;
}
function bauRow2(t){
  const h=[...(t.history||[])].reverse();
  const strip=h.map((p,i)=>{const cur=i===h.length-1;return `<i class="sq ${p.done?'st-done':cur?'cur':'miss'}" title="${esc(p.label)}"></i>`;}).join("");
  return `<div class="chrow routine" onclick="openBauDrawer(${t.id})"><span class="chname">${esc(t.title)}</span><span class="strip">${strip}</span>${routineSteps0(t)}<span class="pill wt-bau">${esc(t.cadence)}</span><span class="chnext">${t.done?"done this period":t.ending_soon?`⏳ ${t.days_left}d left`:""}</span></div>`;
}

// ---------- the chain canvas
function layoutChain(blocks){
  const ids=new Set(blocks.map(b=>b.id)),kids={},roots=[];
  blocks.forEach(b=>{const p=(b.prev_id&&ids.has(b.prev_id))?b.prev_id:0;(p?(kids[p]=kids[p]||[]):roots).push(b);});
  const pos={};let next=0;
  // each branch gets its own block of lanes, so a step's follow-ups stay together under it
  const place=(b,col)=>{const ks=kids[b.id]||[];let lane;if(!ks.length)lane=next++;else{const ls=ks.map(k=>place(k,col+1));lane=ls[0];}pos[b.id]={col,lane};return lane;};
  roots.forEach(r=>{place(r,0);});
  const cols=Object.values(pos).reduce((m,p)=>Math.max(m,p.col+1),1);
  return {pos,cols,lanes:Math.max(next,1)};
}
async function renderChain(){
  const [d,items]=await Promise.all([fetch(`/api/chain/${CHAIN_ID}`).then(r=>r.json()),api.list()]);
  if(d.error){CHAIN_ID=null;return renderBreakdown();}
  CHAIN=d;ITEMS=items;indexFiles(d);
  if(CHAIN_SEL&&!d.blocks.find(b=>b.id===CHAIN_SEL))CHAIN_SEL=null;
  paintChain();
}
function roundPath(raw,r){
  const pts=raw.filter((p,i)=>i===0||p[0]!==raw[i-1][0]||p[1]!==raw[i-1][1]);
  let d=`M${pts[0][0]} ${pts[0][1]}`;
  for(let i=1;i<pts.length-1;i++){
    const [x0,y0]=pts[i-1],[x1,y1]=pts[i],[x2,y2]=pts[i+1];
    const l1=Math.hypot(x1-x0,y1-y0),l2=Math.hypot(x2-x1,y2-y1),rr=Math.min(r,l1/2,l2/2);
    if(rr<1){d+=` L${x1} ${y1}`;continue;}
    d+=` L${x1+(x0-x1)/l1*rr} ${y1+(y0-y1)/l1*rr} Q${x1} ${y1} ${x1+(x2-x1)/l2*rr} ${y1+(y2-y1)/l2*rr}`;
  }
  const L=pts[pts.length-1];return d+` L${L[0]} ${L[1]}`;
}
function paintChain(){
  hoverOff();
  const d=CHAIN,blocks=d.blocks,t0=isoToday(),B=BLK;
  const nLabels=blocks.filter(b=>b.work_type==="label").length;
  const done=blocks.filter(b=>b.status==="done"&&b.work_type!=="label").length;
  const head=`<div class="bdtools">${FROM_TODAY?`<button class="btn sm primary" onclick="backToToday()" title="Return to your Today list, where you were">↩ Back to Today</button>`:""}${BACK_STACK.length?`<button class="btn sm primary" onclick="goBack()" title="Return to where you came from">↩ Back to ${esc(trunc(BACK_STACK[BACK_STACK.length-1].title,28))}</button>`:""}<button class="btn sm" onclick="closeChain()">← All chains</button><b>${esc(d.project.title)}</b><button class="btn ghost sm" title="Rename" onclick="renameChain(${d.project.id})">✎ rename</button><button class="btn ghost sm" title="Delete this whole chain (project) and its steps" onclick="deleteChain(${d.project.id})">🗑 delete chain</button><button class="btn ghost sm" title="Link this whole chain to another task or chain" onclick="connectFlow(${d.project.id})">⛓ connect chain…</button><button class="btn ghost sm" title="Add another step that starts a separate lane" onclick="startLane(${d.project.id})">＋ starting step</button><span class="hint">${esc(d.project.workstream||"")} · ${done}/${blocks.length-nLabels} steps done</span>
    <span style="margin-left:auto;display:flex;gap:6px"><button class="btn sm ${CHAIN_VIEW==='chain'?'primary':''}" onclick="CHAIN_VIEW='chain';paintChain()">Chain</button><button class="btn sm ${CHAIN_VIEW==='trace'?'primary':''}" onclick="CHAIN_VIEW='trace';paintChain()">Trace</button><button class="btn sm ${CHAIN_VIEW==='files'?'primary':''}" onclick="CHAIN_VIEW='files';paintChain()">Files ${d.files.length}</button><button class="btn sm" onclick="openWork(${d.project.id})">Project details</button></span></div>`;
  if(CHAIN_VIEW==="trace"){document.getElementById("view").innerHTML=head+traceHTML(d);return;}
  if(CHAIN_VIEW==="files"){document.getElementById("view").innerHTML=head+filesHTML(d);return;}
  if(!blocks.length){document.getElementById("view").innerHTML=head+`<div class="panel"><div class="empty">No steps yet. Add the first block of this chain.</div><div class="addlink"><input id="firststep" placeholder="First step, then Enter" onkeydown="if(event.key==='Enter')addStep(0)"><button class="btn sm primary" onclick="addStep(0)">Add</button><button class="btn sm" onclick="attachHere(0)">Attach an existing task…</button></div></div>`;return;}
  const L=layoutChain(blocks),P=L.pos;
  // a long chain wraps onto further rows downwards instead of running off to the right
  const chainMC=()=>{const v=document.getElementById("view");return Math.max(2,Math.floor(((v?v.clientWidth:1200)-16-B.pad*2+B.gx)/(B.w+B.gx)));};
  const MC=chainMC();CHAIN_MC_LAST=MC;
  const bandOf=b=>Math.floor(P[b.id].col/MC),nb=Math.floor((L.cols-1)/MC)+1;
  const bandLanes=Array(nb).fill(1);blocks.forEach(b=>{const k=bandOf(b);bandLanes[k]=Math.max(bandLanes[k],P[b.id].lane+1);});
  const bandGap=52,bandH=bandLanes.map(n=>n*(B.h+B.gy)-B.gy),bandTop=[];let acc=B.pad;bandH.forEach((h,i)=>{bandTop[i]=acc;acc+=h+bandGap;});
  const X=b=>B.pad+(P[b.id].col%MC)*(B.w+B.gx),Y=b=>bandTop[bandOf(b)]+P[b.id].lane*(B.h+B.gy);
  let W=B.pad*2+Math.min(L.cols,MC)*(B.w+B.gx)-B.gx+(nb>1?B.gx/2:0),H=acc-bandGap+B.pad;
  const byId={};blocks.forEach(b=>byId[b.id]=b);
  let edges="";
  let labels="";
  const pill=(txt,mx,my,cls,go)=>{const t=trunc(txt,10),tw=t.length*6.4+12;return `<rect class="elabelbg ${cls}" x="${mx-tw/2}" y="${my-9}" width="${tw}" height="18" rx="5" onclick="${go}"><title>${esc(txt)}</title></rect><text class="elabel ${cls}" x="${mx}" y="${my+4}" text-anchor="middle" onclick="${go}">${esc(t)}</text>`;};
  blocks.forEach(b=>{const p=byId[b.prev_id];if(!p)return;
    const x1=X(p)+B.w,y1=Y(p)+B.h/2,x2=X(b),y2=Y(b)+B.h/2,c=B.gx/2+8,wrap=bandOf(p)!==bandOf(b),sepY=bandTop[bandOf(p)]+bandH[bandOf(p)]+bandGap/2,
      dd=wrap?roundPath([[x1,y1],[x1+B.gx/2,y1],[x1+B.gx/2,sepY],[B.pad/2,sepY],[B.pad/2,y2],[x2,y2]],9):`M${x1} ${y1} C${x1+c} ${y1},${x2-c} ${y2},${x2} ${y2}`,sel=EDGE_SEL&&EDGE_SEL.type==="chain"&&EDGE_SEL.id===b.id;
    edges+=`<path class="edge ${p.status==='done'?'done':''} ${sel?'sel':''}" d="${dd}" marker-end="url(#arr)"/><path class="hit" d="${dd}" onclick="selectEdge('chain',${b.id})"><title>Click to edit this connection</title></path>`;
    if(b.prev_label)labels+=pill(b.prev_label,wrap?(x1+B.gx/2+B.pad/2)/2:(x1+x2)/2,wrap?sepY:(y1+y2)/2,"ch",`selectEdge('chain',${b.id})`);});
  // links are routed through the free gutters between lanes and columns, never across a block
  d.links.forEach((l,k)=>{const a=byId[l.from_id],b=byId[l.to_id];if(!a||!b)return;
    const sameRow=Y(a)===Y(b),j=k%3,down=Y(b)>Y(a),up=Y(b)<Y(a);
    const ax=X(a)+B.w/2+(j-1)*10,bx=X(b)+B.w/2+(j-1)*10,xg=Math.max(B.pad/2,X(b)-B.gx/2);
    const sy=down?Y(a)+B.h:Y(a),gy1=Math.max(3,down?Y(a)+B.h+B.gy/2+j*3:Y(a)-B.gy/2-j*3);
    let gy2=Math.max(3,up?Y(b)+B.h+B.gy/2+j*3:Y(b)-B.gy/2-j*3);
    if(sameRow||Math.abs(Y(b)-Y(a))<=B.h+B.gy+1)gy2=gy1;
    const ey=up?Y(b)+B.h:Y(b);
    const pts=[[ax,sy],[ax,gy1],[xg,gy1],[xg,gy2],[bx,gy2],[bx,ey]].filter((p,i,arr)=>i===0||p[0]!==arr[i-1][0]||p[1]!==arr[i-1][1]);
    let best=null;for(let i=1;i<pts.length;i++){const len=Math.abs(pts[i][0]-pts[i-1][0])+Math.abs(pts[i][1]-pts[i-1][1]),horiz=pts[i][1]===pts[i-1][1];if(!best||(horiz&&!best.horiz)||(horiz===best.horiz&&len>best.len))best={len,horiz,x:(pts[i][0]+pts[i-1][0])/2,y:(pts[i][1]+pts[i-1][1])/2};}
    const sel=EDGE_SEL&&EDGE_SEL.type==="link"&&EDGE_SEL.id===l.id,dd=roundPath(pts,9);
    edges+=`<path class="edge link ${sel?'sel':''}" d="${dd}" marker-end="url(#arr2)"/><path class="hit" d="${dd}" onclick="selectEdge('link',${l.id})"><title>Click to edit this link</title></path>`;
    labels+=pill(l.label||"linked",best.x,best.y,"lk",`selectEdge('link',${l.id})`);});
  // connected to something outside this chain: a violet dotted box below, with a dotted line to the step it is tied to
  let ghosts="";
  const exts=(d.external_links||[]).map(l=>({l,a:byId[l.outgoing?l.from_id:l.to_id]})).filter(x=>x.a)
    .sort((p,q)=>P[p.a.id].col-P[q.a.id].col||P[p.a.id].lane-P[q.a.id].lane);
  if(exts.length){
    const gy=H+26,runBase=H+8;
    edges+=`<defs><marker id="arr3" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#B392F0"/></marker></defs>`;
    exts.forEach((x,k)=>{
      const l=x.l,a=x.a,gx=B.pad+k*(B.w+40),gcx=gx+B.w/2,runY=runBase+(k%3)*4;
      const sx=X(a)+B.w,sy=Y(a)+B.h/2,xg=sx+B.gx/2;
      let pts=[[sx,sy],[xg,sy],[xg,runY],[gcx,runY],[gcx,gy]].filter((p,i,arr)=>i===0||p[0]!==arr[i-1][0]||p[1]!==arr[i-1][1]);
      if(!l.outgoing)pts=pts.reverse();
      const sel=EDGE_SEL&&EDGE_SEL.type==="link"&&EDGE_SEL.id===l.id,dd=roundPath(pts,9);
      edges+=`<path class="edge ext ${sel?'sel':''}" d="${dd}" marker-end="url(#arr3)"/><path class="hit" d="${dd}" onclick="selectEdge('link',${l.id})"><title>Click to see why these are connected</title></path>`;
      labels+=pill(l.label||"linked",(gcx+xg)/2,runY,"ext",`selectEdge('link',${l.id})`);
      const src=l.other_project?l.other_project:(l.other_is_chain?"Chain":"Board"),stt=ST_LABEL[l.other_status]||(l.other_status==="done"?"✓ done":l.other_status);
      ghosts+=`<div class="blk ghost ${sel?'sel':''}" style="left:${gx}px;top:${gy}px;width:${B.w}px;height:${B.h}px" onclick="openOther(${l.other_id})" title="Click to go there: ${esc(l.other_title)} (${esc(src)})${l.note?" — why: "+esc(l.note):""}"><div class="bs"><span>${l.outgoing?"→":"←"} ${esc(trunc(src,18))}</span><span>${esc(stt||"")} ↗</span></div><div class="bt ${l.note?"two":""}">${esc(l.other_title)}</div>${l.note?`<div class="gnote">why: ${esc(l.note)}</div>`:""}</div>`;
    });
    H=gy+B.h+B.pad;W=Math.max(W,B.pad*2+exts.length*(B.w+40)-40);
  }
  const svgTop=`<svg width="${W}" height="${H}" style="position:absolute;left:0;top:0;pointer-events:none">${labels}</svg>`;
  const boxes=blocks.map(b=>{const st=stOf(b),car=b.plan_date&&b.plan_date<t0&&st!=="done",tod=b.plan_date===t0&&st!=="done";
    return `<div class="blk st-${st} ${car?'carried':''} ${CHAIN_SEL===b.id?'sel':''} ${CONNECT_FROM&&CONNECT_FROM!==b.id?'cand':''}" style="left:${X(b)}px;top:${Y(b)}px;width:${B.w}px;height:${B.h}px" onclick="blockClick(${b.id})" onmouseenter="hoverBlock(${b.id},this)" onmouseleave="hoverOff()">
      <div class="bs"><span>${st==="label"?"label":(ST_LABEL[st]||"to do")}</span><span>${st==="label"?"":tod?"today":car?"carried":(b.plan_date&&st!=="done"?esc(b.plan_date.slice(5)):"")}${b.slip_count?` ↻${b.slip_count}`:""}</span></div><div class="bt">${esc(b.title)}</div></div>`;}).join("");
  const svg=`<svg width="${W}" height="${H}" style="position:absolute;left:0;top:0;pointer-events:none"><defs><marker id="arr" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--faint)"/></marker><marker id="arr2" viewBox="0 0 8 8" refX="7" refY="4" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--p3)"/></marker></defs>${edges}</svg>`;
  document.getElementById("view").innerHTML=head
    +(CONNECT_FROM?connectBanner(byId):"")
    +projLinksHTML(d)
    +`<div class="chain-wrap"><div class="canvas" style="width:${W}px;height:${H}px">${svg}${boxes}${ghosts}${svgTop}</div></div>`
    +((EDGE_SEL||CHAIN_SEL)?`<div class="sheetgap"></div><div class="sheet">${EDGE_SEL?edgePanel(byId):blockPanel(byId[CHAIN_SEL])}</div>`:`<div class="hint" style="margin-top:12px">Click a block to see it, log an update, add the next step, or connect it to another block.</div>`);
  renderStaged("p");
}
// the step panel floats at the bottom; clicking empty space (or Esc) puts it away
function closeSheet(){if(!(CHAIN_SEL||EDGE_SEL)||CONNECT_FROM)return;CHAIN_SEL=null;EDGE_SEL=null;ADD_AFTER=null;paintChain();}
document.addEventListener("click",e=>{
  if(DOMAIN!=="breakdown"||!CHAIN_ID||CHAIN_VIEW!=="chain"||!(CHAIN_SEL||EDGE_SEL))return;
  const t=e.target;if(!t.closest||!t.closest("#view"))return;
  if(t.closest("[onclick],.sheet,button,a,input,select,textarea,.askbox,.askscrim"))return;
  closeSheet();
},true);
document.addEventListener("keydown",e=>{
  if(e.key!=="Escape"||DOMAIN!=="breakdown"||!CHAIN_ID||CHAIN_VIEW!=="chain")return;
  if(document.querySelector(".askbox"))return;
  const t=e.target;if(t&&/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))return;
  closeSheet();
});
function linkedChainsHTML(d){const l=d.linked_chains||[];if(!l.length)return `<div class="plinks"><span class="hint">Not linked to any other chain.</span></div>`;
  return `<div class="plinks"><span class="hint">Linked to ${l.length} other chain${l.length>1?"s":""}:</span>${l.map(x=>`<span class="plink" onclick="openOther(${x.id})" title="Open that chain, then use ↩ Back to return">${esc(trunc(x.title,40))}</span>`).join("")}</div>`;}
function projLinksHTML(d){
  const ls=d.project_links||[];if(!ls.length)return linkedChainsHTML(d);
  return linkedChainsHTML(d)+`<div class="plinks"><span class="hint">Connected as a whole:</span>${ls.map(l=>`<span class="plink" onclick="openOther(${l.other_id})" title="${esc(l.note?"why: "+l.note:"Click to go there")}"><b>${l.outgoing?"→":"←"}</b> ${esc(l.label||"linked")} · ${esc(trunc(l.other_title,36))}${l.other_project?` <i>(${esc(trunc(l.other_project,20))})</i>`:""}${l.note?` <em>why: ${esc(trunc(l.note,50))}</em>`:""} ↗<span class="x" onclick="event.stopPropagation();unlinkAny(${l.id})">✕</span></span>`).join("")}</div>`;
}
async function unlinkAny(id){await fetch(`/api/block_links/${id}`,{method:"DELETE"});if(DOMAIN==="breakdown"&&CHAIN_ID)renderChain();}
async function refreshItemLinks(id){
  const box=document.getElementById("itemlinks");if(!box)return;
  const ls=await fetch(`/api/items/${id}/block_links`).then(r=>r.json());
  box.innerHTML=(ls.length?ls.map(l=>`<div class="linkrow"><span class="kind">${l.outgoing?"→":"←"}</span><span class="name" onclick="closeDrawer();openOther(${l.other_id})">${esc(l.other_title)}</span>${l.other_project?`<span class="hint">${esc(l.other_project)}</span>`:l.other_is_chain?`<span class="hint">chain</span>`:""}<span class="clab">${esc(l.label||"linked")}</span><span class="x" onclick="unlinkAny(${l.id});setTimeout(()=>refreshItemLinks(${id}),200)">unlink</span>${l.note?`<div class="linknote">why: ${esc(l.note)}</div>`:""}</div>`).join(""):`<div class="empty" style="padding:6px 2px">Not connected to anything yet.</div>`)+`<button class="btn sm" style="margin-top:6px" onclick="connectFlow(${id})">+ Connect to…</button>`;
}
function blockClick(id){
  if(CONNECT_FROM){
    if(id===CONNECT_FROM)return;
    CONNECT_TO=id;CONNECT_EXT=null;paintChain();focusLabel();return;
  }
  CHAIN_SEL=id;ADD_AFTER=null;EDGE_SEL=null;paintChain();
}
function focusLabel(){setTimeout(()=>{const e=document.getElementById("connlabel");if(e)e.focus();},0);}
function focusStep(){setTimeout(()=>{const e=document.getElementById("stepnew");if(e)e.focus();},0);}
function connectBanner(byId){
  const from=byId[CONNECT_FROM];
  if(!CONNECT_TO)return `<div class="connbanner">Connect “${esc(from.title)}” to… click a block on this chain, <a onclick="connectFind()">or browse chains and the Board</a><a onclick="connectCancel()">Cancel</a></div>`;
  const to=byId[CONNECT_TO]||CONNECT_EXT||{title:""};
  return `<div class="connbanner">“${esc(from.title)}” → “${esc(to.title)}”. How are they related? ${["unblocks","feeds","needs input from","related"].map(l=>`<button class="fchip" onclick="connectSave('${l}')">${l}</button>`).join("")}<input id="connlabel" placeholder="or type your own, Enter" style="width:190px" onkeydown="if(event.key==='Enter')connectSave(this.value)"><input id="connnote" placeholder="Why connect them? (optional)" style="width:260px" onkeydown="if(event.key==='Enter')connectSave(document.getElementById('connlabel').value)"><a onclick="connectCancel()">Cancel</a></div>`;
}
function connectCancel(){CONNECT_FROM=null;CONNECT_TO=null;CONNECT_EXT=null;paintChain();}
async function connectFind(){
  const r=await browse({title:"Connect to which task?",exclude:CONNECT_FROM});
  if(!r)return;
  CONNECT_TO=r.id;CONNECT_EXT={title:r.title};paintChain();focusLabel();
}
async function connectSave(label){
  label=(label||"").trim()||"related";
  const note=(document.getElementById("connnote")||{}).value||"";
  await fetch("/api/block_links",{method:"POST",body:JSON.stringify({from_id:CONNECT_FROM,to_id:CONNECT_TO,label,note})});
  CONNECT_FROM=null;CONNECT_TO=null;CONNECT_EXT=null;renderChain();
}
function stepForm(b){
  const hasNext=CHAIN.blocks.some(x=>x.prev_id===b.id),name=esc(trunc(b.title,28));
  return `<div class="stepform"><input id="stepnew" autocomplete="off" placeholder="${hasNext?`Branch off “${name}”: name the parallel step`:`Next step after “${name}”`}. Enter adds it and keeps going, Esc stops." onkeydown="if(event.key==='Enter')addStep(${b.id});if(event.key==='Escape'){ADD_AFTER=null;paintChain();}"><button class="btn sm primary" onclick="addStep(${b.id})">Add</button><button class="btn sm ghost" onclick="ADD_AFTER=null;paintChain()">Done</button></div>`;
}
function blockPanel(b){
  const d=CHAIN,t0=isoToday(),st=stOf(b),byId={};d.blocks.forEach(x=>byId[x.id]=x);
  const linkRow=(arrow,title,sub,label,id,go,note)=>`<div class="linkrow"><span class="kind">${arrow}</span><span class="name" onclick="${go}">${esc(title)}</span>${sub?`<span class="hint">${esc(sub)}</span>`:""}<span class="clab" onclick="linkLabelClick(${id})" title="Edit this link">${esc(label||"linked")}</span><span class="x" onclick="unlinkBlock(${id})">unlink</span>${note?`<div class="linknote">why: ${esc(note)}</div>`:""}</div>`;
  const inner=d.links.filter(l=>l.from_id===b.id||l.to_id===b.id).map(l=>{const out=l.from_id===b.id,o=byId[out?l.to_id:l.from_id];return linkRow(out?"→":"←",o.title,"",l.label,l.id,`CHAIN_SEL=${o.id};ADD_AFTER=null;paintChain()`,l.note);});
  const ext=(d.external_links||[]).filter(l=>l.from_id===b.id||l.to_id===b.id).map(l=>linkRow(l.outgoing?"→":"←",l.other_title,l.other_project,l.label,l.id,`openWork(${l.other_id})`,l.note));
  const links=[...inner,...ext].join("");
  const recentRows=d.trace.filter(t=>t.item_id===b.id&&(t.kind==="log"||t.kind==="attach")).slice(-3).reverse();
  const recent=recentRows.map(t=>t.kind==="attach"?`<div class="logentry attev"><div class="when"><span>${when(t.ts)} · attached</span></div><div class="attgrid one">${fileCard(t.file)}</div></div>`:`<div class="logentry"><div class="when"><span>${chanBadge(t)}${when(t.ts)}</span><span class="acts"><a onclick="entryAttach(${b.id},${t.entry_id})">Attach</a></span></div><div class="txt">${esc(t.body)}</div>${attChip(t)}${entryFiles(t.files)}</div>`).join("");
  const isLbl=b.work_type==="label";
  const opts=[["todo","To do"],["doing","Doing"],["waiting","Waiting"],["done","Done"]].map(([k,l])=>`<option value="${k}" ${k===st?"selected":""}>${l}</option>`).join("");
  const chans=Object.entries(CHAN).map(([k,l])=>`<option value="${k}">${l}</option>`).join("");
  return `<div class="bpanel"><div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap"><input style="flex:1;min-width:220px;font-weight:600" value="${esc(b.title)}" onchange="blockSave(${b.id},'title',this.value)">
      ${isLbl?`<span class="hint">A label: no status, never on Today</span>`:`<select onchange="blockStatus(${b.id},this.value)">${opts}</select>
      <input type="date" value="${esc(b.plan_date||"")}" onchange="dc(this,v=>blockSave(${b.id},'plan_date',v))" title="Planned for"><input type="time" value="${esc(b.plan_time||"")}" onchange="blockSave(${b.id},'plan_time',this.value)" title="Time (optional)" style="width:auto">`}</div>
    ${b.last_reason&&st!=="done"?`<div class="preason" style="margin-top:8px">last push: ${esc(b.last_reason)}</div>`:""}
    ${b.outcome?`<div class="pout" style="margin-top:8px">outcome: ${esc(b.outcome)}</div>`:""}
    <div class="bacts">${isLbl?`<button class="btn sm" onclick="setLabel(${b.id},false)" title="Turn it back into a normal step with a status">Make it a task</button>`:`<button class="btn sm" onclick="toToday(${b.id})">${b.plan_date===t0?"▶ today ✓":"▶ Today"}</button>`}<button class="btn sm" onclick="ADD_AFTER=${b.id};paintChain();focusStep()">+ step after</button><button class="btn sm" onclick="attachHere(${b.id})">Attach task…</button><button class="btn sm" onclick="rechain(${b.id})" title="Choose which step this one follows, or make it a starting step">Re-chain…</button>${isLbl?"":`<button class="btn sm" onclick="setLabel(${b.id},true)" title="Just a heading for grouping: no status, never on Today">Make it a label</button>`}<button class="btn sm" onclick="mergeInto(${b.id})" title="Fold this step into another one, keeping its log, files and connections">Merge into…</button><button class="btn sm" onclick="connectFlow(${b.id})">Connect to…</button><button class="btn sm" onclick="openWork(${b.id})">Full details</button>${b.status!=="done"?`<button class="btn sm" onclick="dropItem(${b.id})">✕ Won't do</button>`:""}<button class="btn sm del" style="margin-left:auto" onclick="delBlock(${b.id})">Delete</button></div>
    ${ADD_AFTER===b.id?stepForm(b):""}
    ${links?`<div style="margin-top:8px">${links}</div>`:""}
    ${attBox(b.id,d.files.filter(f=>f.item_id===b.id&&f.src==="attachment"),"p")}
    <div class="logform"><div class="logrow"><select id="bchan">${chans}</select><input id="blog" autocomplete="off" placeholder="What happened or was said? A line is enough." onkeydown="if(event.key==='Enter')blockLog(${b.id})"></div>
      <div id="stg-p" class="staged"></div>
      <div class="logrow"><button class="btn sm" onclick="stagePick('p')">Attach…</button><span class="hint">or paste a screenshot here</span><button class="btn sm primary" style="margin-left:auto" onclick="blockLog(${b.id})">Log</button></div></div>
    ${recent?`<div style="margin-top:10px">${recent}</div>`:""}</div>`;
}
async function blockSave(id,key,val){await api.update(id,{[key]:val});renderChain();}
async function blockStatus(id,v){if(v==="waiting"){await setWaiting(id);renderChain();return;}if(v==="done"){if(!(await finishItem(id))){renderChain();return;}}else await api.update(id,{status:v});renderChain();}
async function blockLog(id){
  const body=document.getElementById("blog").value.trim(),ch=document.getElementById("bchan").value,staged=stagedItems("p");
  if(!body&&!staged.length)return;
  const list=await api.addEntry(id,{body:body||`Attached ${staged.length} item${staged.length>1?"s":""}`,channel:ch});
  await uploadStaged("p",id,list[list.length-1].id);
  renderChain();
}
async function addStep(prevId){
  const inp=document.getElementById(prevId?"stepnew":"firststep"),title=inp&&inp.value.trim();
  if(!title)return;
  const nw=await api.create({domain:"work",title,parent_id:CHAIN_ID,prev_id:prevId,workstream:CHAIN.project.workstream||"",status:"todo"});
  if(nw&&nw.id){CHAIN_SEL=nw.id;ADD_AFTER=nw.id;}
  await renderChain();focusStep();
}
async function attachHere(prevId){
  const r=await browse({title:"Attach which task as the next step?",exclude:CHAIN_ID});
  if(!r)return;
  await fetch(`/api/items/${r.id}/attach`,{method:"POST",body:JSON.stringify({project_id:CHAIN_ID,prev_id:prevId})});
  CHAIN_SEL=r.id;renderChain();
}
async function setLabel(bid,on){
  if(on&&!confirm("Make this a label? It loses its status and planned date, and stays out of Today and the step counts."))return;
  await fetch(`/api/items/${bid}/label`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({on})});
  CHAIN_SEL=bid;renderChain();
}
async function mergeInto(bid){
  const dsc=descendants(bid),b=CHAIN.blocks.find(x=>x.id===bid);
  const options=CHAIN.blocks.filter(x=>x.id!==bid&&!dsc.has(x.id)).map(x=>({id:x.id,title:x.title,hint:""}));
  const r=await pick({title:"Merge “"+trunc(b?b.title:"",30)+"” into which step?",placeholder:"Search the steps of this chain",options});
  if(!r)return;
  const t=await ask({title:"Name for the merged step",value:r.title+" + "+(b?b.title:"")});
  if(t===null||t===undefined)return;
  const res=await fetch(`/api/items/${bid}/merge`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({into:r.id,title:t})}).then(x=>x.json());
  if(res.error){alert(res.error);return;}
  CHAIN_SEL=r.id;renderChain();
}
async function delBlock(id){if(!confirm("Delete this step? The steps after it will reconnect to the one before it."))return;await api.del(id);CHAIN_SEL=null;renderChain();}
async function unlinkBlock(lid){await fetch(`/api/block_links/${lid}`,{method:"DELETE"});renderChain();}
function traceHTML(d){
  const label={added:"step added",done:"completed",attach:"attached",log:""};
  const chips=[["all","All"],["email","Email"],["slack","Slack"],["meeting","Meeting"],["verbal","Verbal"],["note","Notes"],["files","Files"],["activity","Activity"]];
  const match=t=>TRACE_CH==="all"||(TRACE_CH==="files"?(t.kind==="attach"||!!t.attach_value||!!(t.files&&t.files.length)):TRACE_CH==="activity"?(t.kind==="added"||t.kind==="done"||(t.kind==="log"&&!t.channel&&!t.attach_value)):t.channel===TRACE_CH);
  const rows=d.trace.filter(match).map(t=>`<div class="logentry"><div class="when"><span>${chanBadge(t)}${when(t.ts)} · <a onclick="CHAIN_VIEW='chain';CHAIN_SEL=${t.item_id};ADD_AFTER=null;paintChain()">${esc(t.title)}</a>${label[t.kind]?" · "+label[t.kind]:""}</span></div>${(t.body&&t.kind!=="attach")?`<div class="txt">${esc(t.body)}</div>`:""}${attChip(t)}${t.file?`<div class="attgrid one">${fileCard(t.file,false)}</div>`:""}${entryFiles(t.files)}</div>`).join("");
  return `<div class="filterbar" style="padding:0 0 12px">${chips.map(([k,l])=>`<button class="fchip ${TRACE_CH===k?'on':''}" onclick="TRACE_CH='${k}';paintChain()">${l}</button>`).join("")}</div><div class="panel">${rows||`<div class="empty">Nothing here yet.</div>`}</div>`;
}
// ---------- hover preview: a short summary, click still opens everything
let HOVER_T=null,MOUSE={x:0,y:0};
document.addEventListener("mousemove",e=>{MOUSE={x:e.clientX,y:e.clientY};});
function hoverOn(html,el,atPointer){
  hoverOff();
  HOVER_T=setTimeout(()=>{
    const c=document.createElement("div");c.id="hovercard";c.className="hovercard";c.innerHTML=html;document.body.appendChild(c);
    const r=el.getBoundingClientRect(),cw=c.offsetWidth,ch=c.offsetHeight;
    let x=r.right+10,y=r.top;
    if(atPointer&&MOUSE.x){x=MOUSE.x+16;y=MOUSE.y+16;if(x+cw>innerWidth-8)x=MOUSE.x-cw-16;}
    else if(x+cw>innerWidth-8)x=Math.max(8,r.left-cw-10);
    c.style.left=Math.max(8,x)+"px";c.style.top=Math.min(Math.max(8,y),Math.max(8,innerHeight-ch-8))+"px";
  },260);
}
function hoverOff(){clearTimeout(HOVER_T);const c=document.getElementById("hovercard");if(c)c.remove();}
window.addEventListener("scroll",hoverOff,true);
function hoverBlock(id,el){
  const b=CHAIN.blocks.find(x=>x.id===id);if(!b)return;
  const d=CHAIN,t0=isoToday(),st=stOf(b),car=b.plan_date&&b.plan_date<t0&&st!=="done";
  const logs=d.trace.filter(t=>t.item_id===id&&t.kind==="log").slice(-2).reverse();
  const files=d.files.filter(f=>f.item_id===id),imgs=files.filter(f=>f.kind==="image").slice(0,3);
  const nConn=d.links.filter(l=>l.from_id===id||l.to_id===id).length+(d.external_links||[]).filter(l=>l.from_id===id||l.to_id===id).length;
  const counts=[files.length?`${files.length} file${files.length>1?"s":""}`:"",nConn?`${nConn} connection${nConn>1?"s":""}`:"",b.entry_count?`${b.entry_count} update${b.entry_count>1?"s":""}`:""].filter(Boolean).join(" · ");
  const plan=st==="done"?"":(b.plan_date===t0?`<span class="pill wt-bau">today</span>`:car?`<span class="pill due over">carried</span>`:b.plan_date?`<span class="pill src">${esc(b.plan_date)}</span>`:"");
  hoverOn(`<div class="hc-title">${esc(b.title)}</div><div class="hc-meta"><span class="pill ${st==='done'?'st-answered':st==='waiting'?'stale':'src'}">${ST_LABEL[st]||"to do"}</span>${plan}${b.slip_count?`<span class="pill stale">pushed ${b.slip_count}×</span>`:""}</div>`
    +((b.last_reason&&st!=="done")?`<div class="preason">last push: ${esc(trunc(b.last_reason,100))}</div>`:"")
    +(b.outcome?`<div class="pout">outcome: ${esc(trunc(b.outcome,120))}</div>`:"")
    +logs.map(t=>`<div class="hc-log">${chanBadge(t)}<span>${esc(trunc(t.body,110))}</span><small>${when(t.ts)}</small></div>`).join("")
    +(imgs.length?`<div class="hc-imgs">${imgs.map(f=>`<img src="${fileSrc(f)}" alt="">`).join("")}</div>`:"")
    +(counts?`<div class="hint">${counts}</div>`:`<div class="hint">Nothing logged yet.</div>`)
    +`<div class="hint">Click for details</div>`,el);
}

// ---------- editing connectors
function selectEdge(type,id){EDGE_SEL={type,id};CHAIN_SEL=null;ADD_AFTER=null;CONNECT_FROM=null;CONNECT_TO=null;paintChain();}
function descendants(id){
  const out=new Set(),stack=[id];
  while(stack.length){const x=stack.pop();CHAIN.blocks.filter(b=>b.prev_id===x).forEach(b=>{if(!out.has(b.id)){out.add(b.id);stack.push(b.id);}});}
  return out;
}
function edgePanel(byId){
  const e=EDGE_SEL,short=t=>esc(trunc(t,32)),chips=(arr,fn)=>arr.map(l=>`<button class="fchip" onclick="${fn}('${l}')">${l}</button>`).join("");
  if(e.type==="chain"){
    const b=byId[e.id],a=b&&byId[b.prev_id];if(!a){EDGE_SEL=null;return "";}
    return `<div class="bpanel"><div class="edgehead"><b>Connection</b><span class="pill ws">${short(a.title)}</span> → <span class="pill ws">${short(b.title)}</span></div>
      <div class="hint" style="margin:6px 0 10px">“${esc(b.title)}” comes after “${esc(a.title)}”. Label the arrow if the order has a condition.</div>
      <div class="edgerow">${chips(["then","after approval","once received","if needed"],"chainLabelChip")}<input id="edgelabel" value="${esc(b.prev_label||"")}" placeholder="or type a label, Enter" style="width:190px" onkeydown="if(event.key==='Enter')saveChainLabel(${b.id},this.value)"><button class="btn sm" onclick="saveChainLabel(${b.id},document.getElementById('edgelabel').value)">Save label</button></div>
      <div class="bacts"><button class="btn sm" onclick="rewirePrev(${b.id})">Change what it follows…</button><button class="btn sm" onclick="insertBetween(${b.id})">Insert a step between</button><button class="btn sm" onclick="detachBlock(${b.id})">Detach (start its own lane)</button><button class="btn sm ghost" style="margin-left:auto" onclick="EDGE_SEL=null;paintChain()">Close</button></div></div>`;
  }
  let l=CHAIN.links.find(x=>x.id===e.id);const isExt=!l;
  if(!l)l=(CHAIN.external_links||[]).find(x=>x.id===e.id);
  const mk=id=>byId[id]||(l&&l.other_id===id?{title:l.other_title}:null);
  const a=l&&mk(l.from_id),b=l&&mk(l.to_id);if(!a||!b){EDGE_SEL=null;return "";}
  return `<div class="bpanel"><div class="edgehead"><b>Dependency link</b><span class="pill ws">${short(a.title)}</span> ⇢ <span class="pill ws">${short(b.title)}</span></div>
    <div class="hint" style="margin:6px 0 10px">“${esc(a.title)}” <b>${esc(l.label||"linked")}</b> “${esc(b.title)}”.</div>
    <div class="edgerow">${chips(["unblocks","feeds","needs input from","related"],"linkLabelChip")}<input id="edgelabel" value="${esc(l.label||"")}" placeholder="or type a label, Enter" style="width:190px" onkeydown="if(event.key==='Enter')saveLinkLabel(${l.id},this.value)"><button class="btn sm" onclick="saveLinkLabel(${l.id},document.getElementById('edgelabel').value)">Save label</button></div>
    <div class="edgerow" style="margin-top:8px"><input id="edgenote" value="${esc(l.note||"")}" placeholder="Why are these connected? (optional)" style="flex:1;min-width:220px" onkeydown="if(event.key==='Enter')putLink(${l.id},{note:this.value})"><button class="btn sm" onclick="putLink(${l.id},{note:document.getElementById('edgenote').value})">Save reason</button></div>
    <div class="bacts"><button class="btn sm" onclick="swapLink(${l.id})">Swap direction</button>${isExt?`<button class="btn sm" onclick="openOther(${l.other_id})">Open “${esc(trunc(l.other_title,28))}”${l.other_project?" in "+esc(trunc(l.other_project,20)):""}</button>`:`<button class="btn sm" onclick="repointLink(${l.id},'from')">Change where it starts…</button><button class="btn sm" onclick="repointLink(${l.id},'to')">Change where it points…</button>`}<button class="btn sm ghost" style="margin-left:auto" onclick="EDGE_SEL=null;paintChain()">Close</button><button class="btn sm del" onclick="deleteLink(${l.id})">Delete link</button></div></div>`;
}
function chainLabelChip(label){saveChainLabel(EDGE_SEL.id,label);}
function linkLabelChip(label){saveLinkLabel(EDGE_SEL.id,label);}
async function saveChainLabel(bid,label){await api.update(bid,{prev_label:(label||"").trim()});renderChain();}
async function rewirePrev(bid){
  const dsc=descendants(bid);
  const options=CHAIN.blocks.filter(b=>b.id!==bid&&!dsc.has(b.id)).map(b=>({id:b.id,title:b.title,hint:ST_LABEL[stOf(b)]||"to do"}));
  const r=await pick({title:"What should this step follow?",placeholder:"Search the steps of this chain",options});
  if(!r)return;
  await api.update(bid,{prev_id:r.id});renderChain();
}
async function insertBetween(bid){
  const b=CHAIN.blocks.find(x=>x.id===bid),a=b&&CHAIN.blocks.find(x=>x.id===b.prev_id);if(!a)return;
  const t=await ask({title:`New step between “${trunc(a.title,26)}” and “${trunc(b.title,26)}”`,placeholder:"Name the step",okLabel:"Insert"});
  if(!t)return;
  const nw=await api.create({domain:"work",title:t,parent_id:CHAIN_ID,prev_id:a.id,workstream:CHAIN.project.workstream||"",status:"todo"});
  await api.update(bid,{prev_id:nw.id,prev_label:""});
  EDGE_SEL=null;CHAIN_SEL=nw.id;renderChain();
}
// move a step to follow something else (its own follow-ups come along), or make it a starting step
async function rechain(bid){
  const dsc=descendants(bid),b=CHAIN.blocks.find(x=>x.id===bid);
  const options=[{id:-1,title:"▸ Nothing: make it a starting step",hint:b&&b.prev_id?"its own lane":"already is"}].concat(
    CHAIN.blocks.filter(x=>x.id!==bid&&!dsc.has(x.id)).map(x=>({id:x.id,title:x.title,hint:(ST_LABEL[stOf(x)]||"to do")+(x.id===(b&&b.prev_id)?" · current":"")})));
  const r=await pick({title:"What should “"+trunc(b?b.title:"",34)+"” follow?",placeholder:"Search the steps of this chain",options});
  if(!r)return;
  if(r.id===-1)await api.update(bid,{prev_id:0,prev_label:""});else await api.update(bid,{prev_id:r.id});
  CHAIN_SEL=bid;renderChain();
}
async function startLane(pid){
  const t=await ask({title:"New starting step",label:"A separate lane that begins here, not after another step.",placeholder:"e.g. Pull the vulnerability list",okLabel:"Add"});
  if(!t||!t.trim())return;
  const p=CHAIN.project||{};
  const nw=await api.create({domain:"work",title:t.trim(),parent_id:pid,prev_id:0,workstream:p.workstream||"",status:"todo"});
  if(nw&&nw.id)CHAIN_SEL=nw.id;renderChain();
}
async function detachBlock(bid){await api.update(bid,{prev_id:0,prev_label:""});EDGE_SEL=null;renderChain();}
async function putLink(id,body){await fetch(`/api/block_links/${id}`,{method:"PUT",body:JSON.stringify(body)});renderChain();}
async function saveLinkLabel(id,label){putLink(id,{label:(label||"").trim()||"related"});}
function swapLink(id){const l=CHAIN.links.find(x=>x.id===id)||(CHAIN.external_links||[]).find(x=>x.id===id);if(l)putLink(id,{from_id:l.to_id,to_id:l.from_id});}
async function openOther(id){
  const all=await api.list(),it=all.find(i=>i.id===id);if(!it)return;ITEMS=all;
  const here=(DOMAIN==="breakdown"&&CHAIN_ID&&CHAIN&&CHAIN.project)?{chain:CHAIN_ID,sel:CHAIN_SEL,title:CHAIN.project.title}:null;
  const mark=()=>{if(here)BACK_STACK.push(here);if(BACK_STACK.length>12)BACK_STACK.shift();};
  if(it.parent_id){mark();goChain(it.parent_id);CHAIN_SEL=id;}
  else if(it.work_type==="project"||all.some(x=>x.parent_id===id)){mark();goChain(id);}
  else openWork(id);
}
function goBack(){const b=BACK_STACK.pop();if(!b)return;goChain(b.chain);CHAIN_SEL=b.sel;}
async function repointLink(id,end){
  const l=CHAIN.links.find(x=>x.id===id);if(!l)return;
  const other=end==="from"?l.to_id:l.from_id;
  const options=CHAIN.blocks.filter(b=>b.id!==other).map(b=>({id:b.id,title:b.title,hint:ST_LABEL[stOf(b)]||"to do"}));
  const r=await pick({title:end==="from"?"Where should the link start?":"Where should the link point?",placeholder:"Search the steps of this chain",options});
  if(!r)return;
  putLink(id,end==="from"?{from_id:r.id}:{to_id:r.id});
}
async function deleteLink(id){await fetch(`/api/block_links/${id}`,{method:"DELETE"});EDGE_SEL=null;renderChain();}
function linkLabelClick(id){
  if(CHAIN.links.some(l=>l.id===id)){selectEdge("link",id);return;}
  editLinkLabel(id);
}
async function editLinkLabel(id){
  const l=(CHAIN.external_links||[]).find(x=>x.id===id);if(!l)return;
  const n=await ask({title:"Link label",value:l.label||"",okLabel:"Save"});
  if(n)putLink(id,{label:n});
}
document.addEventListener("keydown",e=>{if(e.key==="Escape"){if(CONNECT_FROM)connectCancel();else if(EDGE_SEL){EDGE_SEL=null;paintChain();}}});

window.addEventListener("resize",()=>{clearTimeout(window._rz);window._rz=setTimeout(()=>{if(DOMAIN==="breakdown"&&CHAIN_ID&&CHAIN&&CHAIN_VIEW==="chain"){const v=document.getElementById("view"),mc=Math.max(2,Math.floor(((v?v.clientWidth:1200)-16-BLK.pad*2+BLK.gx)/(BLK.w+BLK.gx)));if(mc!==CHAIN_MC_LAST)paintChain();}},250);});
const repLabel=n=>({7:"weekly",14:"bi-weekly",30:"monthly",90:"quarterly"}[n]||("every "+n+"d"));
function dc(el,fn){clearTimeout(el._t);if(!el.value||+el.value.slice(0,4)<2000)return;const go=()=>{clearTimeout(el._t);el.onblur=null;fn(el.value);};el._t=setTimeout(go,1000);el.onblur=go;}

let BD_KIDS={};
function routineSteps0(t){
  const co=ITEMS.find(i=>i.rec_id===t.id),ks=co?(BD_KIDS[co.id]||[]):[];
  const strip=ks.length?`<span class="strip" style="flex:0 0 auto">${ks.slice(0,10).map(b=>`<i class="sq st-${stOf(b)}" title="${esc(b.title)}"></i>`).join("")}</span>`:"";
  return strip+`<button class="btn ghost sm" onclick="event.stopPropagation();routineSteps(${t.id})" title="Steps / chain for this routine">⛓ ${ks.length?ks.filter(b=>b.status==="done").length+"/"+ks.length+" steps":"+ steps"}</button>`;
}
async function routineSteps(rid){
  const it=await fetch(`/api/bau/${rid}/chain`,{method:"POST",body:"{}"}).then(r=>r.json());
  if(!it||!it.id)return;
  ITEMS=await api.list();await breakDown(it.id);
}
async function breakDown(id){
  const it=ITEMS.find(i=>i.id===id);if(!it)return;
  if(ITEMS.some(i=>i.parent_id===id)){goChain(id);return;}
  const t=await ask({title:"Break down: "+trunc(it.title,40),label:"What's the first step?",placeholder:"e.g. Get the device list from CMDB",okLabel:"Start chain"});
  if(!t)return;
  await api.create({domain:"work",title:t,parent_id:id,prev_id:0,workstream:it.workstream||"",status:"todo"});
  ITEMS=await api.list();goChain(id);
}
// ---- waiting on someone: who, and when to chase
function waitForm(it){
  return new Promise(resolve=>{
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">Waiting on…</div><div class="asklabel">${esc(trunc(it.title||"",70))}</div>
      <input class="askin" id="wf-who" placeholder="Who or what? e.g. Endpoint team" autocomplete="off" value="${esc(it.waiting_on||"")}">
      <div class="asklabel" style="margin-top:12px">Chase me on</div>
      <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><input type="date" id="wf-d" value="${esc(it.chase_date||isoShift(isoToday(),2))}" style="width:auto"><button class="btn sm" data-n="1">tomorrow</button><button class="btn sm" data-n="2">+2 days</button><button class="btn sm" data-n="7">+1 week</button></div>
      <div class="askrow"><button class="btn ghost askcancel">Cancel</button><button class="btn primary askok">Set waiting</button></div></div>`;
    document.body.appendChild(root);
    const who=root.querySelector("#wf-who"),dt=root.querySelector("#wf-d");who.focus();who.select();
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const ok=()=>{const y=+(dt.value||"").slice(0,4);done({who:who.value.trim(),date:(y>=2000?dt.value:"")});};
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}else if(e.key==="Enter"&&document.activeElement===who){e.preventDefault();ok();}};
    document.addEventListener("keydown",key,true);
    root.querySelectorAll("[data-n]").forEach(b=>b.onclick=()=>{dt.value=isoShift(isoToday(),+b.dataset.n);});
    root.querySelector(".askok").onclick=ok;root.querySelector(".askcancel").onclick=()=>done(null);root.querySelector(".askscrim").onclick=()=>done(null);
  });
}
async function setWaiting(id){
  const it=ITEMS.find(i=>i.id===id)||{title:""};
  const r=await waitForm(it);if(!r)return false;
  await api.update(id,{status:"waiting",waiting_on:r.who,chase_date:r.date});
  await api.addEntry(id,{body:`Waiting on ${r.who||"someone"}${r.date?" — chase on "+r.date:""}`,channel:""});
  const x=ITEMS.find(i=>i.id===id);if(x){x.status="waiting";x.waiting_on=r.who;x.chase_date=r.date;}
  return true;
}
function waitRow(p){
  const t0=isoToday(),due=p.chase_date&&p.chase_date<=t0;
  const n=due?Math.round((new Date(t0+"T00:00:00")-new Date(p.chase_date+"T00:00:00"))/86400000):0;
  const crumb=[p.workstream,p.parent_title].filter(Boolean).map(esc).join(" › ");
  const when=p.chase_date?(due?(n?`chase overdue ${n}d`:"chase today"):"chase "+esc(p.chase_date)):"no chase date";
  return `<div class="trow2 ${due?'soonrow':''}"><div class="pmain" onclick="openWork(${p.id})"><div class="ptitle">${esc(p.title)||"untitled"}</div><div class="pcrumb">${crumb?crumb+" · ":""}waiting on ${esc(p.waiting_on||"?")}</div></div>
    <span class="pill ${due?'due over':'src'}">${when}</span><button class="btn sm ${due?'primary':''}" onclick="event.stopPropagation();chased(${p.id})">chased</button>${chainBtn(p)}<button class="btn ghost sm" onclick="event.stopPropagation();pushChase(${p.id})">push…</button><button class="btn ghost sm" onclick="event.stopPropagation();gotReply(${p.id})">got reply</button>${(!p.waiting_on&&!p.chase_date)?`<button class="btn ghost sm" onclick="event.stopPropagation();fixWait(${p.id})">set who/when</button>`:""}</div>`;
}
async function chased(id){
  const note=await ask({title:"Chased",label:"What did you do? (optional)",placeholder:"e.g. Pinged them on Slack",okLabel:"Log, chase again in 2 days",skipLabel:"Just log"});
  if(note===null)return;
  const d=isoShift(isoToday(),2);
  await api.update(id,{chase_date:d});
  await api.addEntry(id,{body:`Chased${note?": "+note:""} — next chase ${d}`,channel:"note"});
  renderPlanner();
}
function pushChase(id){
  const p=ITEMS.find(i=>i.id===id)||{},base=(p.chase_date&&p.chase_date>isoToday())?p.chase_date:isoToday();
  const root=document.createElement("div");
  const chips=[["tomorrow",1],["in 2 days",2],["in 3 days",3],["next week",7]].map(([l,n])=>`<button class="fchip" data-n="${n}">${l}</button>`).join("");
  root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">Push the chase</div><div class="asklabel">${esc(trunc(p.title||"",50))}${p.chase_date?" · currently "+esc(p.chase_date):""}</div><div style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0">${chips}</div><input class="askin" type="date" value="${isoShift(base,1)}"><input class="askin" style="margin-top:8px" placeholder="Why? (optional)"><div class="askrow"><button class="btn sm ghost askcancel">Cancel</button><button class="btn sm primary askok">Push</button></div></div>`;
  document.body.appendChild(root);
  const [dt,why]=root.querySelectorAll(".askin"),close=()=>{document.removeEventListener("keydown",key,true);root.remove();};
  const key=e=>{if(e.key==="Escape"){e.stopPropagation();close();}else if(e.key==="Enter"){e.preventDefault();go();}};
  document.addEventListener("keydown",key,true);
  root.querySelectorAll("[data-n]").forEach(b=>b.onclick=()=>{dt.value=isoShift(isoToday(),+b.dataset.n);});
  root.querySelector(".askscrim").onclick=root.querySelector(".askcancel").onclick=close;
  async function go(){
    const d=dt.value;if(!d)return;close();
    await api.update(id,{chase_date:d});
    await api.addEntry(id,{body:`Chase pushed to ${d}`+(why.value.trim()?": "+why.value.trim():""),channel:"note"});
    renderPlanner();
  }
  root.querySelector(".askok").onclick=go;dt.focus();
}
async function gotReply(id){
  const note=await ask({title:"Got a reply",label:"What did they say? (optional)",placeholder:"e.g. List is coming Thursday",okLabel:"Log, put it in today",skipLabel:"Skip note"});
  if(note===null)return;
  await api.update(id,{status:"doing",plan_date:isoToday()});
  await api.addEntry(id,{body:"Got a reply"+(note?": "+note:""),channel:"note"});
  renderPlanner();
}

async function todayCapture(){
  const inp=document.getElementById("tcap"),v=inp.value.trim();if(!v)return;
  const wt=document.getElementById("tcapwt").value;
  const nw=await api.create({domain:"work",title:v,work_type:wt});
  const tm=(document.getElementById("tcaptime")||{}).value||"";
  if(nw&&nw.id)await api.update(nw.id,{plan_date:PLAN_DATE,status:"todo",plan_time:tm});
  await renderPlanner();const e=document.getElementById("tcap");if(e)e.focus();
}
function inboxRow(p){
  return `<div class="trow2"><div class="pmain" onclick="openWork(${p.id})"><div class="ptitle">${esc(p.title)||"untitled"}</div>${p.workstream?`<div class="pcrumb">${esc(p.workstream)}</div>`:""}</div>
    ${p.work_type?`<span class="pill wt-${p.work_type}">${WTLABEL[p.work_type]||p.work_type}</span>`:""}
    ${chainBtn(p)}<button class="btn sm primary" onclick="event.stopPropagation();inboxTo(${p.id},'plan')">plan for ${PLAN_DATE===isoToday()?"today":"this day"}</button><button class="btn ghost sm" onclick="event.stopPropagation();inboxTo(${p.id},'later')">later</button><button class="btn ghost sm" onclick="event.stopPropagation();dropItem(${p.id})">won't do</button></div>`;
}
async function inboxTo(id,how){
  await api.update(id,how==="plan"?{plan_date:PLAN_DATE,status:"todo"}:{status:"backlog"});renderPlanner();
}
async function fixWait(id){ITEMS=await api.list();if(await setWaiting(id))renderPlanner();}
// won't do: off every list, kept with the reason
async function dropItem(id){
  const it=ITEMS.find(i=>i.id===id);
  const r=await ask({title:"Won't do"+(it?": "+trunc(it.title,40):""),label:"Why not? One line, kept for your records.",placeholder:"e.g. Superseded by the new process",okLabel:"Won't do",skipLabel:"No reason"});
  if(r===null)return;
  await fetch(`/api/items/${id}/drop`,{method:"POST",body:JSON.stringify({reason:r})});
  ITEMS=await api.list();CHAIN_SEL=null;closeDrawer();
  if(DOMAIN==="breakdown")renderBreakdown();else if(DOMAIN==="today")renderPlanner();else load();
}

// browse(): pick a task by looking around: chains on one side, the Board's columns on the other
function browse({title,exclude=0,canvas=false}){
  return new Promise(async resolve=>{
    const all=await api.list();
    const items=all.filter(i=>i.domain==="work"&&!i.rec_id&&i.id!==exclude&&i.status!=="done");
    const byId={};all.forEach(i=>byId[i.id]=i);
    const kidsOf={};items.forEach(i=>{if(i.parent_id)(kidsOf[i.parent_id]=kidsOf[i.parent_id]||[]).push(i);});
    const chains=all.filter(i=>!i.parent_id&&!i.rec_id&&i.status!=="done"&&(i.work_type==="project"||(kidsOf[i.id]||[]).length)).sort((a,b)=>(a.id===CHAIN_ID?-1:b.id===CHAIN_ID?1:0));
    const cols=WORK_COLS.map(([k,l])=>({key:"c:"+k,label:l,list:items.filter(i=>!i.parent_id&&i.status===k&&i.work_type!=="project")}));
    const src=[];
    chains.forEach(c=>src.push({key:"p:"+c.id,label:c.title,sub:(c.id===CHAIN_ID?"this chain · ":"")+((kidsOf[c.id]||[]).length)+" steps",group:"Chains",list:[c,...(kidsOf[c.id]||[])]}));
    cols.forEach(c=>src.push({key:c.key,label:c.label,sub:c.list.length+"",group:"Board",list:c.list}));
    let cur=(src.find(s=>s.list.length)||src[0]||{}).key,q="";
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox wide" role="dialog"><div class="asktitle">${esc(title)}</div><input class="askin" placeholder="Search everything, or browse on the left" autocomplete="off"><div class="browse"><div class="bsrc"></div><div class="bitems"></div></div><div class="askrow">${canvas?`<button class="btn ghost askcanvas" style="margin-right:auto">Pick a block on this chain instead</button>`:""}<button class="btn ghost askcancel">Cancel</button></div></div>`;
    document.body.appendChild(root);
    const cv=root.querySelector(".askcanvas");if(cv)cv.onclick=()=>done({canvas:true});
    const inp=root.querySelector(".askin"),L=root.querySelector(".bsrc"),Rt=root.querySelector(".bitems");
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const itemRow=i=>{const par=i.parent_id?byId[i.parent_id]:null;const hint=[par?par.title:"",i.workstream&&!par?i.workstream:"",ST_LABEL[stOf(i)]||i.status].filter(Boolean).join(" · ");
      if(!i.parent_id&&(i.work_type==="project"||kidsOf[i.id]))return `<div class="pickrow" data-id="${i.id}" style="border-bottom:1px solid var(--line)"><span>▣ The whole chain: ${esc(i.title)}</span><span class="h">main task</span></div>`;
      return `<div class="pickrow" data-id="${i.id}"><span>${esc(i.title)||"untitled"}</span><span class="h">${esc(hint)}</span></div>`;};
    const paint=()=>{
      let lastG="";
      L.innerHTML=src.map(s=>{const g=s.group!==lastG?`<div class="bgrp">${s.group}</div>`:"";lastG=s.group;return g+`<div class="bsr ${!q&&s.key===cur?'on':''}" data-k="${esc(s.key)}"><span>${esc(trunc(s.label,30))}</span><small>${esc(s.sub)}</small></div>`;}).join("");
      let list;
      if(q){const ql=q.toLowerCase();list=items.filter(i=>((i.title||"")+" "+(i.workstream||"")+" "+((byId[i.parent_id]||{}).title||"")).toLowerCase().includes(ql)).slice(0,60);}
      else list=(src.find(s=>s.key===cur)||{list:[]}).list;
      Rt.innerHTML=list.length?list.map(itemRow).join(""):`<div class="pickrow" style="color:var(--faint)">${q?"No matches":"Nothing here"}</div>`;
      L.querySelectorAll(".bsr").forEach(e=>e.onclick=()=>{cur=e.dataset.k;q="";inp.value="";paint();});
      Rt.querySelectorAll("[data-id]").forEach(e=>e.onclick=()=>{const i=byId[+e.dataset.id];const par=i.parent_id?byId[i.parent_id]:null;done({id:i.id,title:i.title,hint:par?par.title:(i.workstream||"")});});
    };
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}};
    document.addEventListener("keydown",key,true);
    inp.oninput=()=>{q=inp.value.trim();paint();};
    root.querySelector(".askcancel").onclick=()=>done(null);root.querySelector(".askscrim").onclick=()=>done(null);
    paint();inp.focus();
  });
}

// ---- connect: browse every chain and the Board, then say how and why
function connectForm(from,to){
  return new Promise(resolve=>{
    let a=from,b=to,label="related";
    const labs=["unblocks","feeds","needs input from","related"];
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">Connect</div>
      <div class="cf-dir" style="margin:6px 0 12px;line-height:1.9"></div>
      <div class="asklabel">How are they related?</div>
      <div class="cf-chips" style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px"></div>
      <input class="askin cf-label" placeholder="or type your own" autocomplete="off">
      <div class="asklabel" style="margin-top:12px">Why connect them? (optional, kept in both histories)</div>
      <input class="askin cf-note" placeholder="e.g. the inventory needs the owner list from this task" autocomplete="off">
      <div class="askrow"><button class="btn ghost cf-back" style="margin-right:auto">‹ Back</button><button class="btn ghost cf-swap" title="Swap direction">⇄ swap</button><button class="btn ghost askcancel">Cancel</button><button class="btn primary askok">Connect</button></div></div>`;
    document.body.appendChild(root);
    const dir=root.querySelector(".cf-dir"),chips=root.querySelector(".cf-chips"),lab=root.querySelector(".cf-label"),note=root.querySelector(".cf-note");
    const paint=()=>{
      dir.innerHTML=`<b>${esc(trunc(a.title,44))}</b><br><span style="color:var(--accent)">↓ ${esc(label)}</span><br><b>${esc(trunc(b.title,44))}</b>`;
      chips.innerHTML=labs.map(l=>`<button class="fchip ${l===label?'on':''}" data-l="${l}">${l}</button>`).join("");
      chips.querySelectorAll("[data-l]").forEach(c=>c.onclick=()=>{label=c.dataset.l;lab.value="";paint();});
    };
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const ok=()=>done({from:a.id,to:b.id,label:(lab.value.trim()||label),note:note.value.trim()});
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}else if(e.key==="Enter"&&(document.activeElement===note||document.activeElement===lab)){e.preventDefault();ok();}};
    document.addEventListener("keydown",key,true);
    lab.oninput=()=>{const v=lab.value.trim();label=v||"related";dir.querySelector("span").textContent="↓ "+label;chips.querySelectorAll(".fchip").forEach(c=>c.classList.toggle("on",!v&&c.dataset.l==="related"));};
    root.querySelector(".cf-swap").onclick=()=>{[a,b]=[b,a];paint();};
    root.querySelector(".cf-back").onclick=()=>done("back");
    root.querySelector(".askok").onclick=ok;root.querySelector(".askcancel").onclick=()=>done(null);root.querySelector(".askscrim").onclick=()=>done(null);
    paint();note.focus();
  });
}
async function connectFlow(fromId){
  ITEMS=await api.list();
  const from=ITEMS.find(i=>i.id===fromId);if(!from)return;
  const inChain=DOMAIN==="breakdown"&&!!CHAIN_ID;
  for(;;){
    const t=await browse({title:`Connect “${trunc(from.title,36)}” to…`,exclude:fromId,canvas:inChain});
    if(!t)return;
    if(t.canvas){CONNECT_FROM=fromId;CONNECT_TO=null;CONNECT_EXT=null;paintChain();return;}
    const f=await connectForm(from,t);
    if(f==="back")continue;
    if(!f)return;
    await fetch("/api/block_links",{method:"POST",body:JSON.stringify({from_id:f.from,to_id:f.to,label:f.label,note:f.note})});
    toast("Connected: "+trunc(from.title,24)+" · "+f.label+" · "+trunc(t.title,24));
    ITEMS=await api.list();
    if(inChain)renderChain();else if(document.getElementById("drawer").classList.contains("open"))openDrawer(fromId);
    return;
  }
}

refreshWs();

switchDomain("today");
"""
