"""Client-side JavaScript for attachments: files, folders, links and pasted screenshots on
any task / chain step / project, the image viewer, and the chain's Files view."""

JS5 = r"""
// ---------- attachments
const ATT_INDEX={};
const ATT_LABEL={image:"Image",upload:"File",local:"File",url:"Link",obsidian:"Note",excel:"Excel"};
let FILES_T="all", LB=null;
const attKind=f=>f.kind==="local"&&f.is_dir?"Folder":(ATT_LABEL[f.kind]||"File");
const fileSrc=f=>`/api/attachments/${f.id}/file`;
function fileType(f){return f.kind==="image"?"image":(f.kind==="local"&&f.is_dir)?"folder":(f.kind==="url"||f.kind==="obsidian")?"url":"doc";}
function toast(msg){const t=document.createElement("div");t.className="toast";t.textContent=msg;document.body.appendChild(t);setTimeout(()=>t.remove(),2800);}
function indexFiles(d){
  (d.files||[]).forEach(f=>{f.key=`${f.src}:${f.id}`;ATT_INDEX[f.key]=f;});
  (d.trace||[]).forEach(t=>{if(t.file)t.file=ATT_INDEX[`attachment:${t.file.id}`]||t.file;if(t.files)t.files=t.files.map(f=>ATT_INDEX[`attachment:${f.id}`]||f);});
}

// one card per file / folder / link / screenshot
function fileCard(f,where){
  if(!f.key){f.src=f.src||"attachment";f.key=`${f.src}:${f.id}`;ATT_INDEX[f.key]=f;}
  const own=f.src==="attachment",k=f.key,renamed=f.filename&&f.name!==f.filename;
  const thumb=f.kind==="image"?`<img class="athumb" src="${fileSrc(f)}" loading="lazy" alt="${esc(f.name)}" onclick="viewImage('${k}')">`:`<div class="aicon" onclick="openAtt('${k}')">${esc(attKind(f).toUpperCase())}</div>`;
  const note=f.summary?`<div class="asum">${esc(f.summary)}</div>`:(own?`<a class="aadd" onclick="attNote('${k}')">+ add a comment</a>`:"");
  const acts=own?`<div class="aacts"><a onclick="attNote('${k}')">edit</a><a onclick="attToRes('${k}')">save to Resources</a><a class="dl" onclick="attDel('${k}')">delete</a></div>`:`<div class="aacts"><span class="hint">from a log entry${f.channel?" · "+esc(CHAN[f.channel]||f.channel):""}</span></div>`;
  return `<div class="acard">${thumb}<div class="ainfo"><div class="aname" title="${esc(f.filename||f.name)}" onclick="openAtt('${k}')">${esc(f.name)}</div>${renamed?`<div class="awhere">file: ${esc(f.filename)}</div>`:""}${note}${where?`<div class="awhere">${esc(f.block_title||"")} · ${when(f.created_at)}</div>`:""}${acts}</div></div>`;
}
const entryFiles=list=>(list&&list.length)?`<div class="attgrid one">${list.map(f=>{f.src=f.src||"attachment";f.key=f.key||`attachment:${f.id}`;ATT_INDEX[f.key]=f;return fileCard(f);}).join("")}</div>`:"";
// the attach box: drop zone + buttons + the cards for one item
function attBox(itemId,files,ctx){
  return `<div class="attbox" ondragover="event.preventDefault();this.classList.add('over')" ondragleave="this.classList.remove('over')" ondrop="attDrop(event,${itemId})">
    <div class="atthead"><b>Attachments</b><span class="hint">paste a screenshot (Ctrl+V), or drop files here</span>
      <span style="margin-left:auto;display:flex;gap:6px"><button class="btn sm" onclick="attPath(${itemId})">+ Path or link</button><button class="btn sm" onclick="document.getElementById('upl-${ctx}-${itemId}').click()">Upload…</button><input id="upl-${ctx}-${itemId}" type="file" multiple style="display:none" onchange="uploadFiles(${itemId},this.files);this.value=''"></span></div>
    <div class="attgrid">${files.length?files.map(f=>fileCard(f)).join(""):`<div class="hint">Nothing attached to this yet.</div>`}</div></div>`;
}
async function refreshAtts(id){
  const box=document.getElementById("atts");if(!box)return;
  const list=await fetch(`/api/items/${id}/attachments`).then(r=>r.json());
  const it=ITEMS.find(i=>i.id===id)||{};
  list.forEach(a=>{a.src="attachment";a.block_title=it.title||"";a.key=`attachment:${a.id}`;ATT_INDEX[a.key]=a;});
  box.innerHTML=attBox(id,list,"d");
}
function afterAttach(itemId){
  if(document.getElementById("drawer").classList.contains("open")&&CUR===itemId&&!CUR_BAU){refreshAtts(itemId);refreshEntries(itemId);}
  if(DOMAIN==="breakdown"&&CHAIN_ID)renderChain();
}

// adding
async function addAttachment(itemId,body){
  const r=await fetch(`/api/items/${itemId}/attachments`,{method:"POST",body:JSON.stringify(body)}).then(x=>x.json()).catch(()=>({error:"Couldn't reach the tracker."}));
  if(r.error){toast(r.error);return null;}
  return r;
}
function readB64(file){return new Promise((res,rej)=>{const fr=new FileReader();fr.onload=()=>res(fr.result.split(",")[1]);fr.onerror=rej;fr.readAsDataURL(file);});}
async function uploadFiles(itemId,fileList,entryId=0){
  const added=[];
  for(const f of fileList){
    if(f.size>30*1024*1024){toast(`${f.name} is over 30 MB. Attach it by path instead.`);continue;}
    const r=await addAttachment(itemId,{name:f.name||"file",mime:f.type,data:await readB64(f),entry_id:entryId});
    if(r)added.push(r);
  }
  afterAttach(itemId);
  if(entryId){if(added.length)toast("Attached to the entry");}
  else if(added.length===1)offerNote(added[0]);
  else if(added.length)toast(`${added.length} files attached`);
}
async function attPath(itemId,entryId=0){
  const v=await ask({title:"Attach a path or link",label:"A file or folder on this machine (in Finder: select it, then Option+Cmd+C to copy its path), or a web / Outlook / Slack link.",placeholder:"/Users/you/Documents/asset-inventory.xlsx   or   https://…",okLabel:"Attach"});
  if(!v)return;
  const r=await addAttachment(itemId,{value:v,entry_id:entryId});
  if(r){afterAttach(itemId);if(!entryId)offerNote(r);}
}
async function attDrop(e,itemId){
  e.preventDefault();e.currentTarget.classList.remove("over");
  if(e.dataTransfer.files&&e.dataTransfer.files.length){uploadFiles(itemId,e.dataTransfer.files);return;}
  const u=(e.dataTransfer.getData("text/uri-list")||e.dataTransfer.getData("text/plain")||"").trim();
  if(u){const r=await addAttachment(itemId,{value:u});if(r){afterAttach(itemId);offerNote(r);}}
}
// the name + comment form: both optional, the name defaults to the file name
function attForm({title,a,cancelLabel="Cancel"}){
  return new Promise(resolve=>{
    const root=document.createElement("div");
    root.innerHTML=`<div class="askscrim"></div><div class="askbox" role="dialog"><div class="asktitle">${esc(title)}</div><div class="asklabel">${esc(a.kind==="local"?"Path: "+a.value:(a.filename||a.name))}</div>
      <label class="flabel">Name <span class="hint">(optional, defaults to the file name)</span></label><input class="askin" value="${esc(a.name)}" placeholder="${esc(a.filename||a.name)}" autocomplete="off">
      <label class="flabel">Comment <span class="hint">(optional)</span></label><textarea class="askta" placeholder="What is this? Why does it matter?">${esc(a.summary||"")}</textarea>
      <div class="askrow"><button class="btn sm ghost askcancel">${esc(cancelLabel)}</button><button class="btn sm primary askok">Save</button></div></div>`;
    document.body.appendChild(root);
    const inp=root.querySelector(".askin"),ta=root.querySelector(".askta");inp.focus();inp.select();
    const done=v=>{document.removeEventListener("keydown",key,true);root.remove();resolve(v);};
    const ok=()=>done({name:inp.value.trim(),summary:ta.value.trim()});
    const key=e=>{if(e.key==="Escape"){e.stopPropagation();done(null);}else if(e.key==="Enter"&&(document.activeElement===inp||e.metaKey||e.ctrlKey)){e.preventDefault();ok();}};
    document.addEventListener("keydown",key,true);
    root.querySelector(".askok").onclick=ok;
    root.querySelector(".askcancel").onclick=()=>done(null);
    root.querySelector(".askscrim").onclick=()=>done(null);
  });
}
async function offerNote(a){
  const r=await attForm({title:"Attached",a,cancelLabel:"Keep as is"});
  if(r&&(r.name!==a.name||r.summary))await fetch(`/api/attachments/${a.id}`,{method:"PUT",body:JSON.stringify({name:r.name,summary:r.summary})});
  afterAttach(a.item_id);
}

// pasting a screenshot attaches it to whatever you're looking at
function attachTarget(){
  if(document.getElementById("drawer").classList.contains("open")){
    if(CUR_BAU||!CUR)return null;
    const it=ITEMS.find(i=>i.id===CUR);return {id:CUR,title:it?it.title:"this task"};
  }
  if(DOMAIN==="breakdown"&&CHAIN_ID&&CHAIN){
    if(CHAIN_VIEW==="chain"&&CHAIN_SEL){const b=CHAIN.blocks.find(x=>x.id===CHAIN_SEL);if(b)return {id:b.id,title:b.title};}
    return {id:CHAIN_ID,title:CHAIN.project.title};
  }
  return null;
}
function composerCtx(){
  const a=document.activeElement;
  if(!a||!a.closest)return null;
  if(a.closest(".logform"))return "p";
  if(a.closest(".addlog"))return "d";
  return null;
}
const shotName=(f,n)=>{
  const d=new Date(),ext=(f.type.split("/")[1]||"png").replace("jpeg","jpg").replace(/[^a-z0-9]/g,"");
  return `Screenshot ${isoToday()} ${String(d.getHours()).padStart(2,"0")}.${String(d.getMinutes()).padStart(2,"0")}${n?" ("+(n+1)+")":""}.${ext}`;
};
document.addEventListener("paste",async e=>{
  const imgs=[...((e.clipboardData&&e.clipboardData.items)||[])].filter(i=>i.kind==="file"&&i.type.startsWith("image/"));
  if(!imgs.length)return;
  const ctx=composerCtx();
  if(ctx){e.preventDefault();let n=0;for(const it of imgs){const f=it.getAsFile();await stageFile(ctx,shotName(f,n++),f);}return;}
  const target=attachTarget();if(!target)return;
  e.preventDefault();
  const added=[];
  for(const it of imgs){
    const f=it.getAsFile(),r=await addAttachment(target.id,{name:shotName(f,added.length),mime:f.type,data:await readB64(f)});
    if(r)added.push(r);
  }
  if(!added.length)return;
  toast(`Screenshot attached to “${trunc(target.title,40)}”`);
  afterAttach(target.id);
  if(added.length===1)offerNote(added[0]);
});

// acting on a card
function openAtt(key){
  const f=ATT_INDEX[key];if(!f)return;
  if(f.kind==="image")return viewImage(key);
  if(f.has_file)return window.open(fileSrc(f),"_blank");
  openLink(f.kind,encodeURIComponent(f.value));
}
async function attNote(key){
  const f=ATT_INDEX[key];if(!f)return;
  const r=await attForm({title:"Edit attachment",a:f});
  if(!r)return;
  await fetch(`/api/attachments/${f.id}`,{method:"PUT",body:JSON.stringify({name:r.name,summary:r.summary})});afterAttach(f.item_id);
}
async function attDel(key){
  const f=ATT_INDEX[key];if(!f||!confirm(`Delete “${f.name}”?${f.has_file?" The stored copy is removed too.":""}`))return;
  await fetch(`/api/attachments/${f.id}`,{method:"DELETE"});delete ATT_INDEX[key];afterAttach(f.item_id);
}
async function attToRes(key){
  const f=ATT_INDEX[key];if(!f)return;
  const kind=(f.kind==="image"||f.kind==="upload")?"url":f.kind;
  await fetch("/api/bookmarks",{method:"POST",body:JSON.stringify({title:f.summary||f.name,kind,value:f.has_file?fileSrc(f):f.value,note:"From: "+(f.block_title||""),labels:[]})});
  toast("Saved to Resources");
}

// image viewer: click a thumbnail, arrow keys to move, Esc to close
function viewImage(key){
  const f=ATT_INDEX[key];if(!f)return;
  const pool=(CHAIN&&CHAIN.files.some(x=>x.key===key))?CHAIN.files:Object.values(ATT_INDEX).filter(x=>x.item_id===f.item_id);
  const imgs=pool.filter(x=>x.kind==="image");
  LB={imgs,i:Math.max(0,imgs.findIndex(x=>x.key===key))};lbPaint();
}
function lbPaint(){
  let root=document.getElementById("lb");
  if(!root){root=document.createElement("div");root.id="lb";root.className="lbwrap";document.body.appendChild(root);document.addEventListener("keydown",lbKey,true);}
  const f=LB.imgs[LB.i];
  root.innerHTML=`<span class="lbnav" style="left:14px" onclick="lbGo(-1)">‹</span><img src="${fileSrc(f)}" alt="${esc(f.name)}"><span class="lbnav" style="right:14px" onclick="lbGo(1)">›</span><div class="lbcap"><b>${esc(f.summary||f.name)}</b><br>${esc(f.block_title||"")} · ${when(f.created_at)} · ${LB.i+1} of ${LB.imgs.length}<br><a href="${fileSrc(f)}" target="_blank" style="color:var(--accent)">open original</a> · Esc to close</div>`;
  root.onclick=e=>{if(e.target===root)lbClose();};
}
function lbGo(n){if(!LB||!LB.imgs.length)return;LB.i=(LB.i+n+LB.imgs.length)%LB.imgs.length;lbPaint();}
function lbClose(){const r=document.getElementById("lb");if(r)r.remove();document.removeEventListener("keydown",lbKey,true);LB=null;}
function lbKey(e){if(e.key==="Escape"){e.stopPropagation();lbClose();}else if(e.key==="ArrowLeft"){e.stopPropagation();lbGo(-1);}else if(e.key==="ArrowRight"){e.stopPropagation();lbGo(1);}}

// ---------- attaching while writing a log entry: stage files, they attach to the entry when you log it
const STG={};
const ctxId=ctx=>ctx==="p"?CHAIN_SEL:CUR;
const stagedItems=ctx=>{const id=ctxId(ctx);return (STG[ctx]&&STG[ctx].id===id)?STG[ctx].items:[];};
function stagedFor(ctx,id){if(!STG[ctx]||STG[ctx].id!==id)STG[ctx]={id,items:[]};return STG[ctx];}
async function stageFile(ctx,name,file){
  const id=ctxId(ctx);if(!id)return;
  if(file.size>30*1024*1024){toast(`${file.name} is over 30 MB. Attach it by path instead.`);return;}
  stagedFor(ctx,id).items.push({type:"file",name,mime:file.type,data:await readB64(file)});
  renderStaged(ctx);
}
function renderStaged(ctx){
  const box=document.getElementById("stg-"+ctx);if(!box)return;
  box.innerHTML=stagedItems(ctx).map((s,i)=>`<span class="stg">${(s.type==="file"&&s.mime.startsWith("image/"))?`<img src="data:${s.mime};base64,${s.data}" alt="">`:""}<span>${esc(s.type==="file"?s.name:trunc(s.value,40))}</span><a onclick="unstage('${ctx}',${i})">×</a></span>`).join("");
}
function unstage(ctx,i){stagedItems(ctx).splice(i,1);renderStaged(ctx);}
const ATTACH_CHOICES=[{id:"file",title:"Upload a file or screenshot…",hint:"copied into the tracker"},{id:"path",title:"A path or link…",hint:"folder, big file, email or Slack link"}];
async function stagePick(ctx){
  const r=await pick({title:"Attach to this log entry",placeholder:"Choose…",options:ATTACH_CHOICES});
  if(!r)return;
  if(r.id==="file"){const inp=document.createElement("input");inp.type="file";inp.multiple=true;inp.onchange=async()=>{for(const f of inp.files)await stageFile(ctx,f.name,f);};inp.click();return;}
  const v=await ask({title:"Path or link",label:"A file or folder on this machine, or a web / Outlook / Slack link.",placeholder:"/Users/you/Documents/file.xlsx   or   https://…",okLabel:"Add"});
  const id=ctxId(ctx);
  if(v&&id){stagedFor(ctx,id).items.push({type:"value",value:v});renderStaged(ctx);}
}
async function uploadStaged(ctx,itemId,entryId){
  const items=[...stagedItems(ctx)];STG[ctx]=null;
  for(const s of items)await addAttachment(itemId,s.type==="file"?{name:s.name,mime:s.mime,data:s.data,entry_id:entryId}:{value:s.value,entry_id:entryId});
  renderStaged(ctx);
}
// attach to an entry that already exists
async function entryAttach(itemId,entryId){
  const r=await pick({title:"Attach to this entry",placeholder:"Choose…",options:ATTACH_CHOICES});
  if(!r)return;
  if(r.id==="file"){const inp=document.createElement("input");inp.type="file";inp.multiple=true;inp.onchange=()=>uploadFiles(itemId,inp.files,entryId);inp.click();return;}
  attPath(itemId,entryId);
}

// the chain's Files view: everything attached anywhere on the chain, grouped by step
function filesHTML(d){
  const types=[["all","All"],["image","Images"],["doc","Files"],["folder","Folders"],["url","Links"]];
  const n=k=>d.files.filter(f=>k==="all"||fileType(f)===k).length;
  const chips=`<div class="filterbar" style="padding:0 0 12px">${types.map(([k,l])=>`<button class="fchip ${FILES_T===k?'on':''}" onclick="FILES_T='${k}';paintChain()">${l} ${n(k)}</button>`).join("")}</div>`;
  const title={};d.blocks.forEach(b=>title[b.id]=b.title);
  const groups=d.blocks.map(b=>({id:b.id,files:d.files.filter(f=>f.item_id===b.id&&(FILES_T==="all"||fileType(f)===FILES_T))})).filter(g=>g.files.length);
  const proj=d.files.filter(f=>f.item_id===d.project.id&&f.src==="attachment");
  return attBox(d.project.id,proj,"f").replace("<b>Attachments</b>",`<b>On the whole chain</b>`)
    +`<div style="height:14px"></div>`+chips
    +(groups.length?groups.map(g=>`<div class="bdgroup" style="cursor:default"><a onclick="CHAIN_VIEW='chain';CHAIN_SEL=${g.id};ADD_AFTER=null;paintChain()" style="color:var(--accent);cursor:pointer">${esc(title[g.id])}</a></div><div class="attgrid" style="margin-bottom:14px">${g.files.map(f=>fileCard(f,true)).join("")}</div>`).join(""):`<div class="hint">Nothing is attached to the steps yet. Select a step, then paste a screenshot (Ctrl+V), drop a file, or add a path or link.</div>`);
}

// ---------- distribution lists (People)
function refreshDlBox(id){
  const box=document.getElementById("dlbox");if(!box)return;
  const it=ITEMS.find(i=>i.id===id);if(!it)return;
  const isDl=it.work_type==="dl";
  const rel=DLM.filter(m=>isDl?m.dl_id===id:m.person_id===id).map(m=>ITEMS.find(i=>i.id===(isDl?m.person_id:m.dl_id))).filter(Boolean);
  box.innerHTML=(rel.length?rel.map(o=>`<div class="dlrow"><span class="name" onclick="openDrawer(${o.id})">${isDl?"":"✉ "}${esc(o.title)}</span>${!isDl&&o.notes?`<span class="hint">${esc(trunc(o.notes,50))}</span>`:""}<span class="x" style="color:var(--faint);cursor:pointer" onclick="dlToggle(${isDl?id:o.id},${isDl?o.id:id},false)">remove</span></div>`).join("")
    :`<div class="hint">${isDl?"No one tagged yet.":"Not on any list yet."}</div>`)
    +`<button class="btn sm" style="margin-top:6px" onclick="dlAdd(${id})">${isDl?"＋ Tag a person":"＋ Add to a list"}</button>`;
}
async function dlToggle(dl,person,on){
  DLM=await fetch("/api/dl_members",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({dl_id:dl,person_id:person,on})}).then(r=>r.json());
  refreshDlBox(CUR);if(DOMAIN==="people")render();
}
async function dlAdd(id){
  const it=ITEMS.find(i=>i.id===id),isDl=it.work_type==="dl";
  const have=new Set(DLM.filter(m=>isDl?m.dl_id===id:m.person_id===id).map(m=>isDl?m.person_id:m.dl_id));
  const options=ITEMS.filter(i=>i.domain==="people"&&(i.work_type==="dl")!==isDl&&!have.has(i.id)).map(i=>({id:i.id,title:i.title,hint:i.notes?trunc(i.notes,40):""}));
  if(!options.length){alert(isDl?"No more people to tag. Add them in People first.":"No distribution lists yet. Use ＋ Distribution list in People.");return;}
  const r=await pick({title:isDl?"Who is on this list?":"Which list is “"+trunc(it.title,30)+"” on?",placeholder:"Search",options});
  if(!r)return;
  dlToggle(isDl?id:r.id,isDl?r.id:id,true);
}
"""
