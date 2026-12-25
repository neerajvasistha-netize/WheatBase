"""Search box in the header, 25 Dec 2026 (owner's request: the search strip of the Home page "should be in the first box, just after WheatBase").
The search form (type menu, field, button) moves from the Home page strip into the green header band, directly after the WheatBase title, so it is on every page.
The "Try" examples open in a small panel under the box when the empty box is clicked. The form keeps its ids (mgsForm, mgsScope, mgsIn), so the search code of the Home script is unchanged.
The tagline ("A Trait Discovery Atlas for Wheat · release v1.0") is written in italic below the WheatBase title, as the owner asked (25 Dec 2026, 15:24 IST).
Run from the repository root:  python3 -I curation/header_search_dec25_2026/apply_header_search.py web/index.html   (idempotent)"""
import re
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n = 0

WRAP = '''    <div class="hs-wrap" id="hsWrap">
      <form class="mgs-form" id="mgsForm" role="search" autocomplete="off">
        <select id="mgsScope" aria-label="What to search">
          <option value="records">Loci and records</option>
          <option value="genome">Genome browser (gene, marker, region)</option>
          <option value="papers">Papers</option>
          <option value="ask">Ask the assistant</option>
        </select>
        <input id="mgsIn" type="search" placeholder="Search loci, QTL, genes, markers, traits, papers ..." aria-label="Search WheatBase">
        <button type="submit" aria-label="Search"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M16 16l5 5"/></svg></button>
      </form>
    </div>
'''
SUG = '''<div class="mgs-sug" id="hsSug" role="group" aria-label="Search examples" hidden>Try
  <button type="button" data-q="Tsn1" data-s="records">Tsn1</button>
  <button type="button" data-q="Fhb1" data-s="records">Fhb1</button>
  <button type="button" data-q="6A:26.5-26.8" data-s="genome">6A:26.5-26.8</button>
  <button type="button" data-q="Which loci control spot blotch resistance?" data-s="ask">Which loci control spot blotch resistance?</button>
</div>
'''
CSS = '''<style id="hsearch-css">
html body header.top.hero .brand{flex-direction:column;align-items:flex-start;gap:0}
html body header.top.hero .eyebrow{display:block!important;margin:1px 0 0!important;padding:0 0 0 54px!important;background:none!important;border:0!important;border-radius:0!important;font:italic 500 12.5px/1.25 var(--body)!important;letter-spacing:0!important;text-transform:none!important;color:rgba(255,255,255,.9)!important;white-space:nowrap}
html body header.top.hero .hero-in{flex-wrap:wrap;row-gap:10px}
html body .hs-wrap{flex:1 1 380px;min-width:0;max-width:760px}
html body .hs-wrap .mgs-form{width:100%;max-width:none;flex:none}
html body .hs-wrap .mgs-form input{padding:8px 12px;font-size:14.5px}
html body .hs-wrap .mgs-form select{font-size:13px;max-width:170px}
html body .hs-wrap .mgs-form button{width:46px}
html body #hsSug{position:fixed;z-index:60;box-sizing:border-box;padding:10px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.28);background:linear-gradient(120deg,#0e3a25,#1f5a3a 58%,#4a6e22);box-shadow:0 10px 30px rgba(0,0,0,.3);width:auto;min-width:260px}
html body #hsSug[hidden]{display:none}
@media (max-width:1060px){html body .hs-wrap{order:5;flex:1 1 100%;max-width:none}}
@media (max-width:700px){
  html body header.top.hero .eyebrow{white-space:normal;font-size:11.5px!important;padding-left:46px!important}
  html body header.top.hero .brand{max-width:calc(100% - 118px)}
  html body .hs-wrap .mgs-form select{max-width:118px}
}
</style>
'''
JS = '''<script id="hsearch-js">
(function(){
  var form=document.getElementById("mgsForm"),inp=document.getElementById("mgsIn"),sc=document.getElementById("mgsScope"),pop=document.getElementById("hsSug");
  if(!form||!inp||!pop)return;
  function place(){var r=form.getBoundingClientRect();pop.style.left=Math.max(8,r.left)+"px";pop.style.top=(r.bottom+6)+"px";pop.style.maxWidth=Math.min(r.width,window.innerWidth-16)+"px";}
  function show(){if(inp.value.trim())return;place();pop.hidden=false;}
  function hide(){pop.hidden=true;}
  inp.addEventListener("focus",show);
  inp.addEventListener("click",show);
  inp.addEventListener("input",function(){if(inp.value.trim())hide();else show();});
  inp.addEventListener("keydown",function(e){
    if(e.key==="Escape"){hide();}
    else if(e.key==="ArrowDown"&&!pop.hidden){var b=pop.querySelector("button");if(b){e.preventDefault();b.focus();}}});
  document.addEventListener("focusin",function(e){if(!pop.hidden&&e.target!==inp&&!pop.contains(e.target))hide();});
  document.addEventListener("mousedown",function(e){if(!pop.hidden&&e.target!==inp&&!pop.contains(e.target))hide();});
  window.addEventListener("resize",function(){if(!pop.hidden)place();});
  window.addEventListener("scroll",hide,{passive:true});
  pop.addEventListener("mousedown",function(e){if(e.target.closest("button"))e.preventDefault();});
  pop.addEventListener("keydown",function(e){
    var bs=[].slice.call(pop.querySelectorAll("button")),i=bs.indexOf(document.activeElement);
    if(e.key==="Escape"){hide();inp.focus();}
    else if(e.key==="ArrowRight"||e.key==="ArrowDown"){e.preventDefault();if(bs[i+1])bs[i+1].focus();}
    else if(e.key==="ArrowLeft"||e.key==="ArrowUp"){e.preventDefault();if(i>0)bs[i-1].focus();else inp.focus();}});
  pop.addEventListener("click",function(e){
    var ch=e.target.closest("button");if(!ch)return;
    inp.value=ch.getAttribute("data-q");sc.value=ch.getAttribute("data-s");hide();
    if(form.requestSubmit)form.requestSubmit();else form.dispatchEvent(new Event("submit",{cancelable:true,bubbles:true}));});
})();
</script>
'''

# 1. remove the Home strip
m = re.search(r'  <div class="mgsearch">\n.*?\n  </div>\n\n(?=  <div class="mgmain">)', s, re.S)
if m:
    s = s.replace(m.group(0), ""); n += 1
# 2. form after the brand in the header
if 'id="hsWrap"' not in s:
    anchor = '      <span class="eyebrow">A Trait Discovery Atlas for Wheat · release v1.0</span>\n    </div>\n'
    assert s.count(anchor) == 1
    s = s.replace(anchor, anchor + WRAP); n += 1
# 3. css, examples panel, script (replaced if they exist, so the text can be adjusted)
assert s.count("</body>") == 1
for ident, block, tag in (("hsearch-css", CSS, "style"), ("hsSug", SUG, None), ("hsearch-js", JS, "script")):
    if tag:
        m = re.search(r'<%s id="%s">.*?</%s>\n' % (tag, ident, tag), s, re.S)
    else:
        m = re.search(r'<div class="mgs-sug" id="hsSug".*?</div>\n', s, re.S)
    if m:
        if m.group(0) != block:
            s = s.replace(m.group(0), block); n += 1
    else:
        s = s.replace("</body>", block + "</body>"); n += 1
open(path, "w", encoding="utf-8").write(s)
print("changes:", n)
