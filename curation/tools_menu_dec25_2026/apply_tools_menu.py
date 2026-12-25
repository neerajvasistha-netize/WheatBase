"""A "Tools" drop-down at the start of the navigation bar, ahead of Home. It lists every Genetic and Genomic tool (built from TG.G, so new tools appear by themselves).
Run from the repository root:  python3 -I curation/tools_menu_dec25_2026/apply_tools_menu.py web/index.html   (idempotent)"""
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
BTN = '<button type="button" class="tmenu-btn" id="tmenuBtn" aria-haspopup="true" aria-expanded="false" aria-controls="tmenuPop"><span>Tools</span><svg class="tmenu-car" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1.5l5 5 5-5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></button>\n    '
if 'id="tmenuBtn"' not in s:
    old = '<a href="#browse" data-view="browse">Home</a>\n    <a href="#genetic" data-view="genetic">Genetic tools</a>\n    <a href="#genomic" data-view="genomic">Genomic tools</a>'
    assert s.count(old) == 1
    # The Tools menu replaces the two group tabs. The two links stay in the page (hidden) because the router and the colour palette read them.
    s = s.replace(old, '<a href="#browse" data-view="browse">Home</a>\n    ' + BTN + '<a href="#genetic" data-view="genetic" hidden tabindex="-1" aria-hidden="true">Genetic tools</a>\n    <a href="#genomic" data-view="genomic" hidden tabindex="-1" aria-hidden="true">Genomic tools</a>')
