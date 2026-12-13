"""Assembles the full HTML page from the CSS and JS string modules."""

from ui_css import CSS
from ui_js import JS
from ui_js2 import JS2
from ui_js3 import JS3

_HTML = r"""
<header>
  <div class="brand"><span class="path">~/tracker</span><span class="sym">$</span><span class="cur"></span></div>
  <div class="tabs">
    <button class="tab active" data-domain="work" onclick="switchDomain('work')">Work</button>
    <button class="tab" data-domain="bau" onclick="switchDomain('bau')">BAU</button>
    <button class="tab" data-domain="ideas" onclick="switchDomain('ideas')">Ideas</button>
    <button class="tab" data-domain="learning" onclick="switchDomain('learning')">Learning</button>
    <button class="tab" data-domain="today" onclick="switchDomain('today')">Today</button>
    <button class="tab" data-domain="timeline" onclick="switchDomain('timeline')">Timeline</button>
    <button class="tab" data-domain="questions" onclick="switchDomain('questions')">Questions<span class="qbadge" id="qbadge"></span></button>
    <button class="tab" data-domain="people" onclick="switchDomain('people')">People</button>
    <button class="tab" data-domain="resources" onclick="switchDomain('resources')">Resources</button>
  </div>
  <div class="spacer"></div>
  <div class="search"><span class="pre">&#8981;</span><input id="search" placeholder="search… (Ctrl+K)" autocomplete="off" oninput="onSearch(this.value)"></div>
  <button class="hbtn" onclick="backupNow()">Backup</button>
  <button class="hbtn" onclick="exportCSV()">Export CSV</button>
</header>
<div class="qnag" id="qnag"></div>

<div class="capture" id="capbar">
  <select id="capwt" title="Work type">
    <option value="">type…</option>
    <option value="bau">BAU</option>
    <option value="adhoc">Adhoc</option>
    <option value="initiative">New initiative</option>
    <option value="automation">Automation</option>
    <option value="extra">Out of scope</option>
  </select>
  <input id="cap" placeholder="" autocomplete="off" onkeydown="if(event.key==='Enter')quickAdd()">
  <button class="btn primary" onclick="quickAdd()">Add</button>
</div>
<div class="filterbar" id="filterbar"></div>

<main id="view"></main>

<div class="scrim" id="scrim" onclick="closeDrawer()"></div>
<aside class="drawer" id="drawer"><div id="dcontent"></div></aside>
<datalist id="labelsugg"></datalist>
<datalist id="reqsugg"></datalist>

<div class="cmdk-scrim" id="cmdk-scrim" onclick="closePalette()"></div>
<div class="cmdk" id="cmdk">
  <div class="q"><span class="ps">$</span><input id="cmdk-q" placeholder="Search, add, or jump… Esc to close" autocomplete="off" oninput="buildPalette(this.value)" onkeydown="palKey(event)"></div>
  <div class="res" id="cmdk-res"></div>
</div>
"""

PAGE = (
    "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
    "<meta charset=\"utf-8\">\n"
    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
    "<title>Tracker</title>\n<style>\n"
    + CSS +
    "\n</style>\n</head>\n<body>\n"
    + _HTML +
    "\n<script>\n"
    + JS + "\n" + JS2 + "\n" + JS3 +
    "\n</script>\n</body>\n</html>\n"
)