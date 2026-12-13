"""Stylesheet for the tracker page. Exported as a single CSS string."""

CSS = r"""
:root{
  --bg:#0B0E14; --surface:#0F141C; --surface-2:#151C28; --line:#222B3A;
  --ink:#C6D0E0; --muted:#7C8AA0; --faint:#505C72;
  --accent:#56D364; --accent-soft:#13241A; --cyan:#56D4DD;
  --p2:#FF7B72; --p2-bg:#2A1614; --p3:#E3B341; --p3-bg:#241D0F; --p4:#6CB6FF; --p4-bg:#0F1F2E;
  --learn:#7EE787; --learn-bg:#12231A; --done:#5A6472;
  --mono:"SF Mono",SFMono-Regular,ui-monospace,"JetBrains Mono","Cascadia Code",Menlo,Consolas,"DejaVu Sans Mono",monospace;
  --sans:var(--mono);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:radial-gradient(1200px 400px at 50% -120px, rgba(86,211,100,.045), transparent 70%), var(--bg);color:var(--ink);font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased}
button{font-family:inherit;cursor:pointer}
input,select,textarea{font-family:inherit;font-size:14px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:7px;padding:7px 9px}
input:focus,select:focus,textarea:focus,button:focus-visible,[contenteditable]:focus{outline:2px solid var(--accent);outline-offset:1px}

header{display:flex;align-items:center;gap:16px;padding:14px 22px;border-bottom:1px solid var(--line);background:var(--surface);position:sticky;top:0;z-index:10}
.brand{font-family:var(--mono);display:flex;align-items:center;gap:0;font-weight:500}
.brand .path{color:var(--cyan)} .brand .sym{color:var(--accent);margin:0 2px 0 4px}
.brand .cur{display:inline-block;width:8px;height:15px;background:var(--accent);margin-left:3px;vertical-align:middle}
@media (prefers-reduced-motion:no-preference){.brand .cur{animation:blink 1.1s step-end infinite}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0}}
.tabs{display:flex;gap:2px;background:var(--surface-2);padding:3px;border-radius:9px}
.tab{border:0;background:transparent;color:var(--muted);padding:6px 15px;border-radius:7px;font-weight:500;font-family:var(--mono)}
.tab.active{background:var(--surface);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.06)}
.spacer{flex:1}
.search{display:flex;align-items:center;gap:6px;background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:0 10px;margin-right:4px}
.search .pre{color:var(--faint)}
.search input{border:0;background:transparent;padding:7px 2px;width:170px;font-size:13px}
.search input:focus{outline:none}
.hbtn{border:1px solid var(--line);background:var(--surface);color:var(--muted);padding:7px 12px;border-radius:8px;font-weight:500;font-size:13px}
.hbtn:hover{border-color:var(--accent);color:var(--ink)}

.capture{display:flex;gap:8px;padding:14px 22px 6px;align-items:center}
.capture input{flex:1;font-size:15px;padding:10px 13px}
.capture select{padding:10px 11px}
.btn{border:1px solid var(--line);background:var(--surface);color:var(--ink);padding:9px 14px;border-radius:8px;font-weight:500}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#06140A}
.btn.ghost{border-color:transparent;color:var(--muted);padding:6px 8px}
.btn.sm{padding:5px 10px;font-size:12px}
.btn:hover{border-color:var(--accent)}
.del{color:var(--p2);border-color:var(--p2)}

.filterbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 22px 10px}
.filterbar .lbl{font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.06em;margin-right:2px}
.fchip{font-size:12px;font-family:var(--mono);padding:3px 9px;border-radius:20px;border:1px solid var(--line);background:var(--surface);color:var(--muted)}
.fchip.on{background:var(--accent);border-color:var(--accent);color:#06140A}
.fchip.ex{background:var(--p2-bg);border-color:var(--p2);color:var(--p2)}
.filterbar select{padding:3px 8px;font-size:12px}
.stepbadge{cursor:pointer}.stepbadge:hover{border-color:var(--accent);color:var(--accent)}
.ms{position:relative;display:inline-flex;align-items:center;gap:6px;margin-right:10px}
.msbtn{font-size:12px;padding:4px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--text);max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.msbtn.on{border-color:var(--accent);color:var(--accent)}
.msbtn .car{color:var(--faint);font-size:10px}
.mspop{position:absolute;top:calc(100% + 6px);left:0;z-index:80;width:310px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:0 14px 40px rgba(0,0,0,.5);overflow:hidden}
.mssearch{display:block;width:calc(100% - 20px);margin:10px;padding:8px 10px;font-size:13px}
.mslist{max-height:260px;overflow:auto;border-top:1px solid var(--line)}
.msrow{display:flex;align-items:center;gap:10px;padding:8px 12px;cursor:pointer;font-size:13px}
.msrow:hover{background:rgba(255,255,255,.05)}
.msbox{width:18px;height:18px;border:1px solid var(--line);border-radius:5px;display:inline-flex;align-items:center;justify-content:center;font-size:12px;flex:none}
.msrow.inc .msbox{background:var(--accent);border-color:var(--accent);color:#06140A}
.msrow.exc .msbox{border-color:var(--p2);color:var(--p2)}
.msrow.exc .msl{text-decoration:line-through;color:var(--p2)}
.msl{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.msn{color:var(--faint);font-size:12px}
.msx{display:none;font-size:11px;padding:2px 8px;border-radius:6px;border:1px solid var(--p2);color:var(--p2);background:transparent}
.msrow:hover .msx,.msrow.exc .msx{display:inline-block}
.msnone{padding:12px;color:var(--faint);font-size:12px}
.msfoot{display:flex;justify-content:space-between;gap:8px;padding:8px 12px;border-top:1px solid var(--line);font-size:11px;color:var(--faint)}
.msfoot a{cursor:pointer;margin-left:8px}.msfoot a.done{color:var(--accent)}

main{padding:6px 22px 80px}

/* stats strip */
.stats{display:flex;gap:10px;margin-bottom:14px;flex-wrap:wrap}
.stat{flex:1;min-width:120px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:11px 13px}
.stat .n{font-family:var(--mono);font-size:22px;font-weight:600}
.stat .l{color:var(--muted);font-size:12px;margin-top:2px}
.stat.warn .n{color:var(--p2)}
.stat.good .n{color:var(--accent)}

/* board */
.vswitch{display:inline-flex;gap:2px;background:var(--surface-2);padding:3px;border-radius:8px;margin:0 0 14px}
.vbtn{border:0;background:transparent;color:var(--muted);font-family:var(--mono);padding:6px 16px;border-radius:6px;font-size:13px}
.vbtn.on{background:var(--bg);color:var(--accent)}
.vbtn:hover{color:var(--ink)}
.board{display:flex;gap:14px;align-items:flex-start;overflow-x:auto;padding-bottom:8px}
.col{flex:1;min-width:236px;background:var(--surface-2);border:1px solid var(--line);border-radius:12px;padding:10px}
.col h3{margin:2px 4px 10px;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);display:flex;justify-content:space-between}
.col h3 .count{color:var(--faint);font-family:var(--mono)}
.col.dragover{outline:1px dashed var(--accent);outline-offset:-3px;background:var(--accent-soft)}

.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:11px 12px;margin-bottom:9px;transition:border-color .12s,box-shadow .12s;cursor:pointer}
.card:hover{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent-soft)}
.card.run{border-color:var(--accent)}
.card .title{font-weight:500;word-break:break-word}
.card .meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;align-items:center}
.pill{font-size:11px;font-family:var(--mono);padding:2px 7px;border-radius:20px;border:1px solid transparent;white-space:nowrap}
.pill.p2{color:var(--p2);background:var(--p2-bg)} .pill.p3{color:var(--p3);background:var(--p3-bg)} .pill.p4{color:var(--p4);background:var(--p4-bg)}
.pill.src{color:var(--muted);background:var(--surface-2);border-color:var(--line)}
.pill.due{color:var(--muted);background:var(--surface-2);border-color:var(--line)}
.pill.due.over{color:var(--p2);background:var(--p2-bg)}
.pill.who{color:var(--cyan);background:var(--p4-bg)}
.pill.lab{color:var(--ink);background:var(--surface-2);border-color:var(--line);cursor:pointer}
.pill.dl{color:var(--cyan);border-color:var(--line);cursor:pointer}
.pill.dl:hover{border-color:var(--cyan)}
.dlrow{display:flex;align-items:center;gap:8px;padding:5px 0}
.dlrow .name{flex:1;color:var(--accent);cursor:pointer}
.pill.lab:hover{border-color:var(--accent);color:var(--accent)}
.pill.stale{color:var(--p3);background:transparent;border-color:var(--p3)}
.pill.wait{color:var(--cyan);background:var(--p4-bg);border-color:transparent}
/* work-type pills */
.pill.wt-bau{color:var(--cyan);background:var(--p4-bg);border-color:transparent}
.card.bau-card{border-left:2px solid var(--cyan)}
.bau-inbox{margin-top:6px;border-top:1px dashed var(--line);padding-top:8px}
.bau-inbox-h{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--cyan);cursor:pointer;padding:4px 2px;border-radius:6px}
.bau-inbox-h:hover{color:var(--ink)}
.bau-inbox-h .count{color:var(--faint);font-family:var(--mono);text-transform:none;letter-spacing:0;font-weight:400}
.card.bau-card.soon{border-left-color:var(--p2)}
.trow2.soonrow{border-color:var(--p2)}
.card.bau-card .bau-line{display:flex;align-items:center;gap:9px}
.card.bau-card .cad{font-size:11px;font-family:var(--mono);color:var(--faint);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card.bau-card .bau-check{width:22px;height:22px;flex:0 0 auto}
.pill.wt-meeting{color:#7EE0C3;background:rgba(126,224,195,.10);border-color:transparent}
.pill.wt-adhoc{color:#D2A8FF;background:rgba(210,168,255,.10);border-color:transparent}
.pill.wt-automation{color:var(--accent);background:var(--accent-soft)}
.pill.wt-initiative{color:var(--p3);background:var(--p3-bg)}
.pill.wt-extra{color:var(--p4);background:var(--p4-bg)}
.hint{display:inline-flex;gap:4px;align-items:center;font-size:11px;color:var(--faint);font-family:var(--mono)}

.timer{display:flex;align-items:center;gap:7px;margin-top:10px;padding-top:9px;border-top:1px dashed var(--line)}
.timer .t{font-family:var(--mono);font-size:13px;font-variant-numeric:tabular-nums;color:var(--ink)}
.timer .t.idle{color:var(--faint)}
.dot{width:7px;height:7px;border-radius:50%;background:var(--faint)}
.run .dot{background:var(--accent)}
@media (prefers-reduced-motion:no-preference){.run .dot{animation:pulse 1.4s ease-in-out infinite}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.tbtn{margin-left:auto;border:1px solid var(--line);background:var(--surface);border-radius:7px;padding:4px 10px;font-size:12px;font-weight:500;color:var(--muted)}
.run .tbtn{color:var(--accent);border-color:var(--accent)}
.move{display:flex;flex-wrap:wrap;gap:4px;margin-top:9px;min-width:0}
.move select{flex:1 1 100%;min-width:0;padding:5px 7px;font-size:12px;color:var(--muted);cursor:pointer}
.move .btn{flex:1 1 0;min-width:0;padding:4px 6px;font-size:12px;white-space:nowrap;text-align:center}
.card{min-width:0;overflow:hidden}

/* attention strip */
.attn{margin:0 0 14px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:12px 14px}
.attn h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600;display:flex;gap:8px;align-items:center}
.attn h3 .count{font-family:var(--mono);color:var(--faint)}
.attn .chips{display:flex;flex-wrap:wrap;gap:8px}
.ac{display:flex;gap:8px;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px 10px;cursor:pointer;background:var(--bg)}
.ac:hover{border-color:var(--accent)}
.ac.over{border-color:var(--p2)}
.ac .d{font-family:var(--mono);font-size:11px;color:var(--p3)}
.ac.over .d{color:var(--p2)}

/* panels / learning */
.lwrap{display:grid;grid-template-columns:1fr 1.3fr;gap:18px;align-items:start}
@media (max-width:840px){.lwrap{grid-template-columns:1fr}}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px}
.panel h2{margin:0 0 14px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600}
.stat-row{display:flex;gap:18px;margin-bottom:18px}
.stat-row .stat{background:none;border:0;padding:0}
.bar{margin-bottom:11px}
.bar .lab{display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px}
.bar .lab span{font-family:var(--mono);color:var(--muted);font-size:12px}
.bar .track{height:7px;background:var(--surface-2);border-radius:5px;overflow:hidden}
.bar .fill{height:100%;background:var(--learn);border-radius:5px}
.sess{border-bottom:1px solid var(--line);padding:11px 0}
.sess:last-child{border-bottom:0}
.sess .top{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.sess .tk{color:var(--muted);font-size:13px;margin-top:3px;cursor:text}
.sess .row2{display:flex;gap:8px;align-items:center;margin-top:8px}
.tag{font-size:11px;font-family:var(--mono);color:var(--learn);background:var(--learn-bg);padding:2px 7px;border-radius:20px}
.empty{color:var(--faint);padding:18px 4px;font-size:13px}

/* drawer */
.scrim{position:fixed;inset:0;background:rgba(0,0,0,.35);display:none;z-index:50}
.scrim.open{display:block}
.drawer{position:fixed;top:50%;left:50%;width:640px;max-width:94vw;max-height:88vh;background:var(--surface);border:1px solid var(--line);border-radius:14px;z-index:60;transform:translate(-50%,-47%);opacity:0;pointer-events:none;transition:opacity .16s ease,transform .16s ease;overflow-y:auto;box-shadow:0 30px 90px rgba(0,0,0,.6)}
.drawer.open{opacity:1;transform:translate(-50%,-50%);pointer-events:auto}
@media (prefers-reduced-motion:reduce){.drawer{transition:none}}
.dhead{display:flex;align-items:center;justify-content:space-between;padding:16px 18px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--surface);z-index:2}
.dbody{padding:18px}
.field{margin-bottom:14px}
.field label{display:block;font-size:12px;color:var(--muted);margin-bottom:5px}
.field input,.field select,.field textarea{width:100%}
.field textarea{min-height:64px;resize:vertical}
.check{display:flex;align-items:center;gap:8px}
.check input{width:auto}
.sec{margin-top:22px;padding-top:16px;border-top:1px solid var(--line)}
.sec h4{margin:0 0 12px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.tagbox{display:flex;flex-wrap:wrap;gap:6px;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px;background:var(--surface)}
.tagbox .lab{font-size:12px;font-family:var(--mono);background:var(--surface-2);border:1px solid var(--line);border-radius:20px;padding:2px 6px 2px 9px;display:inline-flex;align-items:center;gap:6px}
.tagbox .lab b{cursor:pointer;color:var(--faint);font-weight:600}
.tagbox input{border:0;outline:0;flex:1;min-width:90px;padding:3px}

/* activity log */
.logentry{border:1px solid var(--line);border-radius:9px;padding:9px 11px;margin-bottom:9px;background:var(--bg)}
.logentry .when{font-size:11px;font-family:var(--mono);color:var(--faint);margin-bottom:5px;display:flex;justify-content:space-between;align-items:center}
.logentry .when .acts{display:flex;gap:8px}
.logentry .when a{color:var(--accent);cursor:pointer}
.logentry .when a.dl{color:var(--p2)}
.logentry .txt{white-space:pre-wrap;word-break:break-word}
.logentry .att{margin-top:7px;display:inline-flex;gap:6px;align-items:center;font-size:12px;border:1px solid var(--line);border-radius:7px;padding:4px 8px;background:var(--surface)}
.logentry .att .k{font-size:10px;text-transform:uppercase;color:var(--faint);border:1px solid var(--line);border-radius:4px;padding:0 4px}
.logentry .att a{color:var(--accent);cursor:pointer;word-break:break-all}
.addlog{display:flex;flex-direction:column;gap:8px}
.addlog textarea{width:100%;min-height:56px}
.addlog .arow{display:flex;gap:6px;flex-wrap:wrap}
.addlog .arow select{width:auto}
.addlog .arow input{flex:1;min-width:120px}

/* links + connections */
.linkrow{display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line)}
.linkrow:last-of-type{border-bottom:0}
.linkrow .kind{font-size:10px;font-family:var(--mono);text-transform:uppercase;color:var(--faint);border:1px solid var(--line);border-radius:5px;padding:1px 5px}
.linkrow .name{flex:1 1 45%;min-width:140px;color:var(--accent);cursor:pointer;overflow-wrap:anywhere}
.linkrow .hint{flex:0 1 auto;min-width:0;overflow-wrap:anywhere}
.linkrow .name:hover{text-decoration:underline}
.linkrow .x{color:var(--faint);cursor:pointer}
.linkrow .clab{color:var(--faint);cursor:pointer;font-size:11px;white-space:nowrap}
.linkrow .clab:hover{color:var(--accent)}
.lsub{font-size:11px;color:var(--faint);font-family:var(--mono);word-break:break-all;margin-top:2px}
.addlink{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
.addlink select{width:auto}
.addlink input{flex:1;min-width:120px}
.connres{position:absolute;left:0;right:0;top:100%;background:var(--surface);border:1px solid var(--line);border-radius:8px;margin-top:4px;z-index:5;display:none;max-height:230px;overflow:auto;box-shadow:0 12px 30px rgba(0,0,0,.5)}
.connopt{padding:8px 10px;cursor:pointer;display:flex;gap:8px;align-items:center;border-bottom:1px solid var(--line)}
.connopt:last-child{border-bottom:0}
.connopt:hover{background:var(--surface-2)}

/* tree */
.tree{font-family:var(--mono);font-size:13.5px;line-height:1.95;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;overflow-x:auto}
.troot{color:var(--cyan);margin-bottom:4px}
.trow{display:flex;align-items:center;gap:8px;border-radius:6px;padding:1px 6px;cursor:pointer;white-space:nowrap}
.trow:hover{background:var(--surface-2)}
.tcaret{color:var(--accent);width:11px;display:inline-block;text-align:center}
.tname{color:var(--accent)}
.tcount{color:var(--faint)}
.tfile{color:var(--ink)}
.tstatus{color:var(--muted);font-size:11px;margin-left:auto;border:1px solid var(--line);border-radius:5px;padding:0 6px}

/* today planner */
.tsection h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600;display:flex;gap:8px;align-items:center}
.tsection h3 .count{font-family:var(--mono);color:var(--faint)}
.trow2{display:flex;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:10px 12px;margin-bottom:8px;cursor:pointer}
.trow2:hover{border-color:var(--accent)}
.trow2 .ti{flex:1}
.today-empty{color:var(--faint);border:1px dashed var(--line);border-radius:10px;padding:28px;text-align:center}
.plan-nav{display:flex;align-items:center;gap:10px;margin-bottom:16px}
.plan-date{font-weight:600;font-size:16px;display:flex;flex-direction:column;line-height:1.15}
.plan-date span{color:var(--faint);font-family:var(--mono);font-size:12px;font-weight:400}

/* BAU tab */
.bau-summary{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 15px;margin-bottom:14px;display:flex;align-items:center;gap:14px}
.bau-summary .big{font-family:var(--mono);font-size:22px;font-weight:600;color:var(--accent)}
.bau-summary .sub{color:var(--muted);font-size:13px}
.bau-group{background:var(--surface-2);border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:14px}
.bau-group h3{margin:0 0 10px;font-size:13px;font-weight:600;display:flex;justify-content:space-between;align-items:center;color:var(--ink)}
.bau-group h3 .prog{font-family:var(--mono);font-size:12px;color:var(--muted)}
.bau-task{display:flex;align-items:center;gap:12px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:8px}
.bau-task:last-child{margin-bottom:0}
.bau-check{width:24px;height:24px;border-radius:7px;border:1.5px solid var(--line);background:var(--bg);display:flex;align-items:center;justify-content:center;cursor:pointer;flex:0 0 auto;font-size:14px;color:transparent}
.bau-check.on{background:var(--accent);border-color:var(--accent);color:#06140A}
.bau-task .bt{flex:1;min-width:0}
.bau-task .bt .tt{font-weight:500}
.bau-task .bt .cad{font-size:11px;font-family:var(--mono);color:var(--faint);margin-top:2px}
.bau-streak{display:flex;gap:4px;align-items:center;flex:0 0 auto}
.sdot{width:9px;height:9px;border-radius:50%;background:var(--surface-2);border:1px solid var(--line)}
.sdot.on{background:var(--accent);border-color:var(--accent)}
.sdot.cur{box-shadow:0 0 0 2px var(--accent-soft)}
.bau-del{color:var(--faint);cursor:pointer;font-size:12px;flex:0 0 auto}
.bau-del:hover{color:var(--p2)}
.bau-form{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px}
.bau-form .row{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.bau-form .row > *{flex:1;min-width:120px}

/* timeline */
.tl-controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:16px}
.tl-controls select{padding:5px 9px;font-size:13px}
.tl-controls .sp{flex:1}
.tl-day{margin-bottom:20px}
.tl-day .date{font-size:12px;font-family:var(--mono);color:var(--cyan);text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid var(--line)}
.tl-ev{display:flex;gap:11px;padding:9px 2px;align-items:flex-start}
.tl-ev .tl-time{font-family:var(--mono);font-size:11px;color:var(--faint);flex:0 0 46px;padding-top:2px}
.tl-ev .tl-body{flex:1;min-width:0}
.tl-ev .tl-t{font-weight:500;word-break:break-word}
.tl-ev .tl-sub{font-size:12px;color:var(--muted);margin-top:2px;word-break:break-word}
.tl-ev .tl-badge{font-size:10px;font-family:var(--mono);text-transform:uppercase;border-radius:5px;padding:1px 6px;flex:0 0 auto;margin-top:2px}
.tl-badge.done{color:var(--accent);background:var(--accent-soft)}
.tl-badge.log{color:var(--muted);background:var(--surface-2);border:1px solid var(--line)}
.tl-badge.bau{color:var(--cyan);background:var(--p4-bg)}
.tl-ev .tl-att{font-size:11px;color:var(--accent);cursor:pointer;margin-top:3px;display:inline-block}

/* command palette */
.cmdk-scrim{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;z-index:80}
.cmdk-scrim.open{display:block}
.cmdk{position:fixed;left:50%;top:90px;transform:translateX(-50%);width:560px;max-width:92vw;background:var(--surface);border:1px solid var(--line);border-radius:12px;z-index:90;display:none;overflow:hidden;box-shadow:0 24px 70px rgba(0,0,0,.55)}
.cmdk.open{display:block}
.cmdk .q{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--line)}
.cmdk .q .ps{color:var(--accent)}
.cmdk .q input{flex:1;border:0;background:transparent;font-size:15px;font-family:var(--mono);color:var(--ink)}
.cmdk .q input:focus{outline:none}
.cmdk .res{max-height:340px;overflow-y:auto;padding:6px}
.cmdk .crow{display:flex;align-items:center;gap:10px;padding:9px 11px;border-radius:8px;cursor:pointer}
.cmdk .crow .k{font-size:10px;font-family:var(--mono);color:var(--faint);border:1px solid var(--line);border-radius:5px;padding:1px 5px;text-transform:uppercase}
.cmdk .crow .h{margin-left:auto;color:var(--faint);font-size:11px}
.cmdk .crow.sel{background:var(--accent-soft)}
.cmdk .crow.sel .lbl{color:var(--accent)}
.qnag{display:none;align-items:center;gap:12px;padding:10px 22px;background:var(--p3-bg);border-bottom:1px solid var(--p3);color:var(--p3);font-size:13px}
.qnag.show{display:flex}
.qnag .qtxt{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qnag .qtxt b{color:var(--ink);font-weight:500}
.tab .qbadge{display:none;margin-left:6px;background:var(--p3);color:#1a1405;border-radius:9px;padding:0 6px;font-size:11px;font-weight:600}
.tab .qbadge.show{display:inline-block}
.qform{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.qform .wide{grid-column:1/-1}
.qform textarea{min-height:52px;resize:vertical}
.qrow{border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:11px 13px;margin-bottom:9px}
.qrow.due{border-color:var(--p3)}
.qrow.ans{border-left:3px solid var(--accent)}
.qrow .qt{font-weight:500;cursor:pointer;line-height:1.4}
.qrow .qt:hover{color:var(--accent)}
.qrow .qmeta{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px;align-items:center}
.qrow .qask{color:var(--muted);font-size:12px;margin-top:6px;white-space:pre-wrap}
.qrow .qanswer{margin-top:8px;padding:8px 10px;background:var(--accent-soft);border-radius:7px;white-space:pre-wrap;font-size:13px}
.qrow .qanswer small{display:block;color:var(--muted);margin-top:5px}
.qrow .qacts{display:flex;gap:6px;flex-wrap:wrap;margin-top:9px;align-items:center}
.qrow .qpanel{margin-top:9px;padding:10px;background:var(--surface-2);border-radius:8px;display:flex;flex-direction:column;gap:8px}
.qrow .qpanel textarea,.qrow .qpanel input{width:100%}
.qrow .qpanel .row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.pill.st-asked{color:var(--cyan);background:var(--p4-bg)}
.pill.st-answered{color:var(--accent);background:var(--accent-soft)}
.pill.st-dropped{color:var(--faint);background:var(--surface-2)}
.pill.boss{color:var(--p2);background:var(--p2-bg);cursor:pointer}
.pill.ws{color:var(--cyan);background:transparent;border-color:var(--line)}
.pill.wt-project{color:var(--accent);background:var(--accent-soft)}
.prow{flex-wrap:wrap}
.prow.bossrow{border-color:var(--p2)}
.prow .pmain{flex:1;min-width:200px}
.prow .ptitle{line-height:1.35}
.prow .pcrumb{color:var(--faint);font-size:12px;margin-top:2px}
.prow .preason{color:var(--p3);font-size:12px;margin-top:3px}
.prow .pout{color:var(--accent);font-size:12px;margin-top:3px}
.pushpanel{margin:-4px 0 10px;padding:10px 12px;background:var(--surface-2);border:1px solid var(--line);border-radius:9px;display:flex;flex-direction:column;gap:8px}
.pushpanel .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.pushpanel input[type=text],.pushpanel input:not([type]){width:100%}
.carried{margin:0 0 14px;border:1px solid var(--p3);border-radius:12px;background:var(--p3-bg);padding:12px 14px}
.carried h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--p3);font-weight:600;display:flex;gap:8px;align-items:center}
.carried .sub{color:var(--muted);font-size:12px;margin:-4px 0 10px}
.pullchip{max-width:420px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bdws{border:1px solid var(--line);border-radius:12px;background:var(--surface);margin-bottom:12px;padding:6px 14px}
.bdws>.bdhead{display:flex;align-items:center;gap:10px;padding:8px 0;cursor:pointer;font-weight:600}
.bdws>.bdhead .meta2{color:var(--faint);font-weight:400;font-size:12px;font-family:var(--mono)}
.bdrow{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--surface-2)}
.bdrow .chev{width:16px;color:var(--faint);cursor:pointer;flex:0 0 auto;font-size:11px}
.bdrow .tt{flex:1;min-width:0;cursor:pointer}
.bdrow .tt:hover{color:var(--accent)}
.bdrow.done .tt{text-decoration:line-through;color:var(--faint)}
.pbar{display:inline-block;width:90px;height:5px;border-radius:3px;background:var(--surface-2);flex:0 0 auto;overflow:hidden}
.pbar i{display:block;height:5px;background:var(--accent)}
.bdgroup{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em;padding:8px 0 2px;cursor:pointer}
.bdtools{display:flex;gap:10px;align-items:center;margin-bottom:12px}
.chrow{display:flex;align-items:center;gap:12px;padding:9px 4px;border-top:1px solid var(--surface-2);cursor:pointer}
.chrow:hover .chname{color:var(--accent)}
.chrow .chname{flex:0 0 280px;min-width:0;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chrow .strip{display:flex;gap:4px;align-items:center;flex:1;min-width:0;flex-wrap:wrap}
.chrow .chnext{flex:0 0 240px;color:var(--muted);font-size:12px;text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chrow.routine .chname{font-weight:400;color:var(--muted)}
.sq{display:inline-block;width:15px;height:15px;border-radius:4px;border:1px solid var(--line);background:var(--surface-2)}
.sq.st-done{background:var(--accent);border-color:var(--accent)}
.sq.st-doing{background:var(--p4);border-color:var(--p4)}
.sq.st-waiting{background:var(--p3);border-color:var(--p3)}
.sq.cur{border:2px solid var(--accent);background:transparent}
.sq.miss{background:var(--surface-2);border-color:var(--line);opacity:.45}
.sq.st-dropped{background:transparent;border:1px dashed var(--faint);opacity:.6}
.blk.st-dropped{opacity:.55;border-style:dashed}
.tcap{display:flex;gap:8px;margin:0 0 14px}.tcap input{flex:1}.tcap select{width:auto}
.chain-wrap{overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:6px}
.canvas{position:relative}
.sheet{position:fixed;left:0;right:0;bottom:0;max-height:48vh;overflow:auto;z-index:30;background:var(--surface);border-top:1px solid var(--accent);box-shadow:0 -10px 30px rgba(0,0,0,.45);padding:12px 24px 16px}
.sheet>.panel{margin:0}
.sheetgap{height:46vh}
.edge{fill:none;stroke:var(--faint);stroke-width:2}
.edge.done{stroke:var(--accent)}
.edge.link{stroke:var(--p3);stroke-dasharray:6 5}
.elabel{fill:var(--p3);font-size:11px;font-family:var(--mono)}
.blk{position:absolute;border:1px solid var(--line);border-radius:10px;background:var(--surface-2);padding:8px 10px;cursor:pointer;overflow:hidden;display:flex;flex-direction:column;gap:6px}
.blk:hover{border-color:var(--accent)}
.blk .bs{display:flex;justify-content:space-between;font-size:10px;font-family:var(--mono);color:var(--muted)}
.blk .bt{font-size:13px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.blk.st-done{border-color:var(--accent);background:var(--accent-soft)}
.blk.st-doing{border-color:var(--p4);background:var(--p4-bg)}
.blk.st-label{border-style:dashed;border-color:var(--faint);background:transparent}
.blk.st-label .bt{font-weight:700;letter-spacing:.02em}
.blk.st-waiting{border-color:var(--p3);background:var(--p3-bg)}
.blk.carried{border-color:var(--p2)}
.blk.sel{box-shadow:0 0 0 2px var(--cyan)}
.blk.flash{animation:blkflash .7s ease-in-out 3}
@keyframes blkflash{0%,100%{box-shadow:0 0 0 2px var(--cyan)}50%{box-shadow:0 0 0 7px rgba(0,181,226,.55),0 0 22px 6px rgba(0,181,226,.5)}}
.pill.lnk{border:1px solid var(--cyan);color:var(--cyan);margin-right:6px}
.chainbtn{border-color:var(--cyan);color:var(--cyan)}
.blk.cand{border-style:dashed;border-color:var(--p3)}
.bpanel{margin-top:14px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:14px}
.bpanel .bacts{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.connbanner{margin:0 0 10px;padding:8px 12px;border:1px solid var(--p3);border-radius:9px;background:var(--p3-bg);color:var(--p3);font-size:13px}
.connbanner a{color:var(--accent);cursor:pointer;margin-left:8px}
.elabelbg{fill:var(--surface);stroke:var(--p3);stroke-width:1}
.askscrim{position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:60}
.askbox{position:fixed;left:50%;top:20%;transform:translateX(-50%);width:min(540px,92vw);background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px;z-index:61;display:flex;flex-direction:column;gap:10px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.asktitle{font-weight:600}
.asklabel{color:var(--muted);font-size:13px}
.askrow{display:flex;gap:8px;justify-content:flex-end}
.pickres{max-height:300px;overflow:auto}
.askbox.wide{width:min(900px,94vw);top:8%}
.browse{display:grid;grid-template-columns:270px 1fr;gap:10px;height:min(440px,58vh)}
.bsrc,.bitems{overflow:auto;border:1px solid var(--line);border-radius:10px;padding:6px;background:var(--surface-2)}
.bgrp{font-size:10px;text-transform:uppercase;letter-spacing:.08em;color:var(--faint);padding:8px 8px 4px}
.bsr{display:flex;justify-content:space-between;gap:8px;padding:7px 9px;border-radius:8px;cursor:pointer;font-size:13px}
.bsr small{color:var(--faint);white-space:nowrap}.bsr:hover{background:rgba(255,255,255,.05)}.bsr.on{background:var(--accent-soft);color:var(--accent)}
.linknote{flex-basis:100%;font-size:12px;color:var(--muted);padding:2px 0 2px 22px}
.linkrow{flex-wrap:wrap}
.pickrow{padding:8px 10px;border-radius:8px;cursor:pointer;display:flex;gap:10px;align-items:center}
.pickrow:hover,.pickrow.sel{background:var(--accent-soft)}
.pickrow .h{margin-left:auto;color:var(--faint);font-size:12px;white-space:nowrap}
.pill.chan{color:var(--cyan);background:var(--p4-bg)}
.stepform{display:flex;gap:6px;margin-top:10px;align-items:center}
.stepform input{flex:1}
.bdform{display:flex;gap:8px;align-items:center;margin:0 0 12px;padding:10px 12px;border:1px solid var(--accent);border-radius:10px;background:var(--accent-soft)}
.bdform input{flex:1}
.logform{margin-top:12px;display:flex;flex-direction:column;gap:6px}
.logform .logrow{display:flex;gap:6px}
.logform .logrow input{flex:1}
.connbanner .fchip{margin:0 3px}
.connbanner input{margin:0 6px}
.attbox{border:1px dashed var(--line);border-radius:10px;padding:10px;margin-top:12px}
.attbox.over{border-color:var(--accent);background:var(--accent-soft)}
.atthead{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.attgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}
.attgrid.one{grid-template-columns:minmax(210px,280px);margin-top:8px}
.acard{border:1px solid var(--line);border-radius:9px;background:var(--surface-2);overflow:hidden;display:flex;flex-direction:column}
.athumb{width:100%;height:120px;object-fit:cover;cursor:zoom-in;display:block;background:var(--bg)}
.aicon{height:52px;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:11px;letter-spacing:.08em;color:var(--cyan);background:var(--surface);cursor:pointer}
.ainfo{padding:8px 10px;display:flex;flex-direction:column;gap:4px}
.aname{font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;cursor:pointer}
.aname:hover{color:var(--accent)}
.asum{font-size:12px;color:var(--muted);white-space:pre-wrap}
.aadd{font-size:11px;color:var(--faint);cursor:pointer}
.awhere{font-size:11px;color:var(--faint)}
.aacts{display:flex;gap:10px;font-size:11px;flex-wrap:wrap}
.aacts a{color:var(--accent);cursor:pointer}
.aacts a.dl{color:var(--p2)}
.lbwrap{position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:80;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}
.lbwrap img{max-width:92vw;max-height:76vh;border-radius:6px;background:#fff}
.lbcap{color:var(--ink);font-size:13px;max-width:80vw;text-align:center;line-height:1.6}
.lbnav{position:absolute;top:45%;font-size:36px;color:#fff;cursor:pointer;padding:10px 16px;user-select:none}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--surface-2);border:1px solid var(--accent);color:var(--ink);padding:9px 14px;border-radius:9px;z-index:90;font-size:13px}
.hovercard{position:fixed;z-index:70;width:300px;max-width:86vw;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;box-shadow:0 10px 30px rgba(0,0,0,.45);pointer-events:none;display:flex;flex-direction:column;gap:6px;font-size:12px}
.hc-title{font-weight:600;font-size:13px;line-height:1.35}
.hc-meta{display:flex;gap:6px;flex-wrap:wrap}
.hc-log{color:var(--muted);line-height:1.4}
.hc-log small{color:var(--faint);margin-left:6px}
.hc-row{line-height:1.4}
.hc-imgs{display:flex;gap:6px}
.hc-imgs img{width:84px;height:56px;object-fit:cover;border-radius:5px;border:1px solid var(--line)}
.edge.sel{stroke:var(--cyan);stroke-width:3.5}
.hit{fill:none;stroke:transparent;stroke-width:16;pointer-events:stroke;cursor:pointer}
.edge{transition:stroke-width .1s}
.elabelbg,.elabel{pointer-events:all;cursor:pointer}
.elabelbg.ch{stroke:var(--faint)}
.elabelbg.ext{stroke:#B392F0}.elabel.ext{fill:#B392F0}
.edge.ext{stroke:#B392F0;stroke-dasharray:2 5;stroke-linecap:round;stroke-width:2.2}
.blk.ghost .bt.two{-webkit-line-clamp:2}.blk.ghost .gnote{font-size:11px;color:#B392F0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.plinks{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}.plink{border:1px dashed #B392F0;color:#cdb8ff;background:rgba(179,146,240,.08);border-radius:999px;padding:3px 10px;font-size:12px;cursor:pointer}.plink em{color:var(--muted);font-style:normal}.plink .x{margin-left:6px;color:var(--faint)}
.blk.ghost{border:1.5px dashed #B392F0;background:rgba(179,146,240,.08)}.blk.ghost .bs{color:#B392F0}.blk.ghost:hover{border-color:#cdb8ff}
.elabel.ch{fill:var(--muted)}
.edgehead{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.edgerow{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.staged{display:flex;gap:6px;flex-wrap:wrap}
.stg{display:inline-flex;gap:6px;align-items:center;border:1px solid var(--line);border-radius:7px;padding:3px 8px;background:var(--surface-2);font-size:12px}
.stg img{width:28px;height:28px;object-fit:cover;border-radius:4px}
.stg a{color:var(--p2);cursor:pointer}
.flabel{font-size:12px;color:var(--muted);display:block;margin-top:4px}
.askta{width:100%;min-height:70px;resize:vertical}
.logentry.attev{border-style:dashed}
.logentry .attgrid.one{margin-top:8px}
"""
"""Stylesheet for the tracker page. Exported as a single CSS string."""

