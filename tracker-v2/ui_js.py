"""Client-side JavaScript for the tracker page. Exported as a single JS string."""

JS = r"""
let DLM=[], DOMAIN="work", ITEMS=[], LABELS=[], REQUESTERS=[], STATS=null, CUR=null;
let FILTERS=new Set(), WT_INC=new Set(), WT_EX=new Set(), REQ_FILTER="all", SEARCH="";
let VIEW={work:"board",learning:"sessions",people:"people",ideas:"list"};
let TREE_CLOSED=new Set(), RES_TREE_OPEN=false, RESFILTER="all";
let PLAN_DATE=isoToday();
let TL_RANGE="week", TL_TYPE="all", TL_REQ="all", TL_FEED=[];
let BAU_GROUP="all", CUR_BAU=null, BAU_NOW=[], BAU_GRP="all", BAU_INBOX_OPEN=false;
let BM=[], BM_KIND="all", BM_LABEL="all", BM_Q="";
let WS_FILTER="all";
let BD_WS_INC=new Set(),BD_WS_EX=new Set(),BD_PR_INC=new Set(),BD_PR_EX=new Set(),BD_KIND_INC=new Set(),BD_KIND_EX=new Set(),BD_CHAINS=[],BD_ROUT=[];
let LAB_EX=new Set(),WS_INC=new Set(),WS_EX=new Set(),REQ_INC=new Set(),REQ_EX=new Set(),MS_OPEN="",MS_Q="";
const WORK_TYPES=[["meeting","Meeting"],["bau","BAU"],["adhoc","Adhoc"],["project","Mini project"],["initiative","New initiative"],["automation","Automation"],["extra","Out of scope"]];

const WORK_COLS=[["inbox","Inbox"],["backlog","Backlog"],["todo","To do"],["doing","Doing"],["waiting","Waiting"]];
const LEARN_STATUS=[["learning","Learning"],["revisit","Revisit"],["done","Done"],["backlog","Backlog"]];
const WTLABEL={meeting:"Meeting",bau:"BAU",adhoc:"Adhoc",initiative:"New initiative",automation:"Automation",extra:"Out of scope",project:"Mini project",question:"Question",improvement:"Improvement"};
const WT_OPTS=[["","—"],["meeting","Meeting"],["bau","BAU"],["adhoc","Adhoc"],["project","Mini project"],["initiative","New initiative"],["automation","Automation"],["extra","Out of scope"]];
const IDEA_KINDS=[["question","Question"],["improvement","Improvement"],["automation","Automation"]];
const DATA_DOMAINS=["work","learning","people","ideas"];
const STALE_DAYS=5;

const api={
  list:()=>fetch(`/api/items?domain=${apiDom()}`).then(r=>r.json()),
  labels:()=>fetch(`/api/labels?domain=${apiDom()}`).then(r=>r.json()),
  requesters:()=>fetch("/api/requesters").then(r=>r.json()),
  stats:()=>fetch("/api/stats").then(r=>r.json()),
  create:(b)=>fetch("/api/items",{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  update:(id,b)=>fetch(`/api/items/${id}`,{method:"PUT",body:JSON.stringify(b)}).then(r=>r.json()).then(r=>(r&&r.chain_complete)?offerChainDone(r):r),
  del:(id)=>fetch(`/api/items/${id}`,{method:"DELETE"}).then(r=>r.json()),
  dup:(id)=>fetch(`/api/items/${id}/duplicate`,{method:"POST"}).then(r=>r.json()),
  promote:(id)=>fetch(`/api/items/${id}/promote`,{method:"POST"}).then(r=>r.json()),
  start:(id)=>fetch(`/api/items/${id}/start`,{method:"POST"}).then(r=>r.json()),
  stop:(id)=>fetch(`/api/items/${id}/stop`,{method:"POST"}).then(r=>r.json()),
  entries:(id)=>fetch(`/api/items/${id}/entries`).then(r=>r.json()),
  addEntry:(id,b)=>fetch(`/api/items/${id}/entries`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  editEntry:(eid,body)=>fetch(`/api/entries/${eid}`,{method:"PUT",body:JSON.stringify({body})}).then(r=>r.json()),
  delEntry:(eid)=>fetch(`/api/entries/${eid}`,{method:"DELETE"}).then(r=>r.json()),
  links:(id)=>fetch(`/api/items/${id}/links`).then(r=>r.json()),
  addLink:(id,b)=>fetch(`/api/items/${id}/links`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  delLink:(lid)=>fetch(`/api/links/${lid}`,{method:"DELETE"}).then(r=>r.json()),
  open:(value)=>fetch("/api/open",{method:"POST",body:JSON.stringify({value})}).then(r=>r.json()),
  resources:()=>fetch(`/api/resources?domain=${apiDom()}`).then(r=>r.json()),
  connsList:(id)=>fetch(`/api/connections/${id}`).then(r=>r.json()),
  connAdd:(b)=>fetch("/api/connections",{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  connUpd:(cid,label)=>fetch(`/api/connections/${cid}`,{method:"PUT",body:JSON.stringify({label})}).then(r=>r.json()),
  connDel:(cid)=>fetch(`/api/connections/${cid}`,{method:"DELETE"}).then(r=>r.json()),
  searchItems:(q)=>fetch("/api/search_items?q="+encodeURIComponent(q||"")).then(r=>r.json()),
  agenda:(date)=>fetch("/api/agenda?date="+encodeURIComponent(date)).then(r=>r.json()),
  bauList:()=>fetch("/api/bau").then(r=>r.json()),
  bauAdd:(b)=>fetch("/api/bau",{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  bauTick:(id)=>fetch(`/api/bau/${id}/tick`,{method:"POST",body:JSON.stringify({})}).then(r=>r.json()),
  bauPlan:(id,date)=>fetch(`/api/bau/${id}/plan`,{method:"POST",body:JSON.stringify({date})}).then(r=>r.json()),
  bauDel:(id)=>fetch(`/api/bau/${id}`,{method:"DELETE"}).then(r=>r.json()),
  bauGet:(id)=>fetch(`/api/bau/${id}`).then(r=>r.json()),
  bauUpd:(id,b)=>fetch(`/api/bau/${id}`,{method:"PUT",body:JSON.stringify(b)}).then(r=>r.json()),
  bauEntries:(id)=>fetch(`/api/bau/${id}/entries`).then(r=>r.json()),
  bauAddEntry:(id,b)=>fetch(`/api/bau/${id}/entries`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  bauEditEntry:(eid,body)=>fetch(`/api/bau_entries/${eid}`,{method:"PUT",body:JSON.stringify({body})}).then(r=>r.json()),
  bauDelEntry:(eid)=>fetch(`/api/bau_entries/${eid}`,{method:"DELETE"}).then(r=>r.json()),
  bauLinks:(id)=>fetch(`/api/bau/${id}/links`).then(r=>r.json()),
  bauAddLink:(id,b)=>fetch(`/api/bau/${id}/links`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  bauDelLink:(lid)=>fetch(`/api/bau_links/${lid}`,{method:"DELETE"}).then(r=>r.json()),
  timeline:(rng,type,req)=>fetch(`/api/timeline?range=${rng}&type=${encodeURIComponent(type)}&requester=${encodeURIComponent(req)}`).then(r=>r.json()),
  bmList:()=>fetch("/api/bookmarks").then(r=>r.json()),
  bmAdd:(b)=>fetch("/api/bookmarks",{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  bmUpd:(id,b)=>fetch(`/api/bookmarks/${id}`,{method:"PUT",body:JSON.stringify(b)}).then(r=>r.json()),
  bmDel:(id)=>fetch(`/api/bookmarks/${id}`,{method:"DELETE"}).then(r=>r.json()),
  push:(id,b)=>fetch(`/api/items/${id}/push`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
};

// ---------- utils
function esc(s){return (s||"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]))}
function liveSecs(it){let s=it.seconds_spent||0;if(it.timer_running&&it.timer_started_at)s+=Math.max(0,Math.floor(Date.now()/1000-it.timer_started_at));return s;}
function fmt(sec){const h=Math.floor(sec/3600),m=Math.floor(sec%3600/60),s=sec%60;return (h?h+":":"")+String(m).padStart(h?2:1,"0")+":"+String(s).padStart(2,"0");}
function when(ep){const d=new Date(ep*1000);return d.toLocaleDateString([],{month:"short",day:"numeric"})+" "+d.toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"});}
function timeStr(ep){return new Date(ep*1000).toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"});}
function dayKey(ep){const d=new Date(ep*1000);return d.toLocaleDateString([],{weekday:"long",month:"short",day:"numeric"});}
function idleDays(it){return Math.floor((Date.now()/1000-(it.updated_at||it.created_at||0))/86400);}
function relDue(due){if(!due)return"";const t=new Date();t.setHours(0,0,0,0);const d=new Date(due+"T00:00:00");const days=Math.round((d-t)/86400000);if(days<0)return`overdue ${-days}d`;if(days===0)return"due today";if(days===1)return"due tomorrow";return`in ${days}d`;}
function download(name,text,mime){const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:mime||"text/plain"}));a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),1500);}
// --- date helpers: all YYYY-MM-DD math done in a single (UTC) frame so no
// timezone ever shifts a day. isoToday() reflects the user's LOCAL calendar day.
function isoToday(){const d=new Date();return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,"0")}-${String(d.getDate()).padStart(2,"0")}`;}
function isoShift(iso,n){const p=(iso||isoToday()).split("-").map(Number);const d=new Date(Date.UTC(p[0],p[1]-1,p[2]));d.setUTCDate(d.getUTCDate()+n);return `${d.getUTCFullYear()}-${String(d.getUTCMonth()+1).padStart(2,"0")}-${String(d.getUTCDate()).padStart(2,"0")}`;}
function isoLabel(iso){const p=(iso||isoToday()).split("-").map(Number);const d=new Date(Date.UTC(p[0],p[1]-1,p[2]));return d.toLocaleDateString([],{weekday:"long",month:"short",day:"numeric",timeZone:"UTC"});}

// ---------- load / switch
async function load(){
  if(DOMAIN==="bau")return renderBau();
  if(DOMAIN==="today")return renderPlanner();
  if(DOMAIN==="timeline")return renderTimeline();
  if(DOMAIN==="daylog")return renderDaylog();
  if(DOMAIN==="resources")return renderResourcesTab();
  if(DOMAIN==="questions")return renderQuestions();
  if(DOMAIN==="breakdown")return renderBreakdown();
  const ps=[api.list(),api.labels()];
  if(DOMAIN==="work"){ps.push(api.requesters());ps.push(api.stats());ps.push(api.bauList());}
  const res=await Promise.all(ps);
  if(DOMAIN==="people")DLM=await fetch("/api/dl_members").then(r=>r.json());
  ITEMS=res[0];LABELS=res[1];REQUESTERS=DOMAIN==="work"?res[2]:[];STATS=DOMAIN==="work"?res[3]:null;BAU_NOW=DOMAIN==="work"?res[4]:[];
  document.getElementById("labelsugg").innerHTML=LABELS.map(l=>`<option value="${esc(l)}">`).join("");
  document.getElementById("reqsugg").innerHTML=REQUESTERS.map(r=>`<option value="${esc(r)}">`).join("");
  render();
}
function switchDomain(d){
  FROM_TODAY=null;DOMAIN=d;FILTERS.clear();WT_INC.clear();WT_EX.clear();LAB_EX.clear();WS_INC.clear();WS_EX.clear();REQ_INC.clear();REQ_EX.clear();MS_OPEN="";REQ_FILTER="all";BAU_GRP="all";WS_FILTER="all";SEARCH="";
  const s=document.getElementById("search");if(s)s.value="";
  document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.domain===d));
  const showCap=DATA_DOMAINS.includes(d);
  document.getElementById("capbar").style.display=showCap?"":"none";
  const capwt=document.getElementById("capwt");
  if(d==="work"){capwt.style.display="";capwt.innerHTML=`<option value="">type…</option>`+WT_OPTS.filter(o=>o[0]).map(([k,l])=>`<option value="${k}">${l}</option>`).join("");}
  else if(d==="ideas"){capwt.style.display="";capwt.innerHTML=`<option value="">kind…</option>`+IDEA_KINDS.map(([k,l])=>`<option value="${k}">${l}</option>`).join("");}
  else capwt.style.display="none";
  const ph={work:"Capture a task — type and hit Enter. Set the type on the left.",learning:"Log something you learned — title, then Enter.",people:"Add a person — name, then Enter.",ideas:"Capture a question or an improvement — set the kind on the left, then Enter."};
  const cap=document.getElementById("cap");if(cap)cap.placeholder=ph[d]||"";
  updateNag();
  load();
}
async function quickAdd(){
  const inp=document.getElementById("cap"),v=inp.value.trim();if(!v)return;inp.value="";
  const b={domain:DOMAIN,title:v};
  if(DOMAIN==="work"||DOMAIN==="ideas")b.work_type=document.getElementById("capwt").value;
  await api.create(b);load();
}

// ---------- render dispatch (data domains only)
function render(){
  renderFilters();
  const v=document.getElementById("view"),view=VIEW[DOMAIN];
  if(view==="resolved"){v.innerHTML=viewSwitch()+renderResolved();return;}
  if(view==="resources"){v.innerHTML=viewSwitch()+`<div id="resview" class="panel">Loading…</div>`;fillResources();return;}
  if(view==="tree"){v.innerHTML=viewSwitch()+renderTree();return;}
  if(DOMAIN==="people"){v.innerHTML=viewSwitch()+renderPeople();return;}
  if(DOMAIN==="work"){v.innerHTML=viewSwitch()+renderWorkBoard();return;}
  if(DOMAIN==="ideas"){v.innerHTML=viewSwitch()+renderIdeas();return;}
  v.innerHTML=viewSwitch()+renderLearning();
}
function viewSwitch(){
  const opts=DOMAIN==="work"?[["board","Board"],["tree","Tree"],["resolved","Resolved"],["resources","Resources"]]
    :DOMAIN==="people"?[["people","People"],["tree","Org tree"],["resources","Links"]]
    :DOMAIN==="ideas"?[["list","Ideas"],["tree","Tree"],["resolved","Answered"],["resources","Resources"]]
    :[["sessions","Sessions"],["tree","Tree"],["resolved","Resolved"],["resources","Resources"]];
  const cur=VIEW[DOMAIN];
  return `<div class="vswitch">`+opts.map(([k,l])=>`<button class="vbtn ${k===cur?'on':''}" onclick="setView('${k}')">${l}</button>`).join("")+`</div>`;
}
function setView(v){VIEW[DOMAIN]=v;render();}

// ---------- filters
function renderFilters(){
  const fb=document.getElementById("filterbar");
  if(DOMAIN==="breakdown"){if(CHAIN_ID){fb.innerHTML="";return;}fb.innerHTML=bdBar();if(MS_OPEN){const s=fb.querySelector(".mssearch");if(s&&document.activeElement!==s){s.focus();s.setSelectionRange(s.value.length,s.value.length);}}return;}
  if(VIEW[DOMAIN]==="resources"||!(DOMAIN==="work"||DOMAIN==="ideas"||LABELS.length)){fb.innerHTML="";return;}
  let h="";
  if(DOMAIN==="work")h+=msBox("type","Type")+msBox("ws","Workstream")+msBox("who","Who");
  if(DOMAIN==="ideas")h+=msBox("type","Kind");
  if(LABELS.length)h+=msBox("lab","Labels");
  if(filtersActive())h+=` <button class="fchip" onclick="clearFilters()">clear all</button>`;
  fb.innerHTML=h;
  if(MS_OPEN){const s=fb.querySelector(".mssearch");if(s&&document.activeElement!==s){s.focus();s.setSelectionRange(s.value.length,s.value.length);}}
}
function filtersActive(){return FILTERS.size||LAB_EX.size||wtActive()||WS_INC.size||WS_EX.size||REQ_INC.size||REQ_EX.size;}
// ---- include / exclude dropdowns
function msSets(k){return {bws:[BD_WS_INC,BD_WS_EX],bproj:[BD_PR_INC,BD_PR_EX],bkind:[BD_KIND_INC,BD_KIND_EX],type:[WT_INC,WT_EX],lab:[FILTERS,LAB_EX],ws:[WS_INC,WS_EX],who:[REQ_INC,REQ_EX]}[k];}
function refreshView(){if(DOMAIN==="breakdown")renderBreakdown();else render();}
function msOptions(k){
  if(k==="bws"||k==="bproj"||k==="bkind")return bdOptions(k);
  const top=ITEMS.filter(i=>!i.parent_id),m={};
  const bump=v=>{m[v]=(m[v]||0)+1;};
  if(k==="type"){top.forEach(i=>bump(i.work_type||""));return (DOMAIN==="ideas"?IDEA_KINDS:WORK_TYPES).map(([v,l])=>({v,l,n:m[v]||0}));}
  if(k==="lab"){top.forEach(i=>(i.labels||[]).forEach(bump));return LABELS.map(l=>({v:l,l,n:m[l]||0}));}
  if(k==="who"){top.forEach(i=>bump(i.requester||""));return REQUESTERS.map(r=>({v:r,l:r,n:m[r]||0}));}
  top.forEach(i=>bump(i.workstream||""));
  const o=Object.keys(m).filter(Boolean).sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1).map(v=>({v,l:v,n:m[v]}));
  if(m[""])o.push({v:"",l:"(none)",n:m[""]});return o;
}
function msSummary(k){
  const [inc,ex]=msSets(k),opts=msOptions(k),name=v=>(opts.find(o=>o.v===v)||{l:v}).l;
  const p=[];
  if(inc.size)p.push(inc.size<=2?[...inc].map(name).join(", "):inc.size+" selected");
  if(ex.size)p.push((ex.size<=2?"not "+[...ex].map(name).join(", "):ex.size+" excluded"));
  return p.length?p.join(" · "):"All";
}
function msBox(k,label){
  const [inc,ex]=msSets(k),on=inc.size||ex.size;
  return `<span class="ms"><span class="lbl">${label}</span><button class="msbtn ${on?'on':''}" onclick="msToggle('${k}')">${esc(msSummary(k))} <span class="car">▾</span></button>`+
    (MS_OPEN===k?`<div class="mspop"><input class="mssearch" placeholder="Search…" value="${esc(MS_Q)}" oninput="msSearch(this.value)"><div class="mslist">${msList(k)}</div>`+
    `<div class="msfoot"><span>Click to include · “exclude” to leave out</span><span><a onclick="msClear('${k}')">Clear</a> <a class="done" onclick="msToggle('')">Done</a></span></div></div>`:"")+`</span>`;
}
function msList(k){
  const [inc,ex]=msSets(k),q=MS_Q.toLowerCase();
  const rows=msOptions(k).filter(o=>!q||o.l.toLowerCase().includes(q));
  if(!rows.length)return `<div class="msnone">Nothing matches.</div>`;
  return rows.map(o=>{const e=encodeURIComponent(o.v),st=inc.has(o.v)?"inc":ex.has(o.v)?"exc":"";
    return `<div class="msrow ${st}" onclick="msInc('${k}','${e}')"><span class="msbox">${st==="inc"?"✓":st==="exc"?"✕":""}</span><span class="msl">${esc(o.l)}</span><span class="msn">${o.n}</span>`+
      `<button class="msx" title="Exclude this" onclick="event.stopPropagation();msEx('${k}','${e}')">${st==="exc"?"excluded":"exclude"}</button></div>`;}).join("");
}
function msToggle(k){MS_OPEN=(MS_OPEN===k?"":k);MS_Q="";renderFilters();}
function msSearch(v){MS_Q=v;const l=document.querySelector(".mslist");if(l)l.innerHTML=msList(MS_OPEN);}
function msInc(k,enc){const v=decodeURIComponent(enc),[inc,ex]=msSets(k);ex.delete(v);inc.has(v)?inc.delete(v):inc.add(v);refreshView();}
function msEx(k,enc){const v=decodeURIComponent(enc),[inc,ex]=msSets(k);inc.delete(v);ex.has(v)?ex.delete(v):ex.add(v);refreshView();}
function msClear(k){const [inc,ex]=msSets(k);inc.clear();ex.clear();refreshView();}
document.addEventListener("mousedown",e=>{if(MS_OPEN&&!e.target.closest(".ms")){MS_OPEN="";renderFilters();}});
document.addEventListener("keydown",e=>{if(e.key==="Escape"&&MS_OPEN){MS_OPEN="";renderFilters();}});
function wtActive(){return WT_INC.size>0||WT_EX.size>0;}
function wtAll(){WT_INC.clear();WT_EX.clear();render();}
function wtCycle(k){if(WT_INC.has(k)){WT_INC.delete(k);WT_EX.add(k);}else if(WT_EX.has(k)){WT_EX.delete(k);}else{WT_INC.add(k);}render();}
function setReq(v){REQ_FILTER=v;render();}
function setBauGrp(v){BAU_GRP=v;render();}
function toggleFilter(enc){const l=decodeURIComponent(enc);FILTERS.has(l)?FILTERS.delete(l):FILTERS.add(l);render();}
function clearFilters(){FILTERS.clear();LAB_EX.clear();WT_INC.clear();WT_EX.clear();WS_INC.clear();WS_EX.clear();REQ_INC.clear();REQ_EX.clear();REQ_FILTER="all";BAU_GRP="all";WS_FILTER="all";MS_OPEN="";[BD_WS_INC,BD_WS_EX,BD_PR_INC,BD_PR_EX,BD_KIND_INC,BD_KIND_EX].forEach(s=>s.clear());refreshView();}
function setWs(v){WS_FILTER=v;render();}
function passFilter(it){const labs=it.labels||[];for(const f of LAB_EX)if(labs.includes(f))return false;if(FILTERS.size===0)return true;for(const f of FILTERS)if(labs.includes(f))return true;return false;}
function passWt(it){if(DOMAIN!=="work"&&DOMAIN!=="ideas")return true;const t=it.work_type||"";if(WT_INC.size&&!WT_INC.has(t))return false;if(WT_EX.has(t))return false;return true;}
function passReq(it){if(DOMAIN!=="work")return true;const r=it.requester||"";return !REQ_EX.has(r)&&(!REQ_INC.size||REQ_INC.has(r));}
function matchSearch(it){if(!SEARCH)return true;const q=SEARCH.toLowerCase();const hay=[it.title,(it.labels||[]).join(" "),it.requester,it.source,it.notes,it.topic,it.subtopic,it.takeaway,it.log_blob].filter(Boolean).join(" ").toLowerCase();return hay.includes(q);}
function passWs(it){if(DOMAIN!=="work")return true;const w=it.workstream||"";return !WS_EX.has(w)&&(!WS_INC.size||WS_INC.has(w));}
// subtasks live under their parent (Breakdown / Today), not as separate cards on the board
function visible(it){return !it.parent_id&&!it.rec_id&&passFilter(it)&&passWt(it)&&passReq(it)&&passWs(it)&&matchSearch(it);}
function onSearch(v){SEARCH=v.trim();if(DATA_DOMAINS.includes(DOMAIN))render();}

// ---------- work board
function statsStrip(){
  if(!STATS)return "";
  const s=STATS;
  return `<div class="stats">
    <div class="stat good"><div class="n">${s.done_week}</div><div class="l">done this week</div></div>
    <div class="stat"><div class="n">${s.open_work}</div><div class="l">open work items</div></div>
    <div class="stat ${s.overdue?'warn':''}"><div class="n">${s.overdue}</div><div class="l">overdue</div></div>
    <div class="stat"><div class="n">${s.bau_done}/${s.bau_total}</div><div class="l">BAU done this period</div></div>
  </div>`;
}
function renderWorkBoard(){
  return statsStrip()+attentionStrip()+`<div class="board">`+WORK_COLS.map(([key,label])=>{
    const items=ITEMS.filter(i=>i.status===key&&visible(i));
    const inner=items.map(card).join("");
    return `<div class="col" ondragover="event.preventDefault();this.classList.add('dragover')" ondragleave="this.classList.remove('dragover')" ondrop="dropCard(event,'${key}')"><h3>${label}<span class="count">${items.length}</span></h3>`+
      (inner||`<div class="empty">—</div>`)+`</div>`;
  }).join("")+`</div>`;
}
function toggleBauInbox(){BAU_INBOX_OPEN=!BAU_INBOX_OPEN;render();}
function bauInboxSection(){
  const n=bauVisible().length;
  if(!n)return "";
  const soon=bauVisible().filter(t=>t.ending_soon).length;
  return `<div class="bau-inbox">
    <div class="bau-inbox-h" onclick="toggleBauInbox()"><span class="tcaret">${BAU_INBOX_OPEN?"▾":"▸"}</span> BAU this period <span class="count">${n} left${soon?` · ${soon} ending soon`:""}</span></div>
    ${BAU_INBOX_OPEN?bauInboxCards():""}
  </div>`;
}
// BAU flows into the Inbox column (no duplicate items). Pending current-period
// tasks show as compact cards and drop off as you tick them.
function bauVisible(){
  if(WT_INC.size&&!WT_INC.has("bau"))return [];
  if(WT_EX.has("bau"))return [];
  return (BAU_NOW||[]).filter(t=>!t.done&&bauMatch(t));
}
function bauMatch(t){
  if(BAU_GRP!=="all"&&(t.bau_group||"(ungrouped)")!==BAU_GRP)return false;
  if(LAB_EX.size&&(t.labels||[]).some(x=>LAB_EX.has(x)))return false;
  if(FILTERS.size){const labs=t.labels||[];let ok=false;for(const f of FILTERS)if(labs.includes(f)){ok=true;break;}if(!ok)return false;}
  if(SEARCH){const q=SEARCH.toLowerCase();const hay=[t.title,t.bau_group,(t.labels||[]).join(" "),t.cadence].filter(Boolean).join(" ").toLowerCase();if(!hay.includes(q))return false;}
  return true;
}
function bauInboxCards(){return bauVisible().map(bauCard).join("");}
function bauCard(t){
  const soon=t.ending_soon?`<span class="pill due over">ends in ${t.days_left}d</span>`:"";
  const planned=t.plan_date?`<span class="pill" style="color:var(--cyan);border:1px solid var(--line)">▶ ${esc(t.plan_date)}</span>`:"";
  return `<div class="card bau-card${t.ending_soon?' soon':''}" onclick="openBauDrawer(${t.id})">
    <div class="bau-line">
      <div class="bau-check" onclick="event.stopPropagation();bauTickWork(${t.id})" title="Mark done for this period">✓</div>
      <div style="flex:1;min-width:0"><div class="title">${esc(t.title)||"untitled"}</div><div class="cad">${esc(t.cadence)} · ${esc(t.period_label)}${t.bau_group?" · "+esc(t.bau_group):""}</div></div>
      <span class="pill wt-bau">BAU</span>
    </div>
    ${(soon||planned)?`<div class="meta" style="margin-top:8px">${soon}${planned}</div>`:""}
  </div>`;
}
function attentionStrip(){
  const tISO=isoToday();
  const soon=isoShift(tISO,3);
  const flagged=ITEMS.filter(it=>it.status!=='done'&&it.due&&it.due<=soon&&visible(it)).sort((a,b)=>a.due<b.due?-1:1);
  const bauSoon=bauVisible().filter(t=>t.ending_soon);
  if(!flagged.length&&!bauSoon.length)return "";
  const chips=flagged.map(it=>{const over=it.due<tISO;return `<div class="ac ${over?'over':''}" onclick="openDrawer(${it.id})"><span class="d">${over?'overdue':'due'} ${esc(it.due)}</span>${it.priority?`<span class="pill ${it.priority.toLowerCase()}">${esc(it.priority)}</span>`:''}<span>${esc(it.title)||'untitled'}</span></div>`;}).join("");
  const bchips=bauSoon.length>3?`<div class="ac" onclick="switchDomain('today')"><span class="d">⏳ BAU</span><span>${bauSoon.length} recurring tasks end soon — open Today</span></div>`:bauSoon.map(t=>`<div class="ac over" onclick="openBauDrawer(${t.id})"><span class="d">⏳ ${t.days_left}d left</span><span class="pill wt-bau">BAU</span><span>${esc(t.title)||'untitled'}</span></div>`).join("");
  const n=flagged.length+(bauSoon.length>3?1:bauSoon.length);
  return `<div class="attn"><h3>Needs attention <span class="count">${n}</span></h3><div class="chips">${chips}${bchips}</div></div>`;
}
function card(it){
  const run=it.timer_running?" run":"";
  const today=isoToday();
  const wt=it.work_type?`<span class="pill wt-${it.work_type}">${WTLABEL[it.work_type]||it.work_type}</span>`:"";
  const due=it.due?`<span class="pill due ${it.due<today&&it.status!=='done'?'over':''}">${esc(it.due)}</span>`:"";
  const mtg=(it.work_type==="meeting"&&it.meet_date)?`<span class="pill wt-meeting">📅 ${esc(fmtMeet(it.meet_date))}</span>`:"";
  const pr=it.priority?`<span class="pill ${it.priority.toLowerCase()}">${esc(it.priority)}</span>`:"";
  const who=it.requester?`<span class="pill who">${esc(it.requester)}</span>`:"";
  const src=it.source?`<span class="pill src">${esc(it.source)}</span>`:"";
  const labs=(it.labels||[]).map(l=>`<span class="pill lab" onclick="event.stopPropagation();addFilterLabel('${encodeURIComponent(l)}')">${esc(l)}</span>`).join("");
  const idle=idleDays(it);
  const stalep=(it.status!=='done'&&it.status!=='backlog'&&idle>=STALE_DAYS)?`<span class="pill stale">idle ${idle}d</span>`:"";
  const boss=it.boss?`<span class="pill boss">⚑ manager</span>`:"";
  const ws=it.workstream?`<span class="pill ws">${esc(it.workstream)}</span>`:"";
  const prog=it.sub_total?`<span class="pill src stepbadge" onclick="event.stopPropagation();goChain(${it.id})" title="Open the chain">⛓ ${it.sub_done}/${it.sub_total} steps</span>`:"";
  const wt2=(it.status==='waiting')?`<span class="pill stale" title="Waiting on">⏳ ${esc(it.waiting_on||"waiting")}${it.chase_date?" · chase "+esc(it.chase_date):""}</span>`:"";
  const pln=(it.plan_date&&it.status!=='done'&&it.work_type!=='project')?`<span class="pill ${it.plan_date<today?'due over':'wt-bau'}">${it.plan_date===today?'today':it.plan_date<today?'carried':'plan '+esc(it.plan_date)}${it.plan_time?' '+esc(it.plan_time):''}</span>`:"";
  const rep=it.repeat_days?`<span class="pill wt-bau" title="Repeats; finishing it plans the next cycle">↻ ${repLabel(it.repeat_days)}</span>`:"";
  const slips=it.slip_count?`<span class="pill stale">pushed ${it.slip_count}×</span>`:"";
  const hints=[];
  if(it.entry_count)hints.push(`<span class="hint">${it.entry_count} log</span>`);
  if(it.link_count)hints.push(`<span class="hint">${it.link_count} link</span>`);
  const opts=WORK_COLS.map(([k,l])=>`<option value="${k}" ${k===it.status?"selected":""}>${l}</option>`).join("");
  return `<div class="card${run}" data-id="${it.id}" draggable="true" ondragstart="dragCard(event,${it.id})" onclick="openDrawer(${it.id})">
    <div class="title">${esc(it.title)||"<i>untitled</i>"}</div>
    ${(boss||ws||wt||mtg||rep||pr||who||src||due||labs||stalep||prog||pln||slips||wt2)?`<div class="meta">${boss}${ws}${wt}${mtg}${rep}${pr}${who}${src}${due}${pln}${prog}${wt2}${slips}${stalep}${labs}</div>`:""}
    ${hints.length?`<div class="meta">${hints.join("")}</div>`:""}
    <div class="timer"><span class="dot"></span><span class="t ${liveSecs(it)?'':'idle'}" data-timer="${it.id}">${fmt(liveSecs(it))}</span>
      <button class="tbtn" onclick="event.stopPropagation();toggleTimer(${it.id})">${it.timer_running?"Stop":"Start"}</button></div>
    <div class="move"><select onclick="event.stopPropagation()" onchange="setStatus(${it.id},this.value)">${opts}</select>
      <button class="btn ghost sm" onclick="event.stopPropagation();toToday(${it.id})">${it.plan_date===today?"▶ today ✓":"▶ Today"}</button>
      ${it.sub_total?"":`<button class="btn ghost sm" onclick="event.stopPropagation();breakDown(${it.id})" title="Break this down into steps (a chain)">⛓ Steps</button>`}
      <button class="btn ghost sm" onclick="event.stopPropagation();markDone(${it.id})">✓ Done</button></div>
  </div>`;
}
function dragCard(e,id){e.dataTransfer.setData("text/plain",id);e.dataTransfer.effectAllowed="move";}
function dropCard(e,status){e.preventDefault();document.querySelectorAll(".col").forEach(c=>c.classList.remove("dragover"));const id=+e.dataTransfer.getData("text/plain");if(id)setStatus(id,status);}

// ---------- resolved / tree / resources / learning / people
function reopenStatus(){return DOMAIN==="work"?"todo":DOMAIN==="people"?"contact":DOMAIN==="ideas"?"open":"learning";}
function renderResolved(){
  const done=ITEMS.filter(it=>it.status==="done"&&visible(it)).sort((a,b)=>(b.updated_at||0)-(a.updated_at||0));
  if(!done.length)return `<div class="panel"><h2>Resolved</h2><div class="empty">Nothing resolved yet.</div></div>`;
  return `<div class="panel"><h2>Resolved <span style="color:var(--faint);font-family:var(--mono)">${done.length}</span></h2>`+done.map(it=>`
    <div class="sess"><div class="top"><b onclick="openDrawer(${it.id})" style="cursor:pointer;font-weight:500">${esc(it.title)||"untitled"}</b>
      ${it.work_type?`<span class="pill wt-${it.work_type}">${WTLABEL[it.work_type]||it.work_type}</span>`:""}</div>
    <div class="row2"><span style="color:var(--faint);font-size:12px;font-family:var(--mono)">resolved ${when(it.updated_at)}</span>
      <button class="btn sm" style="margin-left:auto" onclick="reopenItem(${it.id})">↺ Reopen</button>
      <button class="btn ghost sm" onclick="openDrawer(${it.id})">Open</button></div></div>`).join("")+`</div>`;
}
function renderTree(){
  const root={children:{},items:[]},none=[],done=[];
  ITEMS.filter(visible).forEach(it=>{
    if(it.status==="done"){done.push(it);return;}
    const labs=it.labels||[];if(!labs.length){none.push(it);return;}
    labs.forEach(l=>{const parts=l.split("/").map(s=>s.trim()).filter(Boolean);let node=root;parts.forEach(p=>{node.children[p]=node.children[p]||{children:{},items:[]};node=node.children[p];});node.items.push(it);});
  });
  const top=Object.keys(root.children);
  if(!top.length&&!none.length&&!done.length)return `<div class="tree"><div class="troot">~/tracker/${esc(DOMAIN)}</div><div class="empty" style="padding:6px 2px">No items yet — add some, then tag them. A label like "Windows Server/Patching" nests into subfolders.</div></div>`;
  let h=`<div class="tree"><div class="troot">~/tracker/${esc(DOMAIN)}</div>`;
  top.sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1).forEach(n=>h+=treeNode(n,root.children[n],0,n));
  if(none.length){const open=!TREE_CLOSED.has("(unlabeled)");h+=`<div class="trow" onclick="toggleFolder('${encodeURIComponent("(unlabeled)")}')"><span class="tcaret">${open?"▾":"▸"}</span><span class="tname">(unlabeled)/</span><span class="tcount">${none.length}</span></div>`;if(open)none.forEach(it=>h+=treeFile(it,1));}
  if(done.length){h+=`<div class="trow" onclick="toggleResolvedFolder()" style="margin-top:6px"><span class="tcaret">${RES_TREE_OPEN?"▾":"▸"}</span><span class="tname" style="color:var(--done)">✓ resolved/</span><span class="tcount">${done.length}</span></div>`;if(RES_TREE_OPEN)done.sort((a,b)=>(b.updated_at||0)-(a.updated_at||0)).forEach(it=>h+=treeFile(it,1));}
  return h+`</div>`;
}
function toggleResolvedFolder(){RES_TREE_OPEN=!RES_TREE_OPEN;render();}
function treeCount(node){let n=node.items.length;for(const k in node.children)n+=treeCount(node.children[k]);return n;}
function treeNode(name,node,depth,path){
  const open=!TREE_CLOSED.has(path),pad=depth*18+6;
  let h=`<div class="trow" style="padding-left:${pad}px" onclick="toggleFolder('${encodeURIComponent(path)}')"><span class="tcaret">${open?"▾":"▸"}</span><span class="tname">${esc(name)}/</span><span class="tcount">${treeCount(node)}</span></div>`;
  if(open){Object.keys(node.children).sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1).forEach(cn=>h+=treeNode(cn,node.children[cn],depth+1,path+"/"+cn));node.items.forEach(it=>h+=treeFile(it,depth+1));}
  return h;
}
function treeFile(it,depth){
  const wt=it.work_type?`<span class="pill wt-${it.work_type}">${WTLABEL[it.work_type]||it.work_type}</span>`:"";
  const due=it.due?`<span class="pill due">${esc(relDue(it.due))}</span>`:"";
  return `<div class="trow" style="padding-left:${depth*18+6}px" onclick="event.stopPropagation();openDrawer(${it.id})"><span class="tfile">${esc(it.title)||"untitled"}</span>${wt}${due}<span class="tstatus">${esc(it.status)}</span></div>`;
}
function toggleFolder(enc){const f=decodeURIComponent(enc);TREE_CLOSED.has(f)?TREE_CLOSED.delete(f):TREE_CLOSED.add(f);render();}
function addFilterLabel(enc){const l=decodeURIComponent(enc);FILTERS.add(l);if(VIEW[DOMAIN]==="tree"||VIEW[DOMAIN]==="resources")VIEW[DOMAIN]=DOMAIN==="learning"?"sessions":DOMAIN==="people"?"people":DOMAIN==="ideas"?"list":"board";render();}
async function fillResources(){
  const list=await api.resources();const el=document.getElementById("resview");if(!el)return;
  const kinds=["all","web","obsidian","local"];
  const filtered=list.filter(r=>RESFILTER==="all"||r.kind===RESFILTER||(RESFILTER==="web"&&r.kind==="url"));
  const chips=kinds.map(k=>`<button class="fchip ${RESFILTER===k?'on':''}" onclick="setResFilter('${k}')">${k}</button>`).join(" ");
  const rows=filtered.length?filtered.map(r=>{const kind=r.kind==="local"?"file":r.kind==="obsidian"?"obsidian":"web";const name=r.note||r.label||r.value;return `<div class="linkrow"><span class="kind">${kind}</span><div style="flex:1;min-width:0"><span class="name" onclick="openLink('${r.kind}','${encodeURIComponent(r.value)}')">${esc(name)}</span>${(r.note||r.label)?`<div class="lsub">${esc(r.value)}</div>`:""}</div><span class="h" style="color:var(--faint);font-size:11px;cursor:pointer" onclick="openDrawer(${r.item_id})">${esc(r.item_title||'untitled')}</span><span class="x" onclick="delResLink(${r.id})">remove</span></div>`;}).join(""):`<div class="empty" style="padding:10px 2px">${list.length?"Nothing of this type.":"No links yet."}</div>`;
  el.innerHTML=`<h2 style="margin:0 0 12px">Resources</h2><div style="margin-bottom:12px;display:flex;gap:6px;flex-wrap:wrap">${chips}</div>${rows}`;
}
function setResFilter(k){RESFILTER=k;fillResources();}
async function delResLink(lid){await fetch(`/api/attachments/${lid}`,{method:"DELETE"});fillResources();}
function renderLearning(){
  const s=ITEMS,week=Date.now()/1000-7*86400,wk=s.filter(x=>(x.created_at||0)>=week);
  const wkSecs=wk.reduce((a,x)=>a+liveSecs(x),0);
  const byTopic={};s.forEach(x=>{const t=(x.topic||"Untagged").trim()||"Untagged";byTopic[t]=(byTopic[t]||0)+liveSecs(x);});
  const topics=Object.entries(byTopic).sort((a,b)=>b[1]-a[1]),max=Math.max(1,...topics.map(t=>t[1])),open=s.filter(x=>x.status==="learning");
  const goal=10;const pct=Math.min(100,Math.round(wkSecs/3600/goal*100));
  const dash=`<div class="panel"><h2>This week</h2>
    <div class="stat-row">
      <div class="stat"><div class="n">${wk.length}</div><div class="l">sessions</div></div>
      <div class="stat"><div class="n">${(wkSecs/3600).toFixed(1)}</div><div class="l">hours</div></div>
      <div class="stat"><div class="n">${open.length}</div><div class="l">open threads</div></div>
    </div>
    <div class="bar"><div class="lab"><b>Study goal (10h/wk)</b><span>${(wkSecs/3600).toFixed(1)} / ${goal}h</span></div><div class="track"><div class="fill" style="width:${pct}%"></div></div></div>
    <h2 style="margin-top:18px">Time per topic</h2>
    ${topics.length?topics.map(([t,sec])=>`<div class="bar"><div class="lab"><b>${esc(t)}</b><span>${(sec/3600).toFixed(1)}h</span></div><div class="track"><div class="fill" style="width:${Math.round(sec/max*100)}%"></div></div></div>`).join(""):`<div class="empty">Log a session to see this fill in.</div>`}</div>`;
  const vis=s.filter(it=>visible(it)&&it.status!=="done");
  const list=`<div class="panel"><h2>Sessions</h2>${vis.length?vis.map(sessRow).join(""):`<div class="empty">${SEARCH?"No sessions match.":"Nothing active. Log what you learned above."}</div>`}</div>`;
  return `<div class="lwrap">${dash}${list}</div>`;
}
function sessRow(it){
  const run=it.timer_running,statusOpts=LEARN_STATUS.map(([k,l])=>`<option value="${k}" ${k===it.status?"selected":""}>${l}</option>`).join("");
  return `<div class="sess"><div class="top"><b onclick="openDrawer(${it.id})" style="cursor:pointer;font-weight:500">${esc(it.title)||"<i>untitled</i>"}</b>
      ${it.topic?`<span class="tag">${esc(it.topic)}</span>`:""}${it.shareable?`<span class="tag" style="color:var(--accent);background:var(--accent-soft)">share</span>`:""}</div>
    ${it.takeaway?`<div class="tk" onclick="openDrawer(${it.id})">${esc(it.takeaway)}</div>`:""}
    <div class="row2"><span class="dot" style="${run?'background:var(--learn)':''}"></span>
      <span class="t" data-timer="${it.id}" style="font-family:var(--mono);font-variant-numeric:tabular-nums">${fmt(liveSecs(it))}</span>
      <button class="tbtn" onclick="toggleTimer(${it.id})">${run?"Stop":"Start"}</button>
      <select style="margin-left:auto;padding:5px 7px;font-size:12px" onchange="setStatus(${it.id},this.value)">${statusOpts}</select>
      <button class="btn ghost sm" onclick="markDone(${it.id})">✓ Done</button>
      <button class="btn ghost sm" onclick="openDrawer(${it.id})">Open</button></div></div>`;
}
function dlChips(personId){
  return DLM.filter(m=>m.person_id===personId).map(m=>ITEMS.find(i=>i.id===m.dl_id)).filter(Boolean)
    .map(d=>`<span class="pill dl" onclick="event.stopPropagation();openDrawer(${d.id})" title="${esc(d.notes||"")}">✉ ${esc(d.title)}</span>`).join("");
}
function renderPeople(){
  const all=ITEMS.filter(it=>visible(it)&&it.status!=="done").sort((a,b)=>(b.updated_at||0)-(a.updated_at||0));
  const dls=all.filter(i=>i.work_type==="dl").sort((a,b)=>a.title.toLowerCase()<b.title.toLowerCase()?-1:1),ppl=all.filter(i=>i.work_type!=="dl");
  const dlPanel=`<div class="panel"><h2>Distribution lists <span style="color:var(--faint);font-family:var(--mono)">${dls.length}</span><button class="btn sm" style="margin-left:auto" onclick="addDl()">＋ Distribution list</button></h2>`
    +(dls.length?dls.map(d=>{
      const mem=DLM.filter(m=>m.dl_id===d.id).map(m=>ITEMS.find(i=>i.id===m.person_id)).filter(Boolean);
      return `<div class="sess"><div class="top"><b onclick="openDrawer(${d.id})" style="cursor:pointer;font-weight:500">✉ ${esc(d.title)||"unnamed list"}</b><span style="color:var(--faint);font-size:12px">${mem.length} ${mem.length===1?"person":"people"} tagged</span></div>
      ${d.notes?`<div style="color:var(--muted);font-size:12.5px;margin-top:4px">${esc(d.notes)}</div>`:""}
      ${mem.length?`<div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap">${mem.map(p=>`<span class="pill lab" onclick="openDrawer(${p.id})">${esc(p.title)}</span>`).join("")}</div>`:""}</div>`;}).join("")
      :`<div class="empty">Found a DL worth remembering? Add it here with what it is for and who it reaches.</div>`)+`</div>`;
  const body=!ppl.length?`<div class="panel"><h2>People</h2><div class="empty">${SEARCH?"No people match.":"No one here yet. Add a name above, then open them to log conversations."}</div></div>`
  :`<div class="panel"><h2>People <span style="color:var(--faint);font-family:var(--mono)">${ppl.length}</span></h2>`+ppl.map(p=>{
    const role=[p.subtopic,p.topic].filter(Boolean).join(" · ");
    const labs=(p.labels||[]).map(l=>`<span class="pill lab" onclick="event.stopPropagation();addFilterLabel('${encodeURIComponent(l)}')">${esc(l)}</span>`).join("")+dlChips(p.id);
    const conv=p.entry_count?`${p.entry_count} conversation${p.entry_count>1?"s":""}`:"no notes yet";
    return `<div class="sess"><div class="top"><b onclick="openDrawer(${p.id})" style="cursor:pointer;font-weight:500">${esc(p.title)||"unnamed"}</b>${role?`<span style="color:var(--muted);font-size:12px">${esc(role)}</span>`:""}</div>
    ${labs?`<div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap">${labs}</div>`:""}
    <div class="row2"><span style="color:var(--faint);font-size:11px;font-family:var(--mono)">${conv} · updated ${when(p.updated_at)}</span><button class="btn ghost sm" style="margin-left:auto" onclick="openDrawer(${p.id})">Open</button></div></div>`;
  }).join("")+`</div>`;
  return dlPanel+body;
}
async function addDl(){
  const n=await ask({title:"New distribution list",label:"Its name or address, e.g. team-all@example.com",placeholder:"name or address",okLabel:"Add"});
  if(!n||!n.trim())return;
  const it=await api.create({domain:"people",work_type:"dl",title:n.trim()});
  await load();openDrawer(it.id);
}

// ---------- ideas (questions + improvements)
function ideaKindPill(kind){
  if(!kind)return "";
  const cls=kind==="question"?"wt-adhoc":kind==="improvement"?"wt-initiative":"wt-automation";
  return `<span class="pill ${cls}">${WTLABEL[kind]||kind}</span>`;
}
function renderIdeas(){
  const list=ITEMS.filter(it=>visible(it)&&it.status!=="done").sort((a,b)=>(b.updated_at||0)-(a.updated_at||0));
  const empty=(SEARCH||wtActive()||FILTERS.size)?"Nothing matches these filters.":"Capture a question or an improvement above — set the kind on the left, then Enter. Promote any of them to Work when you decide to act.";
  if(!list.length)return `<div class="panel"><h2>Ideas &amp; questions</h2><div class="empty">${empty}</div></div>`;
  return `<div class="panel"><h2>Ideas &amp; questions <span style="color:var(--faint);font-family:var(--mono)">${list.length}</span></h2>`+list.map(ideaRow).join("")+`</div>`;
}
function ideaRow(it){
  const labs=(it.labels||[]).map(l=>`<span class="pill lab" onclick="event.stopPropagation();addFilterLabel('${encodeURIComponent(l)}')">${esc(l)}</span>`).join("");
  const stOpts=[["open","Open"],["exploring","Exploring"],["done","Answered / Done"]].map(([k,l])=>`<option value="${k}" ${k===it.status?"selected":""}>${l}</option>`).join("");
  const hints=[];
  if(it.entry_count)hints.push(`<span class="hint">${it.entry_count} log</span>`);
  if(it.link_count)hints.push(`<span class="hint">${it.link_count} link</span>`);
  return `<div class="sess"><div class="top">
      <b onclick="openDrawer(${it.id})" style="cursor:pointer;font-weight:500">${esc(it.title)||"untitled"}</b>
      ${ideaKindPill(it.work_type)}${labs}
    </div>
    ${it.takeaway?`<div class="tk" onclick="openDrawer(${it.id})">${esc(it.takeaway)}</div>`:""}
    <div class="row2">
      <select style="padding:5px 7px;font-size:12px" onchange="setStatus(${it.id},this.value)">${stOpts}</select>
      ${hints.join("")}
      <button class="btn ghost sm" style="margin-left:auto" onclick="markDone(${it.id})">✓ Answered</button>
      <button class="btn ghost sm" onclick="openDrawer(${it.id})">Open</button>
    </div></div>`;
}

// ---------- status ops
async function toggleTimer(id){const it=ITEMS.find(i=>i.id===id);if(!it)return;const u=it.timer_running?await api.stop(id):await api.start(id);const i=ITEMS.findIndex(x=>x.id===id);ITEMS[i]={...ITEMS[i],...u};render();}
async function setStatus(id,v){if(v==="waiting"){await setWaiting(id);load();return;}await api.update(id,{status:v});load();}
async function markDone(id){if(await finishItem(id))load();}
async function reopenItem(id){await api.update(id,{status:reopenStatus()});load();}
async function toggleResolve(id){const it=ITEMS.find(i=>i.id===id);const v=(it&&it.status==="done")?reopenStatus():"done";const r=await api.update(id,{status:v});if(r&&r.next_cycle)toast("Next cycle planned for "+r.next_cycle.plan_date+". Push or prepone it any time.");closeDrawer();}
setInterval(()=>{let anyRun=false;ITEMS.forEach(it=>{if(it.timer_running){anyRun=true;document.querySelectorAll(`[data-timer="${it.id}"]`).forEach(el=>el.textContent=fmt(liveSecs(it)));}});document.title=(anyRun?"● ":"")+"Tracker";},1000);
"""