CSS_JS = '''<style id="tmenu-css">
html body nav.tabs a[data-view="genetic"],html body nav.tabs a[data-view="genomic"]{display:none!important}
html body nav.tabs .tmenu-btn{display:inline-flex;align-items:center;gap:7px;padding:7px 11px 7px 13px;border-radius:999px;border:0;background:none;--tc:#3b82f6;
  font:600 13.5px/1.2 var(--body);color:var(--muted);white-space:nowrap;cursor:pointer;flex:none;transition:background .18s,color .18s,box-shadow .18s}
html body nav.tabs .tmenu-btn::before{content:"";width:16px;height:16px;flex:none;background:var(--tc);opacity:.95;
  -webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M14.7 6.3a4 4 0 0 0-5.4 5.1L3 17.7 6.3 21l6.3-6.3a4 4 0 0 0 5.1-5.4l-2.6 2.6-2.4-.6-.6-2.4z'/%3E%3C/svg%3E") center/contain no-repeat;
  mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M14.7 6.3a4 4 0 0 0-5.4 5.1L3 17.7 6.3 21l6.3-6.3a4 4 0 0 0 5.1-5.4l-2.6 2.6-2.4-.6-.6-2.4z'/%3E%3C/svg%3E") center/contain no-repeat}
html body nav.tabs .tmenu-btn:hover,html body nav.tabs .tmenu-btn[aria-expanded="true"]{background:color-mix(in srgb,var(--tc) 13%,transparent);color:var(--ink)}
html body nav.tabs .tmenu-btn.cur{color:var(--on-pri,#fff);background:linear-gradient(135deg,var(--ac1,#1f5c3f),var(--ac2,#2f7d55));box-shadow:0 8px 18px -8px color-mix(in srgb,var(--ac1,#1f5c3f) 85%,transparent),inset 0 1px 0 rgba(255,255,255,.28)}
html body nav.tabs .tmenu-btn.cur::before{background:currentColor;opacity:1}
html body nav.tabs .tmenu-btn:focus-visible{outline:2px solid var(--brand2,#1f5c3f);outline-offset:2px}
.tmenu-car{width:10px;height:7px;transition:transform .15s}.tmenu-btn[aria-expanded="true"] .tmenu-car{transform:rotate(180deg)}
html body .tmenu-pop{position:fixed;z-index:70;overflow-y:auto;overscroll-behavior:contain;display:grid;grid-template-columns:repeat(2,minmax(210px,1fr));gap:6px 18px;padding:12px 12px 10px;min-width:480px;max-width:calc(100vw - 20px);
  background:var(--surface);border:1px solid var(--line);border-radius:14px;box-shadow:0 18px 40px -16px rgba(6,28,19,.45),0 2px 6px rgba(6,28,19,.12);font-family:var(--body)}
html body .tmenu-pop[hidden]{display:none}
html body .tmenu-pop h4{margin:2px 8px 6px;font:700 11px/1.2 var(--body);letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
html body .tmenu-pop .tmcol{display:flex;flex-direction:column;gap:1px;min-width:0}
html body .tmenu-pop .tmcol button{display:block;width:100%;text-align:left;padding:7px 10px;border:0;border-radius:8px;background:none;font:500 13.5px/1.3 var(--body);color:var(--ink);cursor:pointer}
html body .tmenu-pop .tmcol button:hover,html body .tmenu-pop .tmcol button:focus-visible{background:var(--accent-soft);outline:none}
html body .tmenu-pop .tmcol button.on{background:var(--accent-soft);color:var(--brand-strong);font-weight:700}
@media (max-width:640px){html body .tmenu-pop{grid-template-columns:1fr;min-width:0;width:calc(100vw - 20px)}}
</style>
<script id="tmenu-js">(function(){var btn,pop;
function items(g){return TG.G[g].items;}
function curTool(){var h=(location.hash||"#browse").slice(1).split(/[\\/?&]/)[0];return h;}
function fill(){var cur=curTool();pop.innerHTML=["genetic","genomic"].map(function(g){var G=TG.G[g];return '<div class="tmcol" role="group" aria-label="'+G.title+'"><h4>'+G.title+'</h4>'+G.items.map(function(it){var on=it[1]==="view"?cur===it[2]:((cur===g||cur==="tools")&&TG.pane===it[2]&&TG.grp===g);return '<button type="button" role="menuitem" data-gk="'+it[1]+'" data-gid="'+it[2]+'" data-gg="'+g+'"'+(on?' class="on"':'')+'>'+it[0]+'</button>';}).join("")+'</div>';}).join("");}
function place(){var r=btn.getBoundingClientRect(),w=pop.offsetWidth||480;var top=r.bottom+8;pop.style.left=Math.max(10,Math.min(window.innerWidth-w-10,r.left))+"px";pop.style.top=top+"px";pop.style.maxHeight=Math.max(160,window.innerHeight-top-12)+"px";}
function close(){if(pop&&!pop.hidden){pop.hidden=true;btn.setAttribute("aria-expanded","false");}}
function open(){fill();pop.hidden=false;btn.setAttribute("aria-expanded","true");place();}
function go(b){var k=b.dataset.gk,id=b.dataset.gid,g=b.dataset.gg;close();
  if(k==="view"){location.hash="#"+id;return;}
  TG.grp=g;TG.pane=id;if(location.hash!=="#"+g)location.hash="#"+g;else route();}
function mark(){var on=!!document.querySelector('nav.tabs a[data-view="genetic"][aria-current="page"],nav.tabs a[data-view="genomic"][aria-current="page"]');if(btn.classList.contains("cur")!==on)btn.classList.toggle("cur",on);if(on&&btn.getAttribute("aria-current")!=="true")btn.setAttribute("aria-current","true");else if(!on&&btn.hasAttribute("aria-current"))btn.removeAttribute("aria-current");}
function init(){btn=document.getElementById("tmenuBtn");if(!btn||document.getElementById("tmenuPop"))return;
  pop=document.createElement("div");pop.className="tmenu-pop";pop.id="tmenuPop";pop.hidden=true;pop.setAttribute("role","menu");pop.setAttribute("aria-label","Tools");document.body.appendChild(pop);
  btn.addEventListener("click",function(e){e.stopPropagation();if(pop.hidden)open();else close();});
  pop.addEventListener("click",function(e){var b=e.target.closest("button[data-gid]");if(b)go(b);});
  document.addEventListener("click",function(e){if(!pop.hidden&&!pop.contains(e.target)&&e.target!==btn&&!btn.contains(e.target))close();});
  document.addEventListener("keydown",function(e){if(pop.hidden)return;if(e.key==="Escape"){close();btn.focus();return;}
    if(e.key==="ArrowDown"||e.key==="ArrowUp"){var L=[].slice.call(pop.querySelectorAll("button")),i=L.indexOf(document.activeElement);e.preventDefault();i=e.key==="ArrowDown"?(i+1)%L.length:(i<=0?L.length-1:i-1);L[i].focus();}});
  btn.addEventListener("keydown",function(e){if(e.key==="ArrowDown"){e.preventDefault();if(pop.hidden)open();var f=pop.querySelector("button");if(f)f.focus();}});
  window.addEventListener("resize",function(){if(!pop.hidden)place();});window.addEventListener("hashchange",close);
  var nav=document.querySelector("nav.tabs");if(nav&&window.MutationObserver)[].forEach.call(nav.querySelectorAll("a[data-view]"),function(a){new MutationObserver(mark).observe(a,{attributes:true,attributeFilter:["aria-current"]});});mark();if(nav)nav.addEventListener("scroll",function(){if(!pop.hidden)place();});window.addEventListener("scroll",function(){if(!pop.hidden)place();},{passive:true});}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();})();</script>
'''
if 'id="tmenu-js"' not in s:
    assert s.count("</body>") == 1
    s = s.replace("</body>", CSS_JS + "</body>")
open(path, "w", encoding="utf-8").write(s)
print("done", len(s))
