"""Client-side JavaScript for the Questions tab and the check-in nag banner."""

JS3 = r"""
// ---------- questions: capture, check-in loop, answers
let Q=[], Q_VIEW="active", Q_TOPIC="all", Q_OPEN=null, Q_ACT=null;
const Q_STATE={open:"to ask",asked:"waiting for answer",answered:"answered",dropped:"dropped"};
const qapi={
  list:()=>fetch("/api/questions").then(r=>r.json()),
  add:(b)=>fetch("/api/questions",{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
  upd:(id,b)=>fetch(`/api/questions/${id}`,{method:"PUT",body:JSON.stringify(b)}).then(r=>r.json()),
  del:(id)=>fetch(`/api/questions/${id}`,{method:"DELETE"}).then(r=>r.json()),
  check:(id,b)=>fetch(`/api/questions/${id}/check`,{method:"POST",body:JSON.stringify(b)}).then(r=>r.json()),
};
function qDue(){return Q.filter(q=>q.check_due);}
function updateNag(){
  const due=qDue(),nag=document.getElementById("qnag"),badge=document.getElementById("qbadge");
  if(badge){badge.textContent=due.length;badge.classList.toggle("show",due.length>0);}
  if(!nag)return;
  if(!due.length||DOMAIN==="questions"){nag.classList.remove("show");return;}
  const f=due[0],more=due.length>1?` +${due.length-1} more`:"";
  nag.innerHTML=`<span class="qtxt">Check-in: did you get an answer to <b>${esc(f.question)}</b>${f.ask_who?` (ask ${esc(f.ask_who)})`:""}?${more}</span><button class="btn sm primary" onclick="switchDomain('questions')">Review</button>`;
  nag.classList.add("show");
}
async function refreshNag(){try{Q=await qapi.list();updateNag();}catch(e){}}
setInterval(refreshNag,30*60*1000);

async function renderQuestions(){
  document.getElementById("filterbar").innerHTML="";
  document.getElementById("capbar").style.display="none";
  const [qs,people]=await Promise.all([qapi.list(),fetch("/api/items?domain=people").then(r=>r.json())]);
  Q=qs;
  const names=[...new Set([...people.map(p=>p.title),...Q.map(q=>q.ask_who)].filter(Boolean))].sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);
  document.getElementById("view").innerHTML=`
    <div class="panel" style="margin-bottom:14px"><h2>Capture a question</h2>
      <div class="qform">
        <input id="qnew" class="wide" placeholder="What do you want to find out?  e.g. How does red teaming differ from pen testing?" onkeydown="if(event.key==='Enter')qAdd()">
        <input id="qtopic" placeholder="topic  e.g. red teaming">
        <input id="qwho" list="qpeople" placeholder="who could answer this?">
        <button class="btn primary" onclick="qAdd()">Add question</button>
        <textarea id="qask" class="wide" placeholder="What exactly do you want to ask them? (optional, so you don't forget when you get the chance)"></textarea>
      </div>
      <datalist id="qpeople">${names.map(n=>`<option value="${esc(n)}">`).join("")}</datalist>
      <div style="font-size:11px;color:var(--faint);margin-top:8px">Every unanswered question comes back for a check-in: 2 days after you add it, then every few days until you record the answer or drop it.</div>
    </div>
    <div class="filterbar" style="padding:0 0 12px" id="qchips"></div>
    <div id="qlist"></div>`;
  updateNag();qPaint();
}
function qMatchView(q){return Q_VIEW==="all"||(Q_VIEW==="active"&&(q.status==="open"||q.status==="asked"))||Q_VIEW===q.status;}
function qPaint(){
  const topics=[...new Set(Q.map(q=>q.topic).filter(Boolean))].sort((a,b)=>a.toLowerCase()<b.toLowerCase()?-1:1);
  if(Q_TOPIC!=="all"&&!topics.includes(Q_TOPIC))Q_TOPIC="all";
  const cnt=k=>Q.filter(q=>k==="all"||(k==="active"?(q.status==="open"||q.status==="asked"):q.status===k)).length;
  const views=[["active","Active"],["answered","Answered"],["dropped","Dropped"],["all","All"]];
  const chips=views.map(([k,l])=>`<button class="fchip ${Q_VIEW===k?'on':''}" onclick="qSetView('${k}')">${l} ${cnt(k)}</button>`).join("")
    +(topics.length?` <span class="lbl">Topic</span><button class="fchip ${Q_TOPIC==='all'?'on':''}" onclick="qSetTopic('all')">all</button>`+topics.map(t=>`<button class="fchip ${Q_TOPIC===t?'on':''}" onclick="qSetTopic('${encodeURIComponent(t)}')">${esc(t)}</button>`).join(""):"");
  document.getElementById("qchips").innerHTML=chips;
  const f=Q.filter(q=>qMatchView(q)&&(Q_TOPIC==="all"||q.topic===Q_TOPIC));
  let html="";
  if(Q_VIEW==="active"){
    const due=f.filter(q=>q.check_due),rest=f.filter(q=>!q.check_due);
    if(due.length)html+=`<div class="attn"><h3>Check-in due <span class="count">${due.length}</span></h3>${due.map(qRow).join("")}</div>`;
    html+=rest.map(qRow).join("");
  }else{
    const sorted=[...f].sort((a,b)=>(b.answered_at||b.updated_at)-(a.answered_at||a.updated_at));
    html=sorted.map(qRow).join("");
  }
  document.getElementById("qlist").innerHTML=html||`<div class="empty">${Q.length?"Nothing here.":"No questions yet. Whenever something makes you wonder, drop it in above."}</div>`;
}
function qRow(q){
  const act=(Q_ACT&&Q_ACT.id===q.id)?Q_ACT.mode:"",open=Q_OPEN===q.id,live=q.status==="open"||q.status==="asked";
  const dueP=!live?"":q.check_due?`<span class="pill due over">check-in due${q.check_in_days<0?` · ${-q.check_in_days}d late`:""}</span>`:(q.check_in_days!=null?`<span class="pill due">check in ${q.check_in_days}d</span>`:"");
  const pills=`<span class="pill st-${q.status}">${Q_STATE[q.status]||q.status}</span>`
    +(q.topic?`<span class="pill lab" onclick="qSetTopic('${encodeURIComponent(q.topic)}')">${esc(q.topic)}</span>`:"")
    +(q.ask_who?`<span class="pill who">ask ${esc(q.ask_who)}</span>`:"")+dueP
    +(q.asked_at&&live?`<span class="pill src">asked ${Math.max(0,Math.floor((Date.now()/1000-q.asked_at)/86400))}d ago</span>`:"")
    +(q.check_count?`<span class="pill src">checked ${q.check_count}×</span>`:"");
  const ans=q.status==="answered"?`<div class="qanswer">${esc(q.answer||"(no answer text recorded)")}<small>${q.answered_by?"from "+esc(q.answered_by)+" · ":""}${q.answered_at?when(q.answered_at):""}</small></div>`:"";
  let acts="";
  if(live){
    if(q.status==="open")acts+=`<button class="btn sm" onclick="qCheck(${q.id},'asked',{days:3})">I asked</button>`;
    acts+=`<button class="btn sm primary" onclick="qActSet(${q.id},'${act==="menu"?"":"menu"}')">Check in</button>`;
  }else acts+=`<button class="btn sm" onclick="qCheck(${q.id},'reopen')">Reopen</button>`;
  acts+=`<button class="btn sm ghost" onclick="qToggle(${q.id})">${open?"Hide":"Details"}</button>`;
  let panel="";
  if(act==="menu")panel=`<div class="qpanel"><div style="font-size:12px;color:var(--muted)">Did you get your answer?</div><div class="row">
    <button class="btn sm primary" onclick="qActSet(${q.id},'answer')">Yes, got it</button>
    <span style="color:var(--faint);font-size:12px">Not yet, remind me in</span>
    <button class="btn sm" onclick="qCheck(${q.id},'waiting',{days:1})">1d</button>
    <button class="btn sm" onclick="qCheck(${q.id},'waiting',{days:3})">3d</button>
    <button class="btn sm" onclick="qCheck(${q.id},'waiting',{days:7})">7d</button>
    <button class="btn sm del" style="margin-left:auto" onclick="qCheck(${q.id},'dropped')">No longer needed</button></div></div>`;
  if(act==="answer")panel=`<div class="qpanel"><textarea id="qa-${q.id}" placeholder="What was the answer? Write it so you can understand it a year from now."></textarea>
    <input id="qab-${q.id}" list="qpeople" placeholder="who told you? (optional)" value="${esc(q.ask_who||"")}">
    <div class="row"><button class="btn sm primary" onclick="qSaveAnswer(${q.id})">Save answer</button><button class="btn sm ghost" onclick="qActSet(${q.id},'')">Cancel</button></div></div>`;
  if(open)panel+=`<div class="qpanel"><input id="qe-q-${q.id}" value="${esc(q.question)}">
    <div class="row"><input id="qe-t-${q.id}" style="flex:1" placeholder="topic" value="${esc(q.topic||"")}"><input id="qe-w-${q.id}" list="qpeople" style="flex:1" placeholder="who to ask" value="${esc(q.ask_who||"")}"></div>
    <textarea id="qe-a-${q.id}" placeholder="what to ask them">${esc(q.what_to_ask||"")}</textarea>
    ${q.status==="answered"?`<textarea id="qe-ans-${q.id}" placeholder="answer">${esc(q.answer||"")}</textarea>`:""}
    <div class="row"><button class="btn sm primary" onclick="qSave(${q.id})">Save</button><button class="btn sm del" style="margin-left:auto" onclick="qDel(${q.id})">Delete</button></div></div>`;
  return `<div class="qrow ${q.check_due?'due':''} ${q.status==='answered'?'ans':''}"><div class="qt" onclick="qToggle(${q.id})">${esc(q.question)}</div><div class="qmeta">${pills}</div>${q.what_to_ask&&!open?`<div class="qask">${esc(q.what_to_ask)}</div>`:""}${ans}<div class="qacts">${acts}</div>${panel}</div>`;
}
function qSetView(k){Q_VIEW=k;qPaint();}
function qSetTopic(enc){Q_TOPIC=enc==="all"?"all":decodeURIComponent(enc);qPaint();}
function qToggle(id){Q_OPEN=Q_OPEN===id?null:id;qPaint();}
function qActSet(id,mode){Q_ACT=mode?{id,mode}:null;qPaint();}
async function qReload(){Q=await qapi.list();updateNag();qPaint();}
async function qAdd(){
  const g=id=>document.getElementById(id).value.trim(),question=g("qnew");
  if(!question){document.getElementById("qnew").focus();return;}
  await qapi.add({question,topic:g("qtopic"),ask_who:g("qwho"),what_to_ask:g("qask")});
  renderQuestions();
}
async function qCheck(id,outcome,extra){Q_ACT=null;await qapi.check(id,{outcome,...(extra||{})});qReload();}
async function qSaveAnswer(id){
  const answer=document.getElementById("qa-"+id).value.trim();
  if(!answer){alert("Write the answer first, or use 'Not yet' if you don't have it.");return;}
  Q_ACT=null;await qapi.check(id,{outcome:"answered",answer,answered_by:document.getElementById("qab-"+id).value.trim()});qReload();
}
async function qSave(id){
  const g=k=>document.getElementById(k+id),b={question:g("qe-q-").value.trim(),topic:g("qe-t-").value.trim(),ask_who:g("qe-w-").value.trim(),what_to_ask:g("qe-a-").value.trim()};
  if(!b.question){alert("A question can't be empty.");return;}
  const ans=g("qe-ans-");if(ans)b.answer=ans.value.trim();
  await qapi.upd(id,b);Q_OPEN=null;qReload();
}
async function qDel(id){if(!confirm("Delete this question for good? (Use 'No longer needed' to keep it as dropped.)"))return;await qapi.del(id);Q_OPEN=null;qReload();}

refreshNag();
switchDomain("work");
"""