CSS = r"""
:root{
  --bg:#0B0E14; --surface:#0F141C; --surface-2:#151C28; --line:#222B3A;
  --ink:#C6D0E0; --muted:#7C8AA0; --faint:#505C72;
  --accent:#56D364; --accent-soft:#13241A; --cyan:#56D4DD;
  --p2:#FF7B72; --p2-bg:#2A1614; --p3:#E3B341; --p3-bg:#241D0F; --p4:#6CB6FF; --p4-bg:#0F1F2E;
  --learn:#7EE787; --learn-bg:#12231A; --done:#5A6472;
  --mono:"SF Mono",SFMono-Regular,ui-monospace,"JetBrains Mono","Cascadia Code",Menlo,Consolas,"DejaVu Sans Mono",monospace;
  --sans:var(--mono);
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:radial-gradient(1200px 400px at 50% -120px, rgba(86,211,100,.045), transparent 70%), var(--bg);color:var(--ink);font-family:var(--sans);font-size:14px;line-height:1.5;-webkit-font-smoothing:antialiased}
button{font-family:inherit;cursor:pointer}
input,select,textarea{font-family:inherit;font-size:14px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:7px;padding:7px 9px}
input:focus,select:focus,textarea:focus,button:focus-visible,[contenteditable]:focus{outline:2px solid var(--accent);outline-offset:1px}

header{display:flex;align-items:center;gap:16px;padding:14px 22px;border-bottom:1px solid var(--line);background:var(--surface);position:sticky;top:0;z-index:10}
.brand{font-family:var(--mono);display:flex;align-items:center;gap:0;font-weight:500}
.brand .path{color:var(--cyan)} .brand .sym{color:var(--accent);margin:0 2px 0 4px}
.brand .cur{display:inline-block;width:8px;height:15px;background:var(--accent);margin-left:3px;vertical-align:middle}
@media (prefers-reduced-motion:no-preference){.brand .cur{animation:blink 1.1s step-end infinite}}
@keyframes blink{0%,100%{opacity:1}50%{opacity:0}}
.tabs{display:flex;gap:2px;background:var(--surface-2);padding:3px;border-radius:9px}
.tab{border:0;background:transparent;color:var(--muted);padding:6px 15px;border-radius:7px;font-weight:500;font-family:var(--mono)}
.tab.active{background:var(--surface);color:var(--ink);box-shadow:0 1px 2px rgba(0,0,0,.06)}
.spacer{flex:1}
.search{display:flex;align-items:center;gap:6px;background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:0 10px;margin-right:4px}
.search .pre{color:var(--faint)}
.search input{border:0;background:transparent;padding:7px 2px;width:170px;font-size:13px}
.search input:focus{outline:none}
.hbtn{border:1px solid var(--line);background:var(--surface);color:var(--muted);padding:7px 12px;border-radius:8px;font-weight:500;font-size:13px}
.hbtn:hover{border-color:var(--accent);color:var(--ink)}

.capture{display:flex;gap:8px;padding:14px 22px 6px;align-items:center}
.capture input{flex:1;font-size:15px;padding:10px 13px}
.capture select{padding:10px 11px}
.btn{border:1px solid var(--line);background:var(--surface);color:var(--ink);padding:9px 14px;border-radius:8px;font-weight:500}
.btn.primary{background:var(--accent);border-color:var(--accent);color:#06140A}
.btn.ghost{border-color:transparent;color:var(--muted);padding:6px 8px}
.btn.sm{padding:5px 10px;font-size:12px}
.btn:hover{border-color:var(--accent)}
.del{color:var(--p2);border-color:var(--p2)}

.filterbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 22px 10px}
.filterbar .lbl{font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.06em;margin-right:2px}
.fchip{font-size:12px;font-family:var(--mono);padding:3px 9px;border-radius:20px;border:1px solid var(--line);background:var(--surface);color:var(--muted)}
.fchip.on{background:var(--accent);border-color:var(--accent);color:#06140A}
.fchip.ex{background:var(--p2-bg);border-color:var(--p2);color:var(--p2)}
.filterbar select{padding:3px 8px;font-size:12px}
.stepbadge{cursor:pointer}.stepbadge:hover{border-color:var(--accent);color:var(--accent)}
.ms{position:relative;display:inline-flex;align-items:center;gap:6px;margin-right:10px}
.msbtn{font-size:12px;padding:4px 10px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--text);max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.msbtn.on{border-color:var(--accent);color:var(--accent)}
.msbtn .car{color:var(--faint);font-size:10px}
.mspop{position:absolute;top:calc(100% + 6px);left:0;z-index:80;width:310px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:0 14px 40px rgba(0,0,0,.5);overflow:hidden}
.mssearch{display:block;width:calc(100% - 20px);margin:10px;padding:8px 10px;font-size:13px}
.mslist{max-height:260px;overflow:auto;border-top:1px solid var(--line)}
.msrow{display:flex;align-items:center;gap:10px;padding:8px 12px;cursor:pointer;font-size:13px}
.msrow:hover{background:rgba(255,255,255,.05)}
.msbox{width:18px;height:18px;border:1px solid var(--line);border-radius:5px;display:inline-flex;align-items:center;justify-content:center;font-size:12px;flex:none}
.msrow.inc .msbox{background:var(--accent);border-color:var(--accent);color:#06140A}
.msrow.exc .msbox{border-color:var(--p2);color:var(--p2)}
.msrow.exc .msl{text-decoration:line-through;color:var(--p2)}
.msl{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis}
.msn{color:var(--faint);font-size:12px}
.msx{display:none;font-size:11px;padding:2px 8px;border-radius:6px;border:1px solid var(--p2);color:var(--p2);background:transparent}
.msrow:hover .msx,.msrow.exc .msx{display:inline-block}
.msnone{padding:12px;color:var(--faint);font-size:12px}
.msfoot{display:flex;justify-content:space-between;gap:8px;padding:8px 12px;border-top:1px solid var(--line);font-size:11px;color:var(--faint)}
.msfoot a{cursor:pointer;margin-left:8px}.msfoot a.done{color:var(--accent)}

main{padding:6px 22px 80px}

/* stats strip */
.stats{display:flex;gap:10px;margin-bottom:14px;flex-wrap:wrap}
.stat{flex:1;min-width:120px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:11px 13px}
.stat .n{font-family:var(--mono);font-size:22px;font-weight:600}
.stat .l{color:var(--muted);font-size:12px;margin-top:2px}
.stat.warn .n{color:var(--p2)}
.stat.good .n{color:var(--accent)}

/* board */
.vswitch{display:inline-flex;gap:2px;background:var(--surface-2);padding:3px;border-radius:8px;margin:0 0 14px}
.vbtn{border:0;background:transparent;color:var(--muted);font-family:var(--mono);padding:6px 16px;border-radius:6px;font-size:13px}
.vbtn.on{background:var(--bg);color:var(--accent)}
.vbtn:hover{color:var(--ink)}
.board{display:flex;gap:14px;align-items:flex-start;overflow-x:auto;padding-bottom:8px}
.col{flex:1;min-width:236px;background:var(--surface-2);border:1px solid var(--line);border-radius:12px;padding:10px}
.col h3{margin:2px 4px 10px;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);display:flex;justify-content:space-between}
.col h3 .count{color:var(--faint);font-family:var(--mono)}
.col.dragover{outline:1px dashed var(--accent);outline-offset:-3px;background:var(--accent-soft)}

.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:11px 12px;margin-bottom:9px;transition:border-color .12s,box-shadow .12s;cursor:pointer}
.card:hover{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent-soft)}
.card.run{border-color:var(--accent)}
.card .title{font-weight:500;word-break:break-word}
.card .meta{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px;align-items:center}
.pill{font-size:11px;font-family:var(--mono);padding:2px 7px;border-radius:20px;border:1px solid transparent;white-space:nowrap}
.pill.p2{color:var(--p2);background:var(--p2-bg)} .pill.p3{color:var(--p3);background:var(--p3-bg)} .pill.p4{color:var(--p4);background:var(--p4-bg)}
.pill.src{color:var(--muted);background:var(--surface-2);border-color:var(--line)}
.pill.due{color:var(--muted);background:var(--surface-2);border-color:var(--line)}
.pill.due.over{color:var(--p2);background:var(--p2-bg)}
.pill.who{color:var(--cyan);background:var(--p4-bg)}
.pill.lab{color:var(--ink);background:var(--surface-2);border-color:var(--line);cursor:pointer}
.pill.dl{color:var(--cyan);border-color:var(--line);cursor:pointer}
.pill.dl:hover{border-color:var(--cyan)}
.dlrow{display:flex;align-items:center;gap:8px;padding:5px 0}
.dlrow .name{flex:1;color:var(--accent);cursor:pointer}
.pill.lab:hover{border-color:var(--accent);color:var(--accent)}
.pill.stale{color:var(--p3);background:transparent;border-color:var(--p3)}
.pill.wait{color:var(--cyan);background:var(--p4-bg);border-color:transparent}
/* work-type pills */
.pill.wt-bau{color:var(--cyan);background:var(--p4-bg);border-color:transparent}
.card.bau-card{border-left:2px solid var(--cyan)}
.bau-inbox{margin-top:6px;border-top:1px dashed var(--line);padding-top:8px}
.bau-inbox-h{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.05em;color:var(--cyan);cursor:pointer;padding:4px 2px;border-radius:6px}
.bau-inbox-h:hover{color:var(--ink)}
.bau-inbox-h .count{color:var(--faint);font-family:var(--mono);text-transform:none;letter-spacing:0;font-weight:400}
.card.bau-card.soon{border-left-color:var(--p2)}
.trow2.soonrow{border-color:var(--p2)}
.card.bau-card .bau-line{display:flex;align-items:center;gap:9px}
.card.bau-card .cad{font-size:11px;font-family:var(--mono);color:var(--faint);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.card.bau-card .bau-check{width:22px;height:22px;flex:0 0 auto}
.pill.wt-meeting{color:#7EE0C3;background:rgba(126,224,195,.10);border-color:transparent}
.pill.wt-adhoc{color:#D2A8FF;background:rgba(210,168,255,.10);border-color:transparent}
.pill.wt-automation{color:var(--accent);background:var(--accent-soft)}
.pill.wt-initiative{color:var(--p3);background:var(--p3-bg)}
.pill.wt-extra{color:var(--p4);background:var(--p4-bg)}
.hint{display:inline-flex;gap:4px;align-items:center;font-size:11px;color:var(--faint);font-family:var(--mono)}

.timer{display:flex;align-items:center;gap:7px;margin-top:10px;padding-top:9px;border-top:1px dashed var(--line)}
.timer .t{font-family:var(--mono);font-size:13px;font-variant-numeric:tabular-nums;color:var(--ink)}
.timer .t.idle{color:var(--faint)}
.dot{width:7px;height:7px;border-radius:50%;background:var(--faint)}
.run .dot{background:var(--accent)}
@media (prefers-reduced-motion:no-preference){.run .dot{animation:pulse 1.4s ease-in-out infinite}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}
.tbtn{margin-left:auto;border:1px solid var(--line);background:var(--surface);border-radius:7px;padding:4px 10px;font-size:12px;font-weight:500;color:var(--muted)}
.run .tbtn{color:var(--accent);border-color:var(--accent)}
.move{display:flex;flex-wrap:wrap;gap:4px;margin-top:9px;min-width:0}
.move select{flex:1 1 100%;min-width:0;padding:5px 7px;font-size:12px;color:var(--muted);cursor:pointer}
.move .btn{flex:1 1 0;min-width:0;padding:4px 6px;font-size:12px;white-space:nowrap;text-align:center}
.card{min-width:0;overflow:hidden}

/* attention strip */
.attn{margin:0 0 14px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:12px 14px}
.attn h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600;display:flex;gap:8px;align-items:center}
.attn h3 .count{font-family:var(--mono);color:var(--faint)}
.attn .chips{display:flex;flex-wrap:wrap;gap:8px}
.ac{display:flex;gap:8px;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px 10px;cursor:pointer;background:var(--bg)}
.ac:hover{border-color:var(--accent)}
.ac.over{border-color:var(--p2)}
.ac .d{font-family:var(--mono);font-size:11px;color:var(--p3)}
.ac.over .d{color:var(--p2)}

/* panels / learning */
.lwrap{display:grid;grid-template-columns:1fr 1.3fr;gap:18px;align-items:start}
@media (max-width:840px){.lwrap{grid-template-columns:1fr}}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px}
.panel h2{margin:0 0 14px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600}
.stat-row{display:flex;gap:18px;margin-bottom:18px}
.stat-row .stat{background:none;border:0;padding:0}
.bar{margin-bottom:11px}
.bar .lab{display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px}
.bar .lab span{font-family:var(--mono);color:var(--muted);font-size:12px}
.bar .track{height:7px;background:var(--surface-2);border-radius:5px;overflow:hidden}
.bar .fill{height:100%;background:var(--learn);border-radius:5px}
.sess{border-bottom:1px solid var(--line);padding:11px 0}
.sess:last-child{border-bottom:0}
.sess .top{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap}
.sess .tk{color:var(--muted);font-size:13px;margin-top:3px;cursor:text}
.sess .row2{display:flex;gap:8px;align-items:center;margin-top:8px}
.tag{font-size:11px;font-family:var(--mono);color:var(--learn);background:var(--learn-bg);padding:2px 7px;border-radius:20px}
.empty{color:var(--faint);padding:18px 4px;font-size:13px}

/* drawer */
.scrim{position:fixed;inset:0;background:rgba(0,0,0,.35);display:none;z-index:50}
.scrim.open{display:block}
.drawer{position:fixed;top:50%;left:50%;width:640px;max-width:94vw;max-height:88vh;background:var(--surface);border:1px solid var(--line);border-radius:14px;z-index:60;transform:translate(-50%,-47%);opacity:0;pointer-events:none;transition:opacity .16s ease,transform .16s ease;overflow-y:auto;box-shadow:0 30px 90px rgba(0,0,0,.6)}
.drawer.open{opacity:1;transform:translate(-50%,-50%);pointer-events:auto}
@media (prefers-reduced-motion:reduce){.drawer{transition:none}}
.dhead{display:flex;align-items:center;justify-content:space-between;padding:16px 18px;border-bottom:1px solid var(--line);position:sticky;top:0;background:var(--surface);z-index:2}
.dbody{padding:18px}
.field{margin-bottom:14px}
.field label{display:block;font-size:12px;color:var(--muted);margin-bottom:5px}
.field input,.field select,.field textarea{width:100%}
.field textarea{min-height:64px;resize:vertical}
.check{display:flex;align-items:center;gap:8px}
.check input{width:auto}
.sec{margin-top:22px;padding-top:16px;border-top:1px solid var(--line)}
.sec h4{margin:0 0 12px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.tagbox{display:flex;flex-wrap:wrap;gap:6px;align-items:center;border:1px solid var(--line);border-radius:8px;padding:6px;background:var(--surface)}
.tagbox .lab{font-size:12px;font-family:var(--mono);background:var(--surface-2);border:1px solid var(--line);border-radius:20px;padding:2px 6px 2px 9px;display:inline-flex;align-items:center;gap:6px}
.tagbox .lab b{cursor:pointer;color:var(--faint);font-weight:600}
.tagbox input{border:0;outline:0;flex:1;min-width:90px;padding:3px}

/* activity log */
.logentry{border:1px solid var(--line);border-radius:9px;padding:9px 11px;margin-bottom:9px;background:var(--bg)}
.logentry .when{font-size:11px;font-family:var(--mono);color:var(--faint);margin-bottom:5px;display:flex;justify-content:space-between;align-items:center}
.logentry .when .acts{display:flex;gap:8px}
.logentry .when a{color:var(--accent);cursor:pointer}
.logentry .when a.dl{color:var(--p2)}
.logentry .txt{white-space:pre-wrap;word-break:break-word}
.logentry .att{margin-top:7px;display:inline-flex;gap:6px;align-items:center;font-size:12px;border:1px solid var(--line);border-radius:7px;padding:4px 8px;background:var(--surface)}
.logentry .att .k{font-size:10px;text-transform:uppercase;color:var(--faint);border:1px solid var(--line);border-radius:4px;padding:0 4px}
.logentry .att a{color:var(--accent);cursor:pointer;word-break:break-all}
.addlog{display:flex;flex-direction:column;gap:8px}
.addlog textarea{width:100%;min-height:56px}
.addlog .arow{display:flex;gap:6px;flex-wrap:wrap}
.addlog .arow select{width:auto}
.addlog .arow input{flex:1;min-width:120px}

/* links + connections */
.linkrow{display:flex;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid var(--line)}
.linkrow:last-of-type{border-bottom:0}
.linkrow .kind{font-size:10px;font-family:var(--mono);text-transform:uppercase;color:var(--faint);border:1px solid var(--line);border-radius:5px;padding:1px 5px}
.linkrow .name{flex:1 1 45%;min-width:140px;color:var(--accent);cursor:pointer;overflow-wrap:anywhere}
.linkrow .hint{flex:0 1 auto;min-width:0;overflow-wrap:anywhere}
.linkrow .name:hover{text-decoration:underline}
.linkrow .x{color:var(--faint);cursor:pointer}
.linkrow .clab{color:var(--faint);cursor:pointer;font-size:11px;white-space:nowrap}
.linkrow .clab:hover{color:var(--accent)}
.lsub{font-size:11px;color:var(--faint);font-family:var(--mono);word-break:break-all;margin-top:2px}
.addlink{display:flex;gap:6px;margin-top:10px;flex-wrap:wrap}
.addlink select{width:auto}
.addlink input{flex:1;min-width:120px}
.connres{position:absolute;left:0;right:0;top:100%;background:var(--surface);border:1px solid var(--line);border-radius:8px;margin-top:4px;z-index:5;display:none;max-height:230px;overflow:auto;box-shadow:0 12px 30px rgba(0,0,0,.5)}
.connopt{padding:8px 10px;cursor:pointer;display:flex;gap:8px;align-items:center;border-bottom:1px solid var(--line)}
.connopt:last-child{border-bottom:0}
.connopt:hover{background:var(--surface-2)}

/* tree */
.tree{font-family:var(--mono);font-size:13.5px;line-height:1.95;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;overflow-x:auto}
.troot{color:var(--cyan);margin-bottom:4px}
.trow{display:flex;align-items:center;gap:8px;border-radius:6px;padding:1px 6px;cursor:pointer;white-space:nowrap}
.trow:hover{background:var(--surface-2)}
.tcaret{color:var(--accent);width:11px;display:inline-block;text-align:center}
.tname{color:var(--accent)}
.tcount{color:var(--faint)}
.tfile{color:var(--ink)}
.tstatus{color:var(--muted);font-size:11px;margin-left:auto;border:1px solid var(--line);border-radius:5px;padding:0 6px}

/* today planner */
.tsection h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);font-weight:600;display:flex;gap:8px;align-items:center}
.tsection h3 .count{font-family:var(--mono);color:var(--faint)}
.trow2{display:flex;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:10px 12px;margin-bottom:8px;cursor:pointer}
.trow2:hover{border-color:var(--accent)}
.trow2 .ti{flex:1}
.today-empty{color:var(--faint);border:1px dashed var(--line);border-radius:10px;padding:28px;text-align:center}
.plan-nav{display:flex;align-items:center;gap:10px;margin-bottom:16px}
.plan-date{font-weight:600;font-size:16px;display:flex;flex-direction:column;line-height:1.15}
.plan-date span{color:var(--faint);font-family:var(--mono);font-size:12px;font-weight:400}

/* BAU tab */
.bau-summary{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:12px 15px;margin-bottom:14px;display:flex;align-items:center;gap:14px}
.bau-summary .big{font-family:var(--mono);font-size:22px;font-weight:600;color:var(--accent)}
.bau-summary .sub{color:var(--muted);font-size:13px}
.bau-group{background:var(--surface-2);border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:14px}
.bau-group h3{margin:0 0 10px;font-size:13px;font-weight:600;display:flex;justify-content:space-between;align-items:center;color:var(--ink)}
.bau-group h3 .prog{font-family:var(--mono);font-size:12px;color:var(--muted)}
.bau-task{display:flex;align-items:center;gap:12px;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin-bottom:8px}
.bau-task:last-child{margin-bottom:0}
.bau-check{width:24px;height:24px;border-radius:7px;border:1.5px solid var(--line);background:var(--bg);display:flex;align-items:center;justify-content:center;cursor:pointer;flex:0 0 auto;font-size:14px;color:transparent}
.bau-check.on{background:var(--accent);border-color:var(--accent);color:#06140A}
.bau-task .bt{flex:1;min-width:0}
.bau-task .bt .tt{font-weight:500}
.bau-task .bt .cad{font-size:11px;font-family:var(--mono);color:var(--faint);margin-top:2px}
.bau-streak{display:flex;gap:4px;align-items:center;flex:0 0 auto}
.sdot{width:9px;height:9px;border-radius:50%;background:var(--surface-2);border:1px solid var(--line)}
.sdot.on{background:var(--accent);border-color:var(--accent)}
.sdot.cur{box-shadow:0 0 0 2px var(--accent-soft)}
.bau-del{color:var(--faint);cursor:pointer;font-size:12px;flex:0 0 auto}
.bau-del:hover{color:var(--p2)}
.bau-form{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px}
.bau-form .row{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px}
.bau-form .row > *{flex:1;min-width:120px}

/* timeline */
.tl-controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:16px}
.tl-controls select{padding:5px 9px;font-size:13px}
.tl-controls .sp{flex:1}
.tl-day{margin-bottom:20px}
.tl-day .date{font-size:12px;font-family:var(--mono);color:var(--cyan);text-transform:uppercase;letter-spacing:.05em;margin-bottom:8px;padding-bottom:5px;border-bottom:1px solid var(--line)}
.tl-ev{display:flex;gap:11px;padding:9px 2px;align-items:flex-start}
.tl-ev .tl-time{font-family:var(--mono);font-size:11px;color:var(--faint);flex:0 0 46px;padding-top:2px}
.tl-ev .tl-body{flex:1;min-width:0}
.tl-ev .tl-t{font-weight:500;word-break:break-word}
.tl-ev .tl-sub{font-size:12px;color:var(--muted);margin-top:2px;word-break:break-word}
.tl-ev .tl-badge{font-size:10px;font-family:var(--mono);text-transform:uppercase;border-radius:5px;padding:1px 6px;flex:0 0 auto;margin-top:2px}
.tl-badge.done{color:var(--accent);background:var(--accent-soft)}
.tl-badge.log{color:var(--muted);background:var(--surface-2);border:1px solid var(--line)}
.tl-badge.bau{color:var(--cyan);background:var(--p4-bg)}
.tl-ev .tl-att{font-size:11px;color:var(--accent);cursor:pointer;margin-top:3px;display:inline-block}

/* command palette */
.cmdk-scrim{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;z-index:80}
.cmdk-scrim.open{display:block}
.cmdk{position:fixed;left:50%;top:90px;transform:translateX(-50%);width:560px;max-width:92vw;background:var(--surface);border:1px solid var(--line);border-radius:12px;z-index:90;display:none;overflow:hidden;box-shadow:0 24px 70px rgba(0,0,0,.55)}
.cmdk.open{display:block}
.cmdk .q{display:flex;align-items:center;gap:8px;padding:12px 14px;border-bottom:1px solid var(--line)}
.cmdk .q .ps{color:var(--accent)}
.cmdk .q input{flex:1;border:0;background:transparent;font-size:15px;font-family:var(--mono);color:var(--ink)}
.cmdk .q input:focus{outline:none}
.cmdk .res{max-height:340px;overflow-y:auto;padding:6px}
.cmdk .crow{display:flex;align-items:center;gap:10px;padding:9px 11px;border-radius:8px;cursor:pointer}
.cmdk .crow .k{font-size:10px;font-family:var(--mono);color:var(--faint);border:1px solid var(--line);border-radius:5px;padding:1px 5px;text-transform:uppercase}
.cmdk .crow .h{margin-left:auto;color:var(--faint);font-size:11px}
.cmdk .crow.sel{background:var(--accent-soft)}
.cmdk .crow.sel .lbl{color:var(--accent)}
.qnag{display:none;align-items:center;gap:12px;padding:10px 22px;background:var(--p3-bg);border-bottom:1px solid var(--p3);color:var(--p3);font-size:13px}
.qnag.show{display:flex}
.qnag .qtxt{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.qnag .qtxt b{color:var(--ink);font-weight:500}
.tab .qbadge{display:none;margin-left:6px;background:var(--p3);color:#1a1405;border-radius:9px;padding:0 6px;font-size:11px;font-weight:600}
.tab .qbadge.show{display:inline-block}
.qform{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px}
.qform .wide{grid-column:1/-1}
.qform textarea{min-height:52px;resize:vertical}
.qrow{border:1px solid var(--line);border-radius:10px;background:var(--surface);padding:11px 13px;margin-bottom:9px}
.qrow.due{border-color:var(--p3)}
.qrow.ans{border-left:3px solid var(--accent)}
.qrow .qt{font-weight:500;cursor:pointer;line-height:1.4}
.qrow .qt:hover{color:var(--accent)}
.qrow .qmeta{display:flex;gap:6px;flex-wrap:wrap;margin-top:7px;align-items:center}
.qrow .qask{color:var(--muted);font-size:12px;margin-top:6px;white-space:pre-wrap}
.qrow .qanswer{margin-top:8px;padding:8px 10px;background:var(--accent-soft);border-radius:7px;white-space:pre-wrap;font-size:13px}
.qrow .qanswer small{display:block;color:var(--muted);margin-top:5px}
.qrow .qacts{display:flex;gap:6px;flex-wrap:wrap;margin-top:9px;align-items:center}
.qrow .qpanel{margin-top:9px;padding:10px;background:var(--surface-2);border-radius:8px;display:flex;flex-direction:column;gap:8px}
.qrow .qpanel textarea,.qrow .qpanel input{width:100%}
.qrow .qpanel .row{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.pill.st-asked{color:var(--cyan);background:var(--p4-bg)}
.pill.st-answered{color:var(--accent);background:var(--accent-soft)}
.pill.st-dropped{color:var(--faint);background:var(--surface-2)}
.pill.boss{color:var(--p2);background:var(--p2-bg);cursor:pointer}
.pill.ws{color:var(--cyan);background:transparent;border-color:var(--line)}
.pill.wt-project{color:var(--accent);background:var(--accent-soft)}
.prow{flex-wrap:wrap}
.prow.bossrow{border-color:var(--p2)}
.prow .pmain{flex:1;min-width:200px}
.prow .ptitle{line-height:1.35}
.prow .pcrumb{color:var(--faint);font-size:12px;margin-top:2px}
.prow .preason{color:var(--p3);font-size:12px;margin-top:3px}
.prow .pout{color:var(--accent);font-size:12px;margin-top:3px}
.pushpanel{margin:-4px 0 10px;padding:10px 12px;background:var(--surface-2);border:1px solid var(--line);border-radius:9px;display:flex;flex-direction:column;gap:8px}
.pushpanel .row{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.pushpanel input[type=text],.pushpanel input:not([type]){width:100%}
.carried{margin:0 0 14px;border:1px solid var(--p3);border-radius:12px;background:var(--p3-bg);padding:12px 14px}
.carried h3{margin:0 0 10px;font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--p3);font-weight:600;display:flex;gap:8px;align-items:center}
.carried .sub{color:var(--muted);font-size:12px;margin:-4px 0 10px}
.pullchip{max-width:420px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bdws{border:1px solid var(--line);border-radius:12px;background:var(--surface);margin-bottom:12px;padding:6px 14px}
.bdws>.bdhead{display:flex;align-items:center;gap:10px;padding:8px 0;cursor:pointer;font-weight:600}
.bdws>.bdhead .meta2{color:var(--faint);font-weight:400;font-size:12px;font-family:var(--mono)}
.bdrow{display:flex;align-items:center;gap:8px;padding:6px 0;border-top:1px solid var(--surface-2)}
.bdrow .chev{width:16px;color:var(--faint);cursor:pointer;flex:0 0 auto;font-size:11px}
.bdrow .tt{flex:1;min-width:0;cursor:pointer}
.bdrow .tt:hover{color:var(--accent)}
.bdrow.done .tt{text-decoration:line-through;color:var(--faint)}
.pbar{display:inline-block;width:90px;height:5px;border-radius:3px;background:var(--surface-2);flex:0 0 auto;overflow:hidden}
.pbar i{display:block;height:5px;background:var(--accent)}
.bdgroup{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.05em;padding:8px 0 2px;cursor:pointer}
.bdtools{display:flex;gap:10px;align-items:center;margin-bottom:12px}
.chrow{display:flex;align-items:center;gap:12px;padding:9px 4px;border-top:1px solid var(--surface-2);cursor:pointer}
.chrow:hover .chname{color:var(--accent)}
.chrow .chname{flex:0 0 280px;min-width:0;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chrow .strip{display:flex;gap:4px;align-items:center;flex:1;min-width:0;flex-wrap:wrap}
.chrow .chnext{flex:0 0 240px;color:var(--muted);font-size:12px;text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chrow.routine .chname{font-weight:400;color:var(--muted)}
.sq{display:inline-block;width:15px;height:15px;border-radius:4px;border:1px solid var(--line);background:var(--surface-2)}
.sq.st-done{background:var(--accent);border-color:var(--accent)}
.sq.st-doing{background:var(--p4);border-color:var(--p4)}
.sq.st-waiting{background:var(--p3);border-color:var(--p3)}
.sq.cur{border:2px solid var(--accent);background:transparent}
.sq.miss{background:var(--surface-2);border-color:var(--line);opacity:.45}
.sq.st-dropped{background:transparent;border:1px dashed var(--faint);opacity:.6}
.blk.st-dropped{opacity:.55;border-style:dashed}
.tcap{display:flex;gap:8px;margin:0 0 14px}.tcap input{flex:1}.tcap select{width:auto}
.chain-wrap{overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:6px}
.canvas{position:relative}
.sheet{position:fixed;left:0;right:0;bottom:0;max-height:48vh;overflow:auto;z-index:30;background:var(--surface);border-top:1px solid var(--accent);box-shadow:0 -10px 30px rgba(0,0,0,.45);padding:12px 24px 16px}
.sheet>.panel{margin:0}
.sheetgap{height:46vh}
.edge{fill:none;stroke:var(--faint);stroke-width:2}
.edge.done{stroke:var(--accent)}
.edge.link{stroke:var(--p3);stroke-dasharray:6 5}
.elabel{fill:var(--p3);font-size:11px;font-family:var(--mono)}
.blk{position:absolute;border:1px solid var(--line);border-radius:10px;background:var(--surface-2);padding:8px 10px;cursor:pointer;overflow:hidden;display:flex;flex-direction:column;gap:6px}
.blk:hover{border-color:var(--accent)}
.blk .bs{display:flex;justify-content:space-between;font-size:10px;font-family:var(--mono);color:var(--muted)}
.blk .bt{font-size:13px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.blk.st-done{border-color:var(--accent);background:var(--accent-soft)}
.blk.st-doing{border-color:var(--p4);background:var(--p4-bg)}
.blk.st-label{border-style:dashed;border-color:var(--faint);background:transparent}
.blk.st-label .bt{font-weight:700;letter-spacing:.02em}
.blk.st-waiting{border-color:var(--p3);background:var(--p3-bg)}
.blk.carried{border-color:var(--p2)}
.blk.sel{box-shadow:0 0 0 2px var(--cyan)}
.blk.flash{animation:blkflash .7s ease-in-out 3}
@keyframes blkflash{0%,100%{box-shadow:0 0 0 2px var(--cyan)}50%{box-shadow:0 0 0 7px rgba(0,181,226,.55),0 0 22px 6px rgba(0,181,226,.5)}}
.chainbtn{border-color:var(--cyan);color:var(--cyan)}
.blk.cand{border-style:dashed;border-color:var(--p3)}
.bpanel{margin-top:14px;border:1px solid var(--line);border-radius:12px;background:var(--surface);padding:14px}
.bpanel .bacts{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.connbanner{margin:0 0 10px;padding:8px 12px;border:1px solid var(--p3);border-radius:9px;background:var(--p3-bg);color:var(--p3);font-size:13px}
.connbanner a{color:var(--accent);cursor:pointer;margin-left:8px}
.elabelbg{fill:var(--surface);stroke:var(--p3);stroke-width:1}
.askscrim{position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:60}
.askbox{position:fixed;left:50%;top:20%;transform:translateX(-50%);width:min(540px,92vw);background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:16px;z-index:61;display:flex;flex-direction:column;gap:10px;box-shadow:0 20px 60px rgba(0,0,0,.5)}
.asktitle{font-weight:600}
.asklabel{color:var(--muted);font-size:13px}
.askrow{display:flex;gap:8px;justify-content:flex-end}
.pickres{max-height:300px;overflow:auto}
.askbox.wide{width:min(900px,94vw);top:8%}
.browse{display:grid;grid-template-columns:270px 1fr;gap:10px;height:min(440px,58vh)}
.bsrc,.bitems{overflow:auto;border:1px solid var(--line);border-radius:10px;padding:6px;background:var(--surface-2)}
.bgrp{font-size:10px;text-transform:uppercase;letter-spacing:.08em;color:var(--faint);padding:8px 8px 4px}
.bsr{display:flex;justify-content:space-between;gap:8px;padding:7px 9px;border-radius:8px;cursor:pointer;font-size:13px}
.bsr small{color:var(--faint);white-space:nowrap}.bsr:hover{background:rgba(255,255,255,.05)}.bsr.on{background:var(--accent-soft);color:var(--accent)}
.linknote{flex-basis:100%;font-size:12px;color:var(--muted);padding:2px 0 2px 22px}
.linkrow{flex-wrap:wrap}
.pickrow{padding:8px 10px;border-radius:8px;cursor:pointer;display:flex;gap:10px;align-items:center}
.pickrow:hover,.pickrow.sel{background:var(--accent-soft)}
.pickrow .h{margin-left:auto;color:var(--faint);font-size:12px;white-space:nowrap}
.pill.chan{color:var(--cyan);background:var(--p4-bg)}
.stepform{display:flex;gap:6px;margin-top:10px;align-items:center}
.stepform input{flex:1}
.bdform{display:flex;gap:8px;align-items:center;margin:0 0 12px;padding:10px 12px;border:1px solid var(--accent);border-radius:10px;background:var(--accent-soft)}
.bdform input{flex:1}
.logform{margin-top:12px;display:flex;flex-direction:column;gap:6px}
.logform .logrow{display:flex;gap:6px}
.logform .logrow input{flex:1}
.connbanner .fchip{margin:0 3px}
.connbanner input{margin:0 6px}
.attbox{border:1px dashed var(--line);border-radius:10px;padding:10px;margin-top:12px}
.attbox.over{border-color:var(--accent);background:var(--accent-soft)}
.atthead{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
.attgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}
.attgrid.one{grid-template-columns:minmax(210px,280px);margin-top:8px}
.acard{border:1px solid var(--line);border-radius:9px;background:var(--surface-2);overflow:hidden;display:flex;flex-direction:column}
.athumb{width:100%;height:120px;object-fit:cover;cursor:zoom-in;display:block;background:var(--bg)}
.aicon{height:52px;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:11px;letter-spacing:.08em;color:var(--cyan);background:var(--surface);cursor:pointer}
.ainfo{padding:8px 10px;display:flex;flex-direction:column;gap:4px}
.aname{font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;cursor:pointer}
.aname:hover{color:var(--accent)}
.asum{font-size:12px;color:var(--muted);white-space:pre-wrap}
.aadd{font-size:11px;color:var(--faint);cursor:pointer}
.awhere{font-size:11px;color:var(--faint)}
.aacts{display:flex;gap:10px;font-size:11px;flex-wrap:wrap}
.aacts a{color:var(--accent);cursor:pointer}
.aacts a.dl{color:var(--p2)}
.lbwrap{position:fixed;inset:0;background:rgba(0,0,0,.88);z-index:80;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px}
.lbwrap img{max-width:92vw;max-height:76vh;border-radius:6px;background:#fff}
.lbcap{color:var(--ink);font-size:13px;max-width:80vw;text-align:center;line-height:1.6}
.lbnav{position:absolute;top:45%;font-size:36px;color:#fff;cursor:pointer;padding:10px 16px;user-select:none}
.toast{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--surface-2);border:1px solid var(--accent);color:var(--ink);padding:9px 14px;border-radius:9px;z-index:90;font-size:13px}
.hovercard{position:fixed;z-index:70;width:300px;max-width:86vw;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:10px 12px;box-shadow:0 10px 30px rgba(0,0,0,.45);pointer-events:none;display:flex;flex-direction:column;gap:6px;font-size:12px}
.hc-title{font-weight:600;font-size:13px;line-height:1.35}
.hc-meta{display:flex;gap:6px;flex-wrap:wrap}
.hc-log{color:var(--muted);line-height:1.4}
.hc-log small{color:var(--faint);margin-left:6px}
.hc-row{line-height:1.4}
.hc-imgs{display:flex;gap:6px}
.hc-imgs img{width:84px;height:56px;object-fit:cover;border-radius:5px;border:1px solid var(--line)}
.edge.sel{stroke:var(--cyan);stroke-width:3.5}
.hit{fill:none;stroke:transparent;stroke-width:16;pointer-events:stroke;cursor:pointer}
.edge{transition:stroke-width .1s}
.elabelbg,.elabel{pointer-events:all;cursor:pointer}
.elabelbg.ch{stroke:var(--faint)}
.elabelbg.ext{stroke:#B392F0}.elabel.ext{fill:#B392F0}
.edge.ext{stroke:#B392F0;stroke-dasharray:2 5;stroke-linecap:round;stroke-width:2.2}
.blk.ghost .bt.two{-webkit-line-clamp:2}.blk.ghost .gnote{font-size:11px;color:#B392F0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.plinks{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}.plink{border:1px dashed #B392F0;color:#cdb8ff;background:rgba(179,146,240,.08);border-radius:999px;padding:3px 10px;font-size:12px;cursor:pointer}.plink em{color:var(--muted);font-style:normal}.plink .x{margin-left:6px;color:var(--faint)}
.blk.ghost{border:1.5px dashed #B392F0;background:rgba(179,146,240,.08)}.blk.ghost .bs{color:#B392F0}.blk.ghost:hover{border-color:#cdb8ff}
.elabel.ch{fill:var(--muted)}
.edgehead{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.edgerow{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.staged{display:flex;gap:6px;flex-wrap:wrap}
.stg{display:inline-flex;gap:6px;align-items:center;border:1px solid var(--line);border-radius:7px;padding:3px 8px;background:var(--surface-2);font-size:12px}
.stg img{width:28px;height:28px;object-fit:cover;border-radius:4px}
.stg a{color:var(--p2);cursor:pointer}
.flabel{font-size:12px;color:var(--muted);display:block;margin-top:4px}
.askta{width:100%;min-height:70px;resize:vertical}
.logentry.attev{border-style:dashed}
.logentry .attgrid.one{margin-top:8px}
"""
