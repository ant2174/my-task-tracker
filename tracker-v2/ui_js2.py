"""Client-side JavaScript, part 2. Concatenated after ui_js.JS in the page."""

JS2 = r"""
// ---------- drawer
async function openDrawer(id){
  CUR=id;const it=ITEMS.find(i=>i.id===id);if(!it)return;
  const D=(DOMAIN==="today"||DOMAIN==="breakdown")?"work":DOMAIN;
  let core;
  if(D==="work"){
    const wtOpts=WT_OPTS.map(([k,l])=>`<option value="${k}" ${k===(it.work_type||"")?"selected":""}>${l}</option>`).join("");
    const prOpts=["","P2","P3","P4"].map(p=>`<option value="${p}" ${p===it.priority?"selected":""}>${p||"—"}</option>`).join("");
    const srcOpts=["","email","slack","verbal","meeting","other"].map(x=>`<option value="${x}" ${x===it.source?"selected":""}>${x||"—"}</option>`).join("");
    core=`
      <div class="field"><label>Task</label><textarea onchange="saveField(${id},'title',this.value)">${esc(it.title)}</textarea></div>
      <div class="field"><label>Work type</label><select onchange="saveField(${id},'work_type',this.value).then(()=>openDrawer(${id}))">${wtOpts}</select></div>
      ${it.work_type==="meeting"?`<div class="field"><label>Meeting date <span style="color:var(--faint)">(when it happened or will happen; an upcoming one shows on Today that day)</span></label><input type="date" value="${esc(it.meet_date||'')}" onchange="dc(this,v=>saveField(${id},'meet_date',v))"></div>`:""}
      <div class="field"><label>Workstream</label><select onchange="wsPick(this,${id})">${wsOptions(it.workstream)}</select></div>
      <div class="field check"><input type="checkbox" id="boss" ${it.boss?"checked":""} onchange="saveField(${id},'boss',this.checked)"><label for="boss" style="margin:0">Manager asked for this (pins to the top of Today)</label></div>
      <div class="field"><label>Who asked</label><input list="reqsugg" value="${esc(it.requester)}" onchange="saveField(${id},'requester',this.value)" placeholder="Director, Manager, name — keeps the request chain intact"></div>
      <div class="field"><label>Source</label><select onchange="saveField(${id},'source',this.value)">${srcOpts}</select></div>
      <div class="field"><label>Priority</label><select onchange="saveField(${id},'priority',this.value)">${prOpts}</select></div>
      <div class="field"><label>Due date</label><input type="date" value="${esc(it.due)}" onchange="dc(this,v=>saveField(${id},'due',v))"></div>
      <div class="field"><label>Estimate (minutes)</label><input type="number" min="0" value="${it.est_minutes||""}" onchange="saveField(${id},'est_minutes',this.value)"></div>
      <div class="field"><label>Plan for (day)</label><input type="date" value="${esc(it.plan_date||'')}" onchange="dc(this,v=>saveField(${id},'plan_date',v))"></div>
      <div class="field"><label>Time <span style="color:var(--faint)">(optional, shows on Today)</span></label><input type="time" value="${esc(it.plan_time||'')}" onchange="saveField(${id},'plan_time',this.value)"></div>
      <div class="field"><label>Repeats <span style="color:var(--faint)">(finishing it plans the next cycle; push or prepone it any time)</span></label><select onchange="saveField(${id},'repeat_days',+this.value)">${[[0,"Doesn't repeat"],[7,"Weekly (7 days)"],[14,"Bi-weekly (14 days)"],[30,"Monthly (30 days)"],[90,"Quarterly (90 days)"]].map(([n,l])=>`<option value="${n}" ${(+it.repeat_days||0)===n?"selected":""}>${l}</option>`).join("")}</select></div>
      <div class="field"><label>Labels</label>${tagBox(it)}</div>
      <div class="field"><label>Description</label><textarea onchange="saveField(${id},'notes',this.value)" placeholder="One-time context for this task">${esc(it.notes)}</textarea></div>
      <div class="field"><label>Outcome</label><textarea onchange="saveField(${id},'outcome',this.value)" placeholder="What changed or was delivered. This is what your month and year review will quote.">${esc(it.outcome||"")}</textarea></div>`;
  }else if(D==="people"&&it.work_type==="dl"){
    core=`
      <div class="field"><label>Distribution list <span style="color:var(--faint)">(name or address)</span></label><input value="${esc(it.title)}" onchange="saveField(${id},'title',this.value)"></div>
      <div class="field"><label>What it is for, and who it reaches</label><textarea onchange="saveField(${id},'notes',this.value)" placeholder="e.g. Everyone who owns a Windows server patch, use it for the monthly patch notice.">${esc(it.notes)}</textarea></div>
      <div class="field"><label>Labels</label>${tagBox(it)}</div>
      <div class="field"><label>People on it</label><div id="dlbox"></div></div>`;
  }else if(D==="people"){
    core=`
      <div class="field"><label>Name</label><input value="${esc(it.title)}" onchange="saveField(${id},'title',this.value)"></div>
      <div class="field"><label>Role / title</label><input value="${esc(it.subtopic)}" onchange="saveField(${id},'subtopic',this.value)" placeholder="e.g. Director, Security Engineering"></div>
      <div class="field"><label>Organization / team</label><input value="${esc(it.topic)}" onchange="saveField(${id},'topic',this.value)" placeholder="e.g. Acme · Cloud Security"></div>
      <div class="field"><label>Labels</label>${tagBox(it)}</div>
      <div class="field"><label>Who they are / context</label><textarea onchange="saveField(${id},'notes',this.value)" placeholder="Background, where you met, what they care about.">${esc(it.notes)}</textarea></div>
      <div class="field"><label>On these distribution lists</label><div id="dlbox"></div></div>`;
  }else if(D==="ideas"){
    const kindOpts=[["","—"],["question","Question"],["improvement","Improvement"],["automation","Automation"]].map(([k,l])=>`<option value="${k}" ${k===(it.work_type||"")?"selected":""}>${l}</option>`).join("");
    const stOpts=[["open","Open"],["exploring","Exploring"],["done","Answered / Done"]].map(([k,l])=>`<option value="${k}" ${k===it.status?"selected":""}>${l}</option>`).join("");
    core=`
      <div class="field"><label>Question / idea</label><textarea onchange="saveField(${id},'title',this.value)">${esc(it.title)}</textarea></div>
      <div class="field"><label>Kind</label><select onchange="saveField(${id},'work_type',this.value)">${kindOpts}</select></div>
      <div class="field"><label>Status</label><select onchange="drawStatus(${id},this)">${stOpts}</select></div>
      <div class="field"><label>Labels</label>${tagBox(it)}</div>
      <div class="field"><label>Details / context</label><textarea onchange="saveField(${id},'notes',this.value)" placeholder="Why it matters, what you're wondering, scope.">${esc(it.notes)}</textarea></div>
      <div class="field"><label>Answer / outcome</label><textarea onchange="saveField(${id},'takeaway',this.value)" placeholder="Once you know: the answer, decision, or result.">${esc(it.takeaway)}</textarea></div>
      <div class="field"><button class="btn sm primary" onclick="promoteIdea(${id})">→ Promote to Work</button> <span class="hint">creates a linked Work item so you don't retype it</span></div>`;
  }else{
    core=`
      <div class="field"><label>Title</label><textarea onchange="saveField(${id},'title',this.value)">${esc(it.title)}</textarea></div>
      <div class="field"><label>Topic</label><input value="${esc(it.topic)}" onchange="saveField(${id},'topic',this.value)" placeholder="Malware analysis"></div>
      <div class="field"><label>Subtopic</label><input value="${esc(it.subtopic)}" onchange="saveField(${id},'subtopic',this.value)" placeholder="Static analysis"></div>
      <div class="field"><label>Labels</label>${tagBox(it)}</div>
      <div class="field"><label>Timeline / target date</label><input type="date" value="${esc(it.due)}" onchange="dc(this,v=>saveField(${id},'due',v))"></div>
      <div class="field"><label>Plan for (day)</label><input type="date" value="${esc(it.plan_date||'')}" onchange="dc(this,v=>saveField(${id},'plan_date',v))"></div>
      <div class="field"><label>Time <span style="color:var(--faint)">(optional, shows on Today)</span></label><input type="time" value="${esc(it.plan_time||'')}" onchange="saveField(${id},'plan_time',this.value)"></div>
      <div class="field"><label>Repeats <span style="color:var(--faint)">(finishing it plans the next cycle; push or prepone it any time)</span></label><select onchange="saveField(${id},'repeat_days',+this.value)">${[[0,"Doesn't repeat"],[7,"Weekly (7 days)"],[14,"Bi-weekly (14 days)"],[30,"Monthly (30 days)"],[90,"Quarterly (90 days)"]].map(([n,l])=>`<option value="${n}" ${(+it.repeat_days||0)===n?"selected":""}>${l}</option>`).join("")}</select></div>
      <div class="field"><label>Key takeaway</label><textarea onchange="saveField(${id},'takeaway',this.value)" placeholder="The 30-second version.">${esc(it.takeaway)}</textarea></div>
      <div class="field check"><input type="checkbox" id="sh" ${it.shareable?"checked":""} onchange="saveField(${id},'shareable',this.checked)"><label for="sh" style="margin:0">Ready to publish / share</label></div>`;
  }
  document.getElementById("dcontent").innerHTML=`
    <div class="dhead"><b>Details</b>
      <div style="display:flex;gap:6px">
        ${D!=="people"?`<button class="btn sm" onclick="toggleResolve(${id})">${it.status==="done"?"↺ Reopen":"✓ Resolve"}</button>`:""}
        ${(D==="work"&&it.status!=="done")?`<button class="btn sm" onclick="connectFlow(${id})" title="Link this to another task or step, with a reason">⇢ Connect…</button>`:""}
        ${(D==="work"&&it.status!=="done")?`<button class="btn sm" onclick="dropItem(${id})" title="Take it off my lists for good, with a reason">✕ Won't do</button>`:""}
        <button class="btn sm" onclick="duplicateItem(${id})">⧉ Duplicate</button>
        <button class="btn del sm" onclick="removeItem(${id})">Delete</button>
        <button class="btn sm" onclick="closeDrawer()">Close</button>
      </div>
    </div>
    <div class="dbody">${core}
      ${D==="work"?subsSection(it):""}
      ${D==="work"?`<div class="sec"><h4>Connections <span class="hint">both directions, and why</span></h4><div id="itemlinks"></div></div>`:""}
      <div class="sec"><div id="atts"></div></div>
      <div class="sec"><h4>Connected notes</h4><div id="conns"></div>
        <div style="position:relative;margin-top:8px"><input id="connq" placeholder="search any note to link…" autocomplete="off" oninput="connSearch(${id})" onfocus="connSearch(${id})"><div id="connres" class="connres"></div></div>
      </div>
      <div class="sec"><h4>Activity log</h4><div id="entries"></div>
        <div class="addlog">
          <textarea id="newlog" placeholder="Log a decision, an update, what was asked… (timestamped, editable later)"></textarea>
          <div class="arow">
            <select id="atchan"><option value="">Channel…</option><option value="note">Note</option><option value="email">Email</option><option value="slack">Slack</option><option value="meeting">Meeting</option><option value="verbal">Verbal</option></select>
          </div>
          <div id="stg-d" class="staged"></div>
          <div style="display:flex;gap:6px;align-items:center"><button class="btn sm primary" onclick="doAddEntry(${id})">Add entry</button><button class="btn sm" onclick="stagePick('d')">Attach…</button><span class="hint">or paste a screenshot here</span></div>
        </div>
      </div>
    </div>`;
  document.getElementById("drawer").classList.add("open");
  document.getElementById("scrim").classList.add("open");
  if(D==="people")refreshDlBox(id);refreshEntries(id);refreshAtts(id);refreshConns(id);if(typeof refreshItemLinks==="function")refreshItemLinks(id);renderStaged("d");
}
function closeDrawer(){document.getElementById("drawer").classList.remove("open");document.getElementById("scrim").classList.remove("open");CUR_BAU=null;load();}
async function drawStatus(id,sel){if(sel.value==='waiting'){const it=ITEMS.find(i=>i.id===id);const ok=await setWaiting(id);if(!ok){sel.value=(it&&it.status)||'inbox';return;}openDrawer(id);return;}await saveField(id,'status',sel.value);}
async function saveField(id,key,val){await api.update(id,{[key]:val});const it=ITEMS.find(i=>i.id===id);if(it)it[key]=val;}
async function removeItem(id){if(!confirm("Delete this item and its log?"))return;await api.del(id);closeDrawer();}
async function duplicateItem(id){const nw=await api.dup(id);if(!nw||!nw.id)return;await load();openDrawer(nw.id);}
async function promoteIdea(id){const w=await api.promote(id);if(w&&w.id){refreshConns(id);alert("Promoted to Work: \""+(w.title||"item")+"\". It's now on the Work board (Inbox) and linked here under Connected notes.");}}

// labels
function tagBox(it){
  const chips=(it.labels||[]).map(l=>`<span class="lab">${esc(l)}<b onclick="removeLabel(${it.id},'${encodeURIComponent(l)}')">×</b></span>`).join("");
  return `<div class="tagbox" onclick="this.querySelector('input').focus()">${chips}<input list="labelsugg" placeholder="add label + Enter" onkeydown="labelKey(event,${it.id})"></div>`;
}
function labelKey(e,id){
  if(e.key==="Enter"||e.key===","){e.preventDefault();const v=e.target.value.trim();if(v)addLabel(id,v);e.target.value="";}
  else if(e.key==="Backspace"&&!e.target.value){const it=ITEMS.find(i=>i.id===id);if(it&&it.labels.length)removeLabel(id,encodeURIComponent(it.labels[it.labels.length-1]));}
}
async function addLabel(id,l){const it=ITEMS.find(i=>i.id===id);if(!it)return;if(!it.labels.includes(l)){it.labels=[...it.labels,l];await api.update(id,{labels:it.labels});LABELS=await api.labels();document.getElementById("labelsugg").innerHTML=LABELS.map(x=>`<option value="${esc(x)}">`).join("");rerenderTagBox(it);}}
async function removeLabel(id,enc){const l=decodeURIComponent(enc),it=ITEMS.find(i=>i.id===id);if(!it)return;it.labels=it.labels.filter(x=>x!==l);await api.update(id,{labels:it.labels});rerenderTagBox(it);}
function rerenderTagBox(it){const f=[...document.querySelectorAll('.field')].find(f=>f.querySelector('.tagbox'));if(f)f.querySelector('.tagbox').outerHTML=tagBox(it);}

// activity log (with attachments)
async function refreshEntries(id){
  const box=document.getElementById("entries");if(!box)return;
  const [list,atts]=await Promise.all([api.entries(id),fetch(`/api/items/${id}/attachments`).then(r=>r.json())]);
  // files attached to the item but not to an entry appear in the log as their own event
  const loose=atts.filter(a=>!a.entry_id).map(a=>({__att:a,created_at:a.created_at}));
  const rows=[...list,...loose].sort((a,b)=>a.created_at-b.created_at);
  box.innerHTML=rows.length?rows.map(e=>{
    if(e.__att){const a=e.__att;a.src="attachment";a.key=`attachment:${a.id}`;ATT_INDEX[a.key]=a;return `<div class="logentry attev"><div class="when"><span>${when(a.created_at)} · attached</span></div><div class="attgrid one">${fileCard(a)}</div></div>`;}
    const att=e.attach_value?`<div class="att"><span class="k">${esc(e.attach_kind||'link')}</span><a onclick="openLink('${e.attach_kind==='local'||e.attach_kind==='excel'?'local':e.attach_kind==='obsidian'?'obsidian':'url'}','${encodeURIComponent(e.attach_value)}')">${esc(e.attach_label||e.attach_value)}</a></div>`:"";
    return `<div class="logentry" data-eid="${e.id}"><div class="when"><span>${chanBadge(e)}${when(e.created_at)}${e.updated_at>e.created_at+2?" · edited":""}</span><span class="acts"><a onclick="entryAttach(${id},${e.id})">Attach</a><a onclick="startEdit(${e.id})">Edit</a><a class="dl" onclick="doDelEntry(${id},${e.id})">Delete</a></span></div><div class="txt">${esc(e.body)}</div>${att}${entryFiles(e.attachments)}</div>`;
  }).join(""):`<div class="empty" style="padding:8px 2px">No entries yet — log the first decision or update below.</div>`;
  // "Linked: …" lines are plain text; give each one a jump to the thing it names
  fetch(`/api/items/${id}/block_links`).then(r=>r.json()).then(ls=>{
    box.querySelectorAll(".logentry[data-eid]").forEach(el=>{
      const txt=el.textContent;if(!/Linked:/.test(txt))return;
      const hits=ls.filter(l=>l.other_title&&txt.includes(l.other_title));
      if(hits.length)el.insertAdjacentHTML("beforeend",`<div style="margin-top:6px">${hits.map(l=>`<a class="gojump" onclick="closeDrawer();openOther(${l.other_id})" style="color:var(--accent);cursor:pointer">Go to “${esc(trunc(l.other_title,40))}” ↗</a>`).join(" · ")}</div>`);
    });
  }).catch(()=>{});
}
async function doAddEntry(id){
  const t=document.getElementById("newlog"),v=t.value.trim(),staged=stagedItems("d");
  if(!v&&!staged.length)return;
  const list=await api.addEntry(id,{body:v||`Attached ${staged.length} item${staged.length>1?"s":""}`,channel:document.getElementById("atchan").value});
  t.value="";document.getElementById("atchan").value="";
  await uploadStaged("d",id,list[list.length-1].id);
  refreshEntries(id);refreshAtts(id);bumpCount(id,"entry_count",1);
}
async function doDelEntry(id,eid){if(!confirm("Delete this log entry?"))return;await api.delEntry(eid);refreshEntries(id);bumpCount(id,"entry_count",-1);}
function startEdit(eid){const box=document.querySelector(`.logentry[data-eid="${eid}"]`);const cur=box.querySelector(".txt").textContent;box.querySelector(".txt").outerHTML=`<textarea class="ed">${esc(cur)}</textarea><div style="margin-top:6px;display:flex;gap:6px"><button class="btn sm primary" onclick="saveEdit(${eid})">Save</button><button class="btn sm" onclick="refreshEntries(CUR)">Cancel</button></div>`;}
async function saveEdit(eid){const box=document.querySelector(`.logentry[data-eid="${eid}"]`);const v=box.querySelector(".ed").value;await api.editEntry(eid,v);refreshEntries(CUR);}

// links
async function refreshLinks(id){
  const list=await api.links(id);
  document.getElementById("links").innerHTML=list.length?list.map(l=>`<div class="linkrow"><span class="kind">${l.kind==="local"?"file":l.kind==="obsidian"?"obsidian":"web"}</span><div style="flex:1;min-width:0"><div class="name" onclick="openLink('${l.kind}','${encodeURIComponent(l.value)}')">${esc(l.note||l.label||l.value)}</div>${(l.note||l.label)?`<div class="lsub">${esc(l.value)}</div>`:""}</div><span class="x" onclick="doDelLink(${id},${l.id})">remove</span></div>`).join(""):`<div class="empty" style="padding:6px 2px">No links yet.</div>`;
}
function linkPlaceholder(){const k=document.getElementById("lkind");if(!k)return;const el=document.getElementById("lval");el.placeholder=k.value==="local"?"C:\\path\\to\\file  or  /home/you/folder":k.value==="obsidian"?"obsidian://open?vault=...&file=...":"https://...";}
async function doAddLink(id){const kind=document.getElementById("lkind").value,value=document.getElementById("lval").value.trim();if(!value)return;const note=(document.getElementById("lnote").value||"").trim();await api.addLink(id,{kind,value,label:"",note});document.getElementById("lval").value="";document.getElementById("lnote").value="";refreshLinks(id);bumpCount(id,"link_count",1);}
async function doDelLink(id,lid){await api.delLink(lid);refreshLinks(id);bumpCount(id,"link_count",-1);}
async function openLink(kind,enc){const value=decodeURIComponent(enc);if(kind==="local"||kind==="excel"){const r=await api.open(value);if(!r.ok)alert(r.message);}else if(kind==="obsidian"){const a=document.createElement("a");a.href=value;a.style.display="none";document.body.appendChild(a);a.click();a.remove();}else{let u=value;if(u.startsWith("/api/")){window.open(u,"_blank");return;}if(!/^https?:\/\//i.test(u))u="https://"+u;window.open(u,"_blank");}}
function bumpCount(id,key,delta){const it=ITEMS.find(i=>i.id===id);if(it)it[key]=(it[key]||0)+delta;}

// connections
function domainBadge(d){const c={learning:'var(--learn)',people:'var(--cyan)',work:'var(--p4)',ideas:'var(--p3)'}[d]||'var(--muted)';return `<span style="font-size:10px;font-family:var(--mono);color:${c};border:1px solid var(--line);border-radius:4px;padding:0 5px">${esc(d)}</span>`;}
async function refreshConns(id){const box=document.getElementById("conns");if(!box)return;const list=await api.connsList(id);box.innerHTML=list.length?list.map(c=>`<div class="linkrow">${domainBadge(c.domain)}<span class="name" onclick="gotoItem(${c.other_id},'${c.domain}')">${esc(c.title||'untitled')}</span><span class="clab" onclick="connLabel(${id},${c.id},'${encodeURIComponent(c.label||'')}')">${c.label?esc(c.label):'+ label'}</span><span class="x" onclick="connDel(${id},${c.id})">unlink</span></div>`).join(""):`<div class="empty" style="padding:6px 2px">No linked notes yet.</div>`;}
async function connSearch(id){const box=document.getElementById("connres");if(!box)return;const q=document.getElementById("connq").value;const [res,conns]=await Promise.all([api.searchItems(q),api.connsList(id)]);const taken=new Set(conns.map(c=>c.other_id));const items=res.filter(r=>r.id!==id&&!taken.has(r.id)).slice(0,8);box.innerHTML=items.length?items.map(r=>`<div class="connopt" onclick="connectTo(${id},${r.id})">${domainBadge(r.domain)} <span>${esc(r.title||'untitled')}</span></div>`).join(""):`<div class="connopt" style="color:var(--faint)">no matching notes</div>`;box.style.display="block";}
async function connectTo(a,b){await api.connAdd({a,b,label:""});const q=document.getElementById("connq");if(q)q.value="";const box=document.getElementById("connres");if(box)box.style.display="none";refreshConns(a);}
async function connDel(a,cid){await api.connDel(cid);refreshConns(a);}
async function connLabel(a,cid,enc){const cur=decodeURIComponent(enc);const v=prompt("Relationship label (e.g. prerequisite of, applies to):",cur);if(v===null)return;await api.connUpd(cid,v);refreshConns(a);}
async function gotoItem(id,domain){const box=document.getElementById("connres");if(box)box.style.display="none";if(domain&&domain!==DOMAIN&&DATA_DOMAINS.includes(domain)){DOMAIN=domain;FILTERS.clear();WT_INC.clear();WT_EX.clear();REQ_FILTER="all";SEARCH="";document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.domain===domain));document.getElementById("capbar").style.display="";document.getElementById("capwt").style.display=(domain==="work")?"":"none";const ps=[api.list(),api.labels()];if(domain==="work"){ps.push(api.requesters());ps.push(api.stats());}const r=await Promise.all(ps);ITEMS=r[0];LABELS=r[1];REQUESTERS=domain==="work"?r[2]:[];STATS=domain==="work"?r[3]:null;document.getElementById("labelsugg").innerHTML=LABELS.map(l=>`<option value="${esc(l)}">`).join("");document.getElementById("reqsugg").innerHTML=REQUESTERS.map(x=>`<option value="${esc(x)}">`).join("");render();}else if(!ITEMS.length){[ITEMS,LABELS]=await Promise.all([api.list(),api.labels()]);}openDrawer(id);}

// ---------- BAU tab
async function renderBau(){
  document.getElementById("filterbar").innerHTML="";
  document.getElementById("capbar").style.display="none";
  const tasks=await api.bauList();
  const allGroups=[...new Set(tasks.map(t=>t.bau_group||"(ungrouped)"))].sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);
  if(BAU_GROUP!=="all"&&!allGroups.includes(BAU_GROUP))BAU_GROUP="all";
  const shown=tasks.filter(t=>BAU_GROUP==="all"||(t.bau_group||"(ungrouped)")===BAU_GROUP);
  const groups={};shown.forEach(t=>{const g=t.bau_group||"(ungrouped)";(groups[g]=groups[g]||[]).push(t);});
  const groupNames=Object.keys(groups).sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);
  const doneNow=shown.filter(t=>t.done).length;
  let h=`<div class="bau-summary"><div class="big">${doneNow}/${shown.length}</div><div class="sub">BAU tasks done for their current period.<br>Click a task to add a description, links, or an activity log — everything is kept, period by period.</div></div>`;
  if(allGroups.length>1){
    h+=`<div class="filterbar" style="padding:0 0 12px"><span class="lbl">Group</span><button class="fchip ${BAU_GROUP==='all'?'on':''}" onclick="setBauGroup('all')">all</button>`+
      allGroups.map(g=>`<button class="fchip ${BAU_GROUP===g?'on':''}" onclick="setBauGroup('${encodeURIComponent(g)}')">${esc(g)}</button>`).join("")+`</div>`;
  }
  if(!tasks.length)h+=`<div class="empty" style="padding:14px 2px">No BAU tasks yet. Add repetitive responsibilities below — the ones that come back every week, month, or Patch Tuesday.</div>`;
  groupNames.forEach(g=>{const list=groups[g];const gd=list.filter(t=>t.done).length;h+=`<div class="bau-group"><h3>${esc(g)}<span class="prog">${gd}/${list.length} this period</span></h3>`+list.map(bauTaskRow).join("")+`</div>`;});
  h+=bauForm(allGroups);
  document.getElementById("view").innerHTML=h;
}
function setBauGroup(enc){BAU_GROUP=enc==="all"?"all":decodeURIComponent(enc);renderBau();}
function bauTaskRow(t){
  const dots=t.history.map(hh=>`<span class="sdot ${hh.done?'on':''} ${hh.key===t.period_key?'cur':''}" title="${esc(hh.label)}${hh.done?' ✓':''}"></span>`).join("");
  const prio=t.priority?` · ${esc(t.priority)}`:"";
  const hints=[];
  if(t.entry_count)hints.push(`${t.entry_count} log`);
  if(t.link_count)hints.push(`${t.link_count} link`);
  const meta=hints.length?` · ${hints.join(" · ")}`:"";
  return `<div class="bau-task"><div class="bau-check ${t.done?'on':''}" onclick="event.stopPropagation();bauTick(${t.id})" title="Mark done for this period">✓</div><div class="bt" onclick="openBauDrawer(${t.id})" style="cursor:pointer"><div class="tt">${esc(t.title)}</div><div class="cad">${esc(t.cadence)} · ${esc(t.period_label)}${prio}${meta}</div></div><div class="bau-streak">${dots}</div><span class="bau-del" onclick="event.stopPropagation();bauDelete(${t.id})">delete</span></div>`;
}
function bauForm(groupNames){
  const dl=(groupNames||[]).filter(g=>g!=="(ungrouped)").map(g=>`<option value="${esc(g)}">`).join("");
  return `<div class="bau-form"><h4 style="margin:0 0 12px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)">Add a BAU task</h4>
    <datalist id="baugroups">${dl}</datalist>
    <div class="row"><input id="bau-title" placeholder="Task — e.g. Review scan exceptions"><input id="bau-group" list="baugroups" placeholder="Group — e.g. Windows Server Inventory"></div>
    <div class="row">
      <select id="bau-freq"><option value="daily">Daily</option><option value="weekly" selected>Weekly</option><option value="monthly">Monthly</option><option value="quarterly">Quarterly</option><option value="patch_tues">Patch Tuesday</option></select>
      <select id="bau-prio"><option value="">Priority —</option><option>P2</option><option>P3</option><option>P4</option></select>
    </div>
    <button class="btn primary sm" onclick="bauAddSubmit()">Add BAU task</button></div>`;
}
async function bauAddSubmit(){
  const title=document.getElementById("bau-title").value.trim();if(!title){alert("Give the task a title.");return;}
  await api.bauAdd({domain:"work",title,bau_group:document.getElementById("bau-group").value.trim(),freq:document.getElementById("bau-freq").value,priority:document.getElementById("bau-prio").value});
  renderBau();
}
async function bauTick(id){await api.bauTick(id);if(CUR_BAU===id&&document.getElementById("drawer").classList.contains("open"))refreshBau(id);else renderBau();}
async function bauDelete(id){if(!confirm("Delete this BAU task and its history?"))return;await api.bauDel(id);renderBau();}

// ---------- BAU drawer (description, links, activity log, period history)
async function openBauDrawer(id){CUR_BAU=id;const d=await api.bauGet(id);if(!d)return;renderBauDrawer(d);document.getElementById("drawer").classList.add("open");document.getElementById("scrim").classList.add("open");}
async function refreshBau(id){const d=await api.bauGet(id);if(d)renderBauDrawer(d);}
function renderBauDrawer(d){
  const id=d.id;
  const freqOpts=[["daily","Daily"],["weekly","Weekly"],["monthly","Monthly"],["quarterly","Quarterly"],["patch_tues","Patch Tuesday"]].map(([k,l])=>`<option value="${k}" ${k===d.freq?"selected":""}>${l}</option>`).join("");
  const prOpts=["","P2","P3","P4"].map(p=>`<option value="${p}" ${p===d.priority?"selected":""}>${p||"—"}</option>`).join("");
  document.getElementById("dcontent").innerHTML=`
    <div class="dhead"><b>BAU task</b>
      <div style="display:flex;gap:6px">
        <button class="btn sm ${d.done?'':'primary'}" onclick="bauTick(${id})">${d.done?"✓ done this "+shortCad(d.freq):"Mark this "+shortCad(d.freq)+" done"}</button>
        <button class="btn del sm" onclick="bauDeleteFromDrawer(${id})">Delete</button>
        <button class="btn sm" onclick="closeDrawer()">Close</button>
      </div>
    </div>
    <div class="dbody">
      <div class="field"><label>Task</label><textarea onchange="saveBauField(${id},'title',this.value)">${esc(d.title)}</textarea></div>
      <div class="field"><label>Group</label><input list="baugroups" value="${esc(d.bau_group)}" onchange="saveBauField(${id},'bau_group',this.value)" placeholder="e.g. Windows Server Inventory"></div>
      <div class="field"><label>Cadence</label><select onchange="saveBauField(${id},'freq',this.value)">${freqOpts}</select></div>
      <div class="field"><label>Priority</label><select onchange="saveBauField(${id},'priority',this.value)">${prOpts}</select></div>
      <div class="field"><label>Owner / who asked</label><input list="reqsugg" value="${esc(d.requester)}" onchange="saveBauField(${id},'requester',this.value)" placeholder="Director, Manager, name"></div>
      <div class="field"><label>Description</label><textarea onchange="saveBauField(${id},'notes',this.value)" placeholder="What this recurring task is, scope, how you run it — kept permanently.">${esc(d.notes)}</textarea></div>
      <div class="field"><label>Plan this ${shortCad(d.freq)} for a day <span style="color:var(--faint)">(within ${esc(d.period_label)} only)</span></label>
        <div style="display:flex;gap:8px;align-items:center">
          <input type="date" value="${esc(d.plan_date||'')}" min="${esc(d.period_start)}" max="${esc(d.period_end)}" onchange="dc(this,v=>bauPlan(${id},v))">
          ${d.plan_date?`<button class="btn ghost sm" onclick="bauPlan(${id},'')">clear</button>`:""}
        </div>
        ${d.ending_soon?`<div class="hint" style="display:block;color:var(--p2);margin-top:6px">⏳ ${d.days_left} day${d.days_left===1?"":"s"} left in this ${shortCad(d.freq)} and not done yet.</div>`:""}
      </div>

      <div class="sec"><h4>Links &amp; files</h4><div id="baulinks"></div>
        <div class="addlink">
          <select id="blkind" onchange="baulinkPlaceholder()"><option value="url">Web / SharePoint</option><option value="excel">Excel / analysis file</option><option value="obsidian">Obsidian note</option><option value="local">Local file / folder</option></select>
          <input id="blval" placeholder="https://..."><input id="blnote" placeholder="short summary">
          <button class="btn sm" onclick="bauDoAddLink(${id})">Add</button>
        </div>
      </div>

      <div class="sec"><h4>Activity log</h4>
        <div class="addlog" style="margin-bottom:12px">
          <textarea id="baunewlog" placeholder="Log what you did this ${shortCad(d.freq)} — decisions, findings, progress… (filed under ${esc(d.period_label)})"></textarea>
          <div class="arow">
            <select id="batkind"><option value="">No attachment</option><option value="url">Link / URL</option><option value="excel">Excel / analysis file</option><option value="obsidian">Obsidian note</option><option value="local">Local file</option></select>
            <input id="batval" placeholder="path or URL of the file / analysis"><input id="batlabel" placeholder="label (optional)">
          </div>
          <button class="btn sm primary" style="align-self:flex-start" onclick="bauDoAddEntry(${id})">Add entry</button>
        </div>
      </div>

      <div class="sec"><h4>History — every ${shortCad(d.freq)} this repeated</h4>
        <div style="font-size:11px;color:var(--faint);margin-bottom:10px">All occurrences together, newest first — compare progress across periods. Ticks and logs are retained forever.</div>
        ${d.periods.map(bauPeriodBlock).join("")}
      </div>
    </div>`;
  baulinkPlaceholder();refreshBauLinks(id);
}
function shortCad(freq){return {daily:"day",weekly:"week",monthly:"month",quarterly:"quarter",patch_tues:"cycle"}[freq]||"period";}
function bauPeriodBlock(p){
  const badge=p.done?`<span class="pill wt-automation">done${p.done_at?" · "+when(p.done_at):""}</span>`:`<span class="pill" style="color:var(--faint);border:1px solid var(--line)">not done</span>`;
  const cur=p.is_current?`<span class="pill" style="color:var(--cyan);border:1px solid var(--line)">current</span>`:"";
  const entries=(p.entries||[]).map(e=>{
    const att=e.attach_value?`<div class="att"><span class="k">${esc(e.attach_kind||'link')}</span><a onclick="openLink('${e.attach_kind==='local'||e.attach_kind==='excel'?'local':e.attach_kind==='obsidian'?'obsidian':'url'}','${encodeURIComponent(e.attach_value)}')">${esc(e.attach_label||e.attach_value)}</a></div>`:"";
    return `<div class="logentry" data-beid="${e.id}"><div class="when"><span>${when(e.created_at)}</span><span class="acts"><a class="dl" onclick="bauDoDelEntry(${e.id})">Delete</a></span></div><div class="txt">${esc(e.body)}</div>${att}</div>`;
  }).join("");
  return `<div style="margin-bottom:14px"><div style="display:flex;gap:8px;align-items:center;margin-bottom:6px"><b style="font-size:13px">${esc(p.label)}</b>${badge}${cur}</div>${entries||`<div class="empty" style="padding:2px 2px;font-size:12px">No log entries for this ${''}period.</div>`}</div>`;
}
async function saveBauField(id,key,val){await api.bauUpd(id,{[key]:val});if(key==="freq")refreshBau(id);}
async function bauDeleteFromDrawer(id){if(!confirm("Delete this BAU task and its whole history?"))return;await api.bauDel(id);closeDrawer();switchDomain("bau");}
// bau links
async function refreshBauLinks(id){const list=await api.bauLinks(id);const box=document.getElementById("baulinks");if(!box)return;box.innerHTML=list.length?list.map(l=>`<div class="linkrow"><span class="kind">${l.kind==="local"?"file":l.kind==="excel"?"excel":l.kind==="obsidian"?"obsidian":"web"}</span><div style="flex:1;min-width:0"><div class="name" onclick="openLink('${l.kind}','${encodeURIComponent(l.value)}')">${esc(l.note||l.label||l.value)}</div>${(l.note||l.label)?`<div class="lsub">${esc(l.value)}</div>`:""}</div><span class="x" onclick="bauDoDelLink(${id},${l.id})">remove</span></div>`).join(""):`<div class="empty" style="padding:6px 2px">No links yet.</div>`;}
function baulinkPlaceholder(){const k=document.getElementById("blkind");if(!k)return;const el=document.getElementById("blval");el.placeholder=k.value==="local"?"C:\\path\\to\\file  or  /home/you/folder":k.value==="obsidian"?"obsidian://open?vault=...&file=...":k.value==="excel"?"path or URL to the .xlsx":"https://...";}
async function bauDoAddLink(id){const kind=document.getElementById("blkind").value,value=document.getElementById("blval").value.trim();if(!value)return;const note=(document.getElementById("blnote").value||"").trim();await api.bauAddLink(id,{kind,value,label:"",note});document.getElementById("blval").value="";document.getElementById("blnote").value="";refreshBauLinks(id);}
async function bauDoDelLink(id,lid){await api.bauDelLink(lid);refreshBauLinks(id);}
// bau activity log
async function bauDoAddEntry(id){const t=document.getElementById("baunewlog"),v=t.value.trim();const ak=document.getElementById("batkind").value,av=(document.getElementById("batval").value||"").trim(),al=(document.getElementById("batlabel").value||"").trim();if(!v&&!av)return;await api.bauAddEntry(id,{body:v,attach_kind:ak,attach_value:av,attach_label:al});refreshBau(id);}
async function bauDoDelEntry(eid){if(!confirm("Delete this log entry?"))return;await api.bauDelEntry(eid);refreshBau(CUR_BAU);}
// tick BAU from other tabs (single source of truth: ticking anywhere updates everywhere)
async function bauTickWork(id){await api.bauTick(id);await load();}
async function bauTickToday(id){await api.bauTick(id);renderPlanner();}
async function bauPlan(id,date){await api.bauPlan(id,date);if(CUR_BAU===id&&document.getElementById("drawer").classList.contains("open"))refreshBau(id);}

// ---------- Today planner
async function bauPlanDay(id){await api.bauPlan(+id,PLAN_DATE);renderPlanner();}
function planGoto(v){if(v)PLAN_DATE=v;renderPlanner();}
function planShift(n){PLAN_DATE=isoShift(PLAN_DATE,n);renderPlanner();}
function planToday(){PLAN_DATE=isoToday();renderPlanner();}
async function planSearch(){const box=document.getElementById("planres");if(!box)return;const res=await api.searchItems(document.getElementById("planq").value);box.innerHTML=res.length?res.slice(0,8).map(r=>`<div class="connopt" onclick="planAdd(${r.id})">${domainBadge(r.domain)} <span>${esc(r.title||"untitled")}</span></div>`).join(""):`<div class="connopt" style="color:var(--faint)">no matching notes</div>`;box.style.display="block";}
async function planAdd(id){await api.update(id,{plan_date:PLAN_DATE});const q=document.getElementById("planq");if(q)q.value="";const b=document.getElementById("planres");if(b)b.style.display="none";renderPlanner();}
async function planRemove(id){await api.update(id,{plan_date:""});renderPlanner();}

// ---------- Timeline
async function renderTimeline(){
  document.getElementById("filterbar").innerHTML="";
  document.getElementById("capbar").style.display="none";
  const [feed,reqs]=await Promise.all([api.timeline(TL_RANGE,TL_TYPE,TL_REQ),api.requesters()]);
  TL_FEED=feed;
  const rangeSel=[["week","This week"],["month","This month"],["quarter","This quarter"],["all","All time"]].map(([k,l])=>`<option value="${k}" ${k===TL_RANGE?"selected":""}>${l}</option>`).join("");
  const typeSel=[["all","All types"],["bau","BAU"],["adhoc","Adhoc"],["initiative","New initiative"],["automation","Automation"],["extra","Out of scope"]].map(([k,l])=>`<option value="${k}" ${k===TL_TYPE?"selected":""}>${l}</option>`).join("");
  const reqSel=`<option value="all" ${TL_REQ==="all"?"selected":""}>anyone</option>`+reqs.map(r=>`<option value="${esc(r)}" ${TL_REQ===r?"selected":""}>${esc(r)}</option>`).join("");
  let body="";
  if(!feed.length){body=`<div class="empty" style="padding:20px 2px">Nothing in this window yet. Complete work, log updates, or tick BAU tasks and they'll show here — this is your showcase feed.</div>`;}
  else{
    const days={},order=[];
    feed.forEach(e=>{const k=dayKey(e.ts);if(!days[k]){days[k]=[];order.push(k);}days[k].push(e);});
    body=order.map(k=>`<div class="tl-day"><div class="date">${esc(k)}</div>`+days[k].map(tlEvent).join("")+`</div>`).join("");
  }
  document.getElementById("view").innerHTML=`
    <div class="tl-controls">
      <select onchange="tlSet('range',this.value)">${rangeSel}</select>
      <select onchange="tlSet('type',this.value)">${typeSel}</select>
      <select onchange="tlSet('req',this.value)">${reqSel}</select>
      <span class="sp"></span>
      <button class="btn sm" onclick="copySummary()">Copy summary</button>
      <button class="btn sm" onclick="exportTimeline()">Export CSV</button>
    </div>${body}`;
}
// ---------- Day log: what I did on one day, ready to read out
let DL_DATE="",DL=null;
async function renderDaylog(){
  document.getElementById("filterbar").innerHTML="";document.getElementById("capbar").style.display="none";
  if(!DL_DATE)DL_DATE=isoToday();
  const d=DL=await fetch("/api/daylog?date="+DL_DATE).then(r=>r.json());
  const isT=DL_DATE===isoToday();
  const t=ts=>`<span class="tl-time">${timeStr(ts)}</span>`;
  const ctx=x=>x.parent?` <span class="hint">in ${esc(x.parent)}</span>`:"";
  const lnk=(id,s)=>`<span class="name" style="cursor:pointer" onclick="openWork(${id})">${esc(s)}</span>`;
  const sec=(h,n,rows,empty)=>`<div class="tsection"><h3>${h} <span class="count">${n}</span></h3>${rows||`<div class="empty" style="padding:6px 2px">${empty}</div>`}</div>`;
  const doneRows=d.done.map(x=>`<div class="tl-ev">${t(x.ts)}<div class="tl-body"><div class="tl-t">${x.dropped?"✕ Won't do: ":"✓ "}${lnk(x.id,x.title)}${ctx(x)}</div>${x.outcome?`<div class="tl-sub">${esc(x.outcome)}</div>`:""}</div></div>`).join("")
    +d.bau.map(x=>`<div class="tl-ev">${t(x.ts)}<div class="tl-body"><div class="tl-t">✓ ${esc(x.title)} <span class="hint">routine</span></div></div></div>`).join("");
  const noteRows=d.notes.map(x=>`<div class="tl-ev">${t(x.ts)}<div class="tl-body"><div class="tl-t">${lnk(x.id,x.title)}${ctx(x)}</div><div class="tl-sub">${esc(x.body)}</div></div></div>`).join("");
  const pushRows=d.pushed.map(x=>`<div class="tl-ev">${t(x.ts)}<div class="tl-body"><div class="tl-t">${lnk(x.id,x.title)} <span class="hint">pushed${x.to_date?" to "+esc(x.to_date):""}</span></div>${x.reason?`<div class="tl-sub">${esc(x.reason)}</div>`:""}</div></div>`).join("");
  const openRows=d.open.map(x=>`<div class="tl-ev"><span class="tl-time">${x.status==="doing"?"▶":"○"}</span><div class="tl-body"><div class="tl-t">${lnk(x.id,x.title)}${ctx(x)}</div><div class="tl-sub">${esc(ST_LABEL[x.status]||x.status)}</div></div></div>`).join("");
  document.getElementById("view").innerHTML=`<div class="tl-controls">
    <button class="btn sm" onclick="dlGo(-1)">‹</button><b style="margin:0 10px">${esc(isoLabel(DL_DATE))}${isT?" (today)":""}</b><button class="btn sm" onclick="dlGo(1)">›</button>
    <input type="date" value="${DL_DATE}" onchange="dc(this,v=>{DL_DATE=v;renderDaylog();})" style="margin-left:10px">${isT?"":`<button class="btn sm" onclick="DL_DATE=isoToday();renderDaylog()">Today</button>`}
    <span class="sp"></span><button class="btn sm primary" onclick="dlCopy()">Copy for my manager</button></div>
    ${sec("Done",d.done.length+d.bau.length,doneRows,"Nothing marked done this day.")}
    ${sec("Worked on and noted",d.notes.length,noteRows,"No notes logged this day. Log a line on a task or step and it shows here.")}
    ${d.pushed.length?sec("Pushed",d.pushed.length,pushRows,""):""}
    ${sec(isT?"Still open (planned for today or in progress)":"Planned that day, still open",d.open.length,openRows,"Nothing left open.")}`;
}
function dlGo(n){DL_DATE=isoShift(DL_DATE||isoToday(),n);renderDaylog();}
function dlCopy(){
  const d=DL;if(!d)return;const L=[isoLabel(d.date)];
  const c=x=>x.parent?` (${x.parent})`:"";
  if(d.done.length||d.bau.length){L.push("","Done:");d.done.forEach(x=>L.push(`- ${x.dropped?"Won't do: ":""}${x.title}${c(x)}${x.outcome?" — "+x.outcome:""}`));d.bau.forEach(x=>L.push(`- ${x.title} (routine)`));}
  if(d.notes.length){L.push("","Worked on:");d.notes.forEach(x=>L.push(`- ${x.title}${c(x)}: ${x.body}`));}
  if(d.pushed.length){L.push("","Pushed:");d.pushed.forEach(x=>L.push(`- ${x.title}${x.reason?": "+x.reason:""}`));}
  if(d.open.length){L.push("","Still open:");d.open.forEach(x=>L.push(`- ${x.title}${c(x)} (${ST_LABEL[x.status]||x.status})`));}
  navigator.clipboard.writeText(L.join("\n")).then(()=>toast("Copied. Paste it anywhere."));
}
function tlEvent(e){
  const badge=e.kind==="done"?`<span class="tl-badge done">done</span>`:(e.kind==="bau"||e.kind==="bau_log")?`<span class="tl-badge bau">BAU</span>`:`<span class="tl-badge log">log</span>`;
  const wt=e.work_type&&e.kind!=="bau"&&e.kind!=="bau_log"?` · ${WTLABEL[e.work_type]||e.work_type}`:"";
  const who=e.requester?` · ${esc(e.requester)}`:"";
  let sub="";
  if(e.kind==="bau")sub=`ticked · ${esc(e.bau_group||"")}${e.period_label?" · "+esc(e.period_label):""}`;
  else if(e.kind==="bau_log")sub=`${esc(e.body||"")}${e.period_label?` <span style="color:var(--faint)">· ${esc(e.period_label)}</span>`:""}`;
  else if(e.kind==="log")sub=esc(e.body||"");
  else sub=`completed${wt}${who}`;
  if(e.kind==="log"&&(wt||who))sub+=`<span style="color:var(--faint)">${wt}${who}</span>`;
  const att=((e.kind==="log"||e.kind==="bau_log")&&e.attach_value)?`<a class="tl-att" onclick="openLink('${e.attach_kind==='local'||e.attach_kind==='excel'?'local':e.attach_kind==='obsidian'?'obsidian':'url'}','${encodeURIComponent(e.attach_value)}')">📎 ${esc(e.attach_label||e.attach_value)}</a>`:"";
  const click=e.item_id?`onclick="gotoItem(${e.item_id},'${e.domain}')" style="cursor:pointer"`:"";
  return `<div class="tl-ev"><div class="tl-time">${timeStr(e.ts)}</div><div class="tl-body"><div class="tl-t" ${click}>${esc(e.title)}</div><div class="tl-sub">${sub}</div>${att}</div>${badge}</div>`;
}
function tlSet(what,v){if(what==="range")TL_RANGE=v;else if(what==="type")TL_TYPE=v;else TL_REQ=v;renderTimeline();}
function copySummary(){
  const byType={},bau=[];
  TL_FEED.forEach(e=>{if(e.kind==="bau"){bau.push(e);return;}if(e.kind!=="done")return;const t=e.work_type||"other";(byType[t]=byType[t]||[]).push(e);});
  let out=`Work summary — ${TL_RANGE}\n\n`;
  const keys=Object.keys(byType);
  if(keys.length){keys.forEach(t=>{out+=`${WTLABEL[t]||t}:\n`;byType[t].forEach(e=>out+=`  - ${e.title}${e.requester?" ("+e.requester+")":""}\n`);out+="\n";});}
  else out+="(no completed items in this window)\n\n";
  if(bau.length){out+="BAU completed:\n";bau.forEach(e=>out+=`  - ${e.title} [${e.period_label}]\n`);}
  navigator.clipboard.writeText(out).then(()=>alert("Summary copied to clipboard."),()=>alert("Copy failed — select and copy manually:\n\n"+out));
}
function exportTimeline(){
  const rows=[["when","kind","type","title","who","detail"]];
  TL_FEED.forEach(e=>{const detail=e.kind==="log"?(e.body||""):e.kind==="bau"?(e.period_label||""):"completed";rows.push([when(e.ts),e.kind,e.work_type||"",e.title||"",e.requester||"",detail]);});
  const csv=rows.map(r=>r.map(c=>`"${String(c==null?"":c).replace(/"/g,'""')}"`).join(",")).join("\n");
  download("tracker-timeline.csv",csv,"text/csv");
}

// ---------- Resources library (standalone bookmarks)
async function renderResourcesTab(){
  document.getElementById("filterbar").innerHTML="";
  document.getElementById("capbar").style.display="none";
  BM=await api.bmList();
  const labels=[...new Set(BM.flatMap(b=>b.labels||[]))].sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);
  if(BM_LABEL!=="all"&&!labels.includes(BM_LABEL))BM_LABEL="all";
  const kinds=[["all","all"],["url","Web"],["local","Folder / file"],["obsidian","Obsidian"],["excel","Excel"]];
  const kindChips=kinds.map(([k,l])=>`<button class="fchip ${BM_KIND===k?'on':''}" onclick="bmSetKind('${k}')">${l}</button>`).join("");
  const labelChips=labels.length?` <span class="lbl">Category</span><button class="fchip ${BM_LABEL==='all'?'on':''}" onclick="bmSetLabel('all')">all</button>`+labels.map(l=>`<button class="fchip ${BM_LABEL===l?'on':''}" onclick="bmSetLabel('${encodeURIComponent(l)}')">${esc(l)}</button>`).join(""):"";
  document.getElementById("view").innerHTML=`
    <div class="panel" style="margin-bottom:14px"><h2>Add a resource</h2>
      <div class="addlink" style="margin-top:0">
        <select id="bmkind" onchange="bmPlaceholder()"><option value="url">Web / SharePoint</option><option value="local">Folder / file (local)</option><option value="obsidian">Obsidian</option><option value="excel">Excel / analysis</option></select>
        <input id="bmval" placeholder="https://..." style="flex:2;min-width:160px">
        <input id="bmtitle" placeholder="name (optional)">
        <input id="bmlabel" placeholder="category / labels (comma-sep)">
        <button class="btn sm primary" onclick="bmAdd()">Add</button>
      </div>
      <div style="font-size:11px;color:var(--faint);margin-top:8px">Folders & local files open on the machine running this app. Web/SharePoint open in your browser; Obsidian opens the note.</div>
    </div>
    <div class="filterbar" style="padding:0 0 12px"><span class="lbl">Kind</span>${kindChips}${labelChips}<span style="flex:1"></span><input id="bmq" value="${esc(BM_Q)}" placeholder="search resources…" oninput="bmSearch(this.value)" style="padding:5px 9px;min-width:160px"></div>
    <div class="panel"><div id="bmlist">${bmListHTML()}</div></div>`;
  bmPlaceholder();
}
function bmFiltered(){
  return BM.filter(b=>(BM_KIND==="all"||b.kind===BM_KIND)&&(BM_LABEL==="all"||(b.labels||[]).includes(BM_LABEL))&&(!BM_Q||[b.title,b.value,b.note,(b.labels||[]).join(" ")].filter(Boolean).join(" ").toLowerCase().includes(BM_Q.toLowerCase())));
}
function bmListHTML(){
  const f=bmFiltered();
  if(!f.length)return `<div class="empty">${BM.length?"Nothing matches these filters.":"No resources yet. Add your first link or folder above."}</div>`;
  return f.map(bmRow).join("");
}
function bmRow(b){
  const kind=b.kind==="local"?"folder/file":b.kind==="excel"?"excel":b.kind==="obsidian"?"obsidian":"web";
  const labs=(b.labels||[]).map(l=>`<span class="pill lab" onclick="bmSetLabel('${encodeURIComponent(l)}')">${esc(l)}</span>`).join("");
  const name=b.title||b.note||b.value;
  return `<div class="linkrow"><span class="kind">${kind}</span><div style="flex:1;min-width:0"><span class="name" onclick="openLink('${b.kind}','${encodeURIComponent(b.value)}')">${esc(name)}</span><div class="lsub">${esc(b.value)}</div>${labs?`<div style="margin-top:4px;display:flex;gap:6px;flex-wrap:wrap">${labs}</div>`:""}${(b.note&&b.title)?`<div class="lsub">${esc(b.note)}</div>`:""}</div><span class="clab" onclick="bmEdit(${b.id})">edit</span><span class="x" onclick="bmDel(${b.id})">remove</span></div>`;
}
function bmSetKind(k){BM_KIND=k;renderResourcesTab();}
function bmSetLabel(enc){BM_LABEL=enc==="all"?"all":decodeURIComponent(enc);renderResourcesTab();}
function bmSearch(v){BM_Q=v;const el=document.getElementById("bmlist");if(el)el.innerHTML=bmListHTML();}
function bmPlaceholder(){const k=document.getElementById("bmkind");if(!k)return;const el=document.getElementById("bmval");el.placeholder=k.value==="local"?"C:\\path\\to\\folder  or  /home/you/folder":k.value==="obsidian"?"obsidian://open?vault=...&file=...":k.value==="excel"?"path or URL to the .xlsx":"https://...";}
async function bmAdd(){const kind=document.getElementById("bmkind").value,value=document.getElementById("bmval").value.trim();if(!value){alert("Paste a URL or path first.");return;}const title=document.getElementById("bmtitle").value.trim(),labels=document.getElementById("bmlabel").value.trim();await api.bmAdd({kind,value,title,note:"",labels});renderResourcesTab();}
async function bmDel(id){if(!confirm("Remove this resource?"))return;await api.bmDel(id);renderResourcesTab();}
async function bmEdit(id){const b=BM.find(x=>x.id===id);if(!b)return;const title=prompt("Name:",b.title||"");if(title===null)return;const labels=prompt("Category / labels (comma-separated):",(b.labels||[]).join(", "));if(labels===null)return;const note=prompt("Note (optional):",b.note||"");if(note===null)return;await api.bmUpd(id,{title,labels,note});renderResourcesTab();}

// ---------- header actions
function exportCSV(){if(DOMAIN==="timeline"){exportTimeline();return;}if(DOMAIN==="bau"){window.location="/api/export_bau";return;}if(DOMAIN==="questions"){window.location="/api/export_questions";return;}if(DOMAIN==="resources"){const rows=[["title","kind","value","note","labels"]];(BM||[]).forEach(b=>rows.push([b.title,b.kind,b.value,b.note,(b.labels||[]).join("; ")]));download("resources.csv",rows.map(r=>r.map(c=>`"${String(c==null?"":c).replace(/"/g,'""')}"`).join(",")).join("\n"),"text/csv");return;}const d=DATA_DOMAINS.includes(DOMAIN)?DOMAIN:"work";window.location="/api/export?domain="+d;}
async function backupNow(){const r=await fetch("/api/backup",{method:"POST"}).then(x=>x.json());alert(r.ok?("Backup saved: "+r.file):"Backup failed");}

// ---------- command palette
let PAL=[],PALSEL=0,PAL_TOK=0;
function gotoDomain(d){if(DOMAIN!==d)switchDomain(d);else load();}
function openPalette(){document.getElementById("cmdk").classList.add("open");document.getElementById("cmdk-scrim").classList.add("open");const q=document.getElementById("cmdk-q");q.value="";buildPalette("");setTimeout(()=>q.focus(),0);}
function closePalette(){document.getElementById("cmdk").classList.remove("open");document.getElementById("cmdk-scrim").classList.remove("open");}
function buildPalette(raw){
  const q=(raw||"").trim(),res=[];
  const noun=DOMAIN==="learning"?"session":DOMAIN==="people"?"person":"task";
  if(q&&DATA_DOMAINS.includes(DOMAIN)){
    res.push({k:"add",lbl:`Create ${noun} “${q}”`,h:DOMAIN,run:async()=>{const b={domain:DOMAIN,title:q};if(DOMAIN==="work")b.work_type=document.getElementById("capwt").value;await api.create(b);closePalette();load();}});
    ITEMS.filter(it=>(it.title||"").toLowerCase().includes(q.toLowerCase())).slice(0,8).forEach(it=>res.push({k:"open",lbl:it.title||"untitled",h:it.status,run:()=>{closePalette();openDrawer(it.id);}}));
  }else if(q){
    res.push({k:"add",lbl:`Create task “${q}”${DOMAIN==="today"?" for "+(PLAN_DATE===isoToday()?"today":PLAN_DATE):""}`,h:"work",run:async()=>{const nw=await api.create({domain:"work",title:q,work_type:"adhoc"});if(nw&&nw.id&&DOMAIN==="today")await api.update(nw.id,{plan_date:PLAN_DATE,status:"todo"});closePalette();if(DOMAIN==="today")renderPlanner();else if(DOMAIN==="breakdown")renderBreakdown();}});
    const tok=++PAL_TOK,ql=q.toLowerCase();
    Promise.all([api.list(),api.bauList()]).then(([items,bau])=>{
      if(tok!==PAL_TOK)return;
      const byId={};items.forEach(i=>byId[i.id]=i);
      const hasKids=new Set(items.filter(i=>i.parent_id).map(i=>i.parent_id));
      const out=[];
      items.filter(i=>i.domain==="work"&&!i.rec_id&&i.status!=="done"&&((i.title||"").toLowerCase().includes(ql)||(i.workstream||"").toLowerCase().includes(ql))).slice(0,8).forEach(it=>{
        const par=it.parent_id?byId[it.parent_id]:null;
        if(hasKids.has(it.id))out.push({k:"chain",lbl:it.title,h:(it.workstream||"")+" · open chain",run:()=>{closePalette();goChain(it.id);}});
        else if(par)out.push({k:"step",lbl:it.title,h:par.title+" › "+it.status,run:()=>{closePalette();goChain(par.id);CHAIN_SEL=it.id;}});
        else out.push({k:"open",lbl:it.title||"untitled",h:it.status,run:()=>{closePalette();openDrawer(it.id);}});
      });
      (bau||[]).filter(t=>(t.title||"").toLowerCase().includes(ql)).slice(0,4).forEach(t=>out.push({k:"routine",lbl:t.title,h:t.cadence+" · "+(t.bau_group||""),run:()=>{closePalette();openBauDrawer(t.id);}}));
      PAL=res.concat(out);PALSEL=0;renderPalette();
    });
  }else{
    res.push({k:"tab",lbl:"Go to Work",run:()=>{closePalette();gotoDomain("work");}});
    res.push({k:"tab",lbl:"Go to Today",run:()=>{closePalette();gotoDomain("today");}});
    res.push({k:"tab",lbl:"Go to Breakdown",run:()=>{closePalette();gotoDomain("breakdown");}});
    res.push({k:"tab",lbl:"Go to Questions",run:()=>{closePalette();gotoDomain("questions");}});
    res.push({k:"tab",lbl:"Go to People",run:()=>{closePalette();gotoDomain("people");}});
    res.push({k:"tab",lbl:"Go to Resources",run:()=>{closePalette();gotoDomain("resources");}});
    res.push({k:"act",lbl:"Export CSV",run:()=>{closePalette();exportCSV();}});
    res.push({k:"act",lbl:"Backup database now",run:()=>{closePalette();backupNow();}});
  }
  PAL=res;PALSEL=0;renderPalette();
}
function renderPalette(){document.getElementById("cmdk-res").innerHTML=PAL.length?PAL.map((r,i)=>`<div class="crow ${i===PALSEL?'sel':''}" onmouseenter="PALSEL=${i};hlPalette()" onclick="PAL[${i}].run()"><span class="k">${r.k}</span><span class="lbl">${esc(r.lbl)}</span>${r.h?`<span class="h">${esc(r.h)}</span>`:""}</div>`).join(""):`<div class="crow"><span class="lbl" style="color:var(--faint)">No matches</span></div>`;}
function hlPalette(){document.querySelectorAll("#cmdk-res .crow").forEach((el,i)=>el.classList.toggle("sel",i===PALSEL));}
function palKey(e){if(e.key==="ArrowDown"){e.preventDefault();PALSEL=Math.min(PALSEL+1,PAL.length-1);hlPalette();}else if(e.key==="ArrowUp"){e.preventDefault();PALSEL=Math.max(PALSEL-1,0);hlPalette();}else if(e.key==="Enter"){e.preventDefault();if(PAL[PALSEL])PAL[PALSEL].run();}else if(e.key==="Escape"){e.preventDefault();closePalette();}}

document.addEventListener("keydown",e=>{
  if((e.ctrlKey||e.metaKey)&&(e.key==="k"||e.key==="K")){e.preventDefault();openPalette();return;}
  if(e.key==="Escape"){closePalette();closeDrawer();}
  const typing=/INPUT|TEXTAREA|SELECT/.test((document.activeElement||{}).tagName||"");
  if(DOMAIN==="today"&&!typing&&document.getElementById("cmdk").className.indexOf("open")<0){
    if(e.key==="ArrowLeft"){e.preventDefault();planShift(-1);return;}
    if(e.key==="ArrowRight"){e.preventDefault();planShift(1);return;}
  }
  if(e.key==="/"&&!typing){e.preventDefault();const c=document.getElementById("cap");if(c&&c.offsetParent!==null)c.focus();}
});

"""
