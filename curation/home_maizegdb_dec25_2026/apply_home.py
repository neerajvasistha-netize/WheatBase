#!/usr/bin/env python3
"""Rebuild the WheatBase Home view (#v-browse) in the layout style of the MaizeGDB beta home page.

Idempotent: the block between <!-- mghome:start --> and <!-- mghome:end --> is replaced if it is already there.
Run:  python3 -I curation/home_maizegdb_dec25_2026/apply_home.py web/index.html
Layout idea only (search strip, welcome banner, tabbed icon tiles, side cards, number cards); colours, icons,
text and the wheat illustration are WheatBase's own.
"""
import re, sys, html, pathlib

HERE = pathlib.Path(__file__).resolve().parent
path = pathlib.Path(sys.argv[1])
s = path.read_text(encoding="utf-8")
css = (HERE / "home_css.css").read_text(encoding="utf-8")

# ---------------------------------------------------------------- icons (24x24 stroke glyphs)
G = {
 "locus":  '<rect x="8" y="3" width="8" height="18" rx="4"/><path d="M8 9h8M8 15h8"/>',
 "genome": '<path d="M7 3c0 6 10 6 10 9s-10 3-10 9"/><path d="M17 3c0 6-10 6-10 9s10 3 10 9"/><path d="M9 7.5h6M9 16.5h6"/>',
 "mqtl":   '<path d="M4 6h9M7 11h12M5 16h8M9 21h10"/><path d="M12 3v18" stroke-dasharray="1 3"/>',
 "mgwas":  '<path d="M4 20v-5M8 20V9M12 20V4M16 20v-8M20 20V7"/>',
 "mega":   '<circle cx="12" cy="12" r="3"/><circle cx="12" cy="12" r="8"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
 "cand":   '<circle cx="11" cy="11" r="6"/><path d="M16 16l5 5M8.5 11h5M11 8.5v5"/>',
 "region": '<rect x="3" y="8" width="18" height="8" rx="1.5"/><path d="M7 8v3M11 8v4M15 8v3M19 8v4"/>',
 "marker": '<path d="M12 21s-6-6-6-11a6 6 0 0112 0c0 5-6 11-6 11z"/><circle cx="12" cy="10" r="2"/>',
 "annot":  '<path d="M4 20l1-4L16 5l3 3L8 19z"/><path d="M14 7l3 3"/>',
 "major":  '<circle cx="8" cy="12" r="4"/><path d="M12 12h9M18 12v3.5M15 12v2.5"/>',
 "genes":  '<path d="M3 9h12V6l6 6-6 6v-3H3z"/>',
 "pcr":    '<path d="M3 8h16m-3.5-3.5L19 8l-3.5 3.5"/><path d="M21 16H5m3.5-3.5L5 16l3.5 3.5"/>',
 "expr":   '<rect x="3" y="3" width="7" height="7" rx="1.2"/><rect x="14" y="3" width="7" height="7" rx="1.2"/><rect x="3" y="14" width="7" height="7" rx="1.2"/><rect x="14" y="14" width="7" height="7" rx="1.2"/>',
 "enrich": '<path d="M4 6h15M4 12h10M4 18h6"/>',
 "net":    '<circle cx="6" cy="6" r="2.5"/><circle cx="18" cy="8" r="2.5"/><circle cx="12" cy="18" r="2.5"/><path d="M8.2 7l7.6.7M7.3 8.2l3.5 7.6M16.7 10.2l-3.5 5.6"/>',
 "conv":   '<path d="M4 8h14m-3.5-3.5L18 8l-3.5 3.5"/><path d="M20 16H6m3.5-3.5L6 16l3.5 3.5"/>',
 "paper":  '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h7M9 16h7"/>',
 "down":   '<path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 20h14"/>',
 "about":  '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.6v.4"/>',
 "plus":   '<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>',
 "cite":   '<path d="M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3z"/><path d="M9 9h6M9 13h6"/>',
 "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
 "flag":   '<path d="M5 21V4M5 4h12l-3 4 3 4H5"/>',
 "tour":   '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
 "trait":  '<path d="M12 21V9"/><path d="M12 9c0-3 2-5 5-5 0 3-2 5-5 5zM12 13c0-3-2-5-5-5 0 3 2 5 5 5z"/>',
 "table":  '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 10h18M9 10v9"/>',
}
GREEN = ("#1d6b45", "#43a06a")
TEAL = ("#1f6f84", "#3ba3bb")
GOLD = ("#9a6b00", "#d9a52b")
ROSE = ("#a63d2a", "#d9694f")


def tile(label, sub, ico, col, go, hot=False, new=False):
    a, b = col
    return (f'<a class="mgtile{" hot" if hot else ""}" role="link" tabindex="0" data-go="{go}">'
            f'{"<span class=mgnew>New</span>" if new else ""}'
            f'<span class="mgic" style="--a:{a};--b:{b}"><svg viewBox="0 0 24 24" aria-hidden="true">{G[ico]}</svg></span>'
            f'<span>{html.escape(label)}</span>{f"<small>{html.escape(sub)}</small>" if sub else ""}</a>')


QUICK = [
 tile("Locus viewer", "map and records", "locus", GREEN, "v:locus", hot=True, new=True),
 tile("Genome browser and BLAST", "", "genome", TEAL, "v:sequence"),
 tile("Meta-QTL", "", "mqtl", GREEN, "t:genetic:pmq"),
 tile("Meta-GWAS", "", "mgwas", GREEN, "t:genetic:pmg"),
 tile("Mega locus viewer", "", "mega", GREEN, "t:genetic:pmi"),
 tile("Candidate gene mapping", "", "cand", GREEN, "v:finemap"),
 tile("Genomic interval search", "", "region", GREEN, "v:region"),
 tile("Marker mapping", "", "marker", GREEN, "t:genetic:markers"),
 tile("Annotate GWAS/QTL hits", "", "annot", GREEN, "t:genetic:anno"),
 tile("Major genes explorer", "", "major", GREEN, "t:genetic:sgene"),
 tile("Genes", "", "genes", TEAL, "t:genomic:genes"),
 tile("PCR primer design", "", "pcr", TEAL, "t:genomic:pcr"),
 tile("In-silico expression", "DEGs", "expr", TEAL, "t:genomic:expr"),
 tile("Enrichment", "", "enrich", TEAL, "t:genomic:enrich"),
 tile("Network and response map", "", "net", TEAL, "t:genomic:netmap"),
 tile("Coordinate converter", "", "conv", TEAL, "t:genomic:conv"),
]
RESOURCES = [
 tile("Papers to curate", "", "paper", GOLD, "v:papers"),
 tile("Downloads", "", "down", GOLD, "v:downloads"),
 tile("About and changes", "", "about", GOLD, "v:about"),
 tile("Contribute data", "with proof", "plus", GOLD, "a:contribute"),
 tile("How to cite", "", "cite", GOLD, "a:cite"),
 tile("Data use", "", "shield", GOLD, "a:use"),
 tile("Curation notice", "", "flag", GOLD, "a:notice"),
 tile("Guided tour", "", "tour", GOLD, "a:tour"),
]
TASKS = [
 tile("Find loci for a trait", "", "trait", ROSE, "v:locus"),
 tile("Look up a gene, marker or region", "", "genome", ROSE, "v:sequence"),
 tile("See what lies in a region", "", "region", ROSE, "v:region"),
 tile("Combine QTL into meta-QTL", "", "mqtl", ROSE, "t:genetic:pmq"),
 tile("Annotate my GWAS hits", "", "annot", ROSE, "t:genetic:anno"),
 tile("Pick candidate genes", "", "cand", ROSE, "v:finemap"),
 tile("Design primers", "", "pcr", ROSE, "t:genomic:pcr"),
 tile("Browse a table of records", "", "table", ROSE, "v:locus"),
]

SEARCH_ICON = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" '
               'stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M16 16l5 5"/></svg>')

# wheat ear illustration (own drawing)
def ear():
    g = ['<svg class="mgear" viewBox="0 0 150 130" role="img" aria-label="Wheat ears">']
    def one(x, y, scale, rot):
        out = [f'<g transform="translate({x} {y}) rotate({rot}) scale({scale})">',
               '<path d="M0 0V-96" stroke="#9a7a1c" stroke-width="2.4" fill="none" stroke-linecap="round"/>']
        for i in range(8):
            yy = -34 - i * 8.2
            for sx in (-1, 1):
                out.append(f'<ellipse cx="{sx*5.2}" cy="{yy}" rx="3.6" ry="7.2" transform="rotate({sx*24} {sx*5.2} {yy})" fill="#e3b341" stroke="#9a7a1c" stroke-width=".9"/>')
                out.append(f'<path d="M{sx*6.4} {yy-6}L{sx*13} {yy-30}" stroke="#c99a1f" stroke-width=".9" fill="none" stroke-linecap="round"/>')
        out.append('<ellipse cx="0" cy="-102" rx="3" ry="6.2" fill="#e3b341" stroke="#9a7a1c" stroke-width=".9"/>')
        out.append('<path d="M0 -106L0 -126" stroke="#c99a1f" stroke-width=".9" fill="none"/>')
        out.append('</g>')
        return ''.join(out)
    g.append(one(52, 128, .82, -14))
    g.append(one(96, 128, .82, 13))
    g.append(one(74, 130, 1.0, 0))
    g.append('</svg>')
    return ''.join(g)


HOME = f'''<!-- mghome:start -->
<div class="mghome" id="mgHome">
  <div class="mgsearch">
    <span class="mgs-t">Search WheatBase</span>
    <div class="mgpills"><button type="button" data-go="v:downloads">Downloads</button><button type="button" data-go="a:contribute">Contribute</button></div>
    <form class="mgs-form" id="mgsForm" role="search" autocomplete="off">
      <select id="mgsScope" aria-label="What to search">
        <option value="records">Loci and records</option>
        <option value="genome">Genome browser (gene, marker, region)</option>
        <option value="papers">Papers</option>
        <option value="ask">Ask the assistant</option>
      </select>
      <input id="mgsIn" type="search" placeholder="Search loci, QTL, genes, markers, traits, papers ..." aria-label="Search WheatBase">
      <button type="submit" aria-label="Search">{SEARCH_ICON}</button>
    </form>
    <div class="mgs-sug">Try
      <button type="button" data-q="Tsn1" data-s="records">Tsn1</button>
      <button type="button" data-q="Fhb1" data-s="records">Fhb1</button>
      <button type="button" data-q="6A:26.5-26.8" data-s="genome">6A:26.5-26.8</button>
      <button type="button" data-q="Which loci control spot blotch resistance?" data-s="ask">Which loci control spot blotch resistance?</button>
    </div>
  </div>

  <section class="mgwel" aria-labelledby="mgWelT">
    <div>
      <h1 id="mgWelT">Welcome to WheatBase!</h1>
      <p>WheatBase is a physical genomic atlas of published wheat trait loci. It places QTL, marker–trait associations and named genes from the literature on the Chinese Spring reference genome (IWGSC RefSeq v2.1), so that loci for disease and pest resistance, abiotic stress, yield, grain quality and other traits can be compared on one map. Use the tools below to view loci, build meta-QTL, annotate your own GWAS hits, pick candidate genes and design primers.</p>
      <div class="mglinks"><a data-go="a:contribute" role="link" tabindex="0">Contribute your data</a><a data-go="a:cite" role="link" tabindex="0">Cite WheatBase</a><a href="mailto:neeraj.vasistha@rgu.ac.in">Contact us</a></div>
    </div>
    {ear()}
  </section>

  <div class="mgmain">
    <div>
      <div class="mgqh">
        <h2 id="mgQH">Quick Links</h2>
        <div class="mgseg" role="tablist" aria-label="Home shortcuts">
          <button type="button" role="tab" aria-selected="true" data-tab="quick">Quick Links</button>
          <button type="button" role="tab" aria-selected="false" data-tab="res">Key Resources</button>
          <button type="button" role="tab" aria-selected="false" data-tab="task">Common Tasks</button>
        </div>
      </div>
      <div class="mgtiles" data-pane="quick">{''.join(QUICK)}</div>
      <div class="mgtiles" data-pane="res" hidden>{''.join(RESOURCES)}</div>
      <div class="mgtiles" data-pane="task" hidden>{''.join(TASKS)}</div>
      <h3 class="mgdbh">Related wheat resources</h3>
      <div class="mgdbs">
        <a class="mgdb" href="https://graingenes.org" target="_blank" rel="noopener"><i style="background:#9a6b00">G</i><div><b>GrainGenes</b><span>Wheat, barley, rye and oat genetics</span></div></a>
        <a class="mgdb" href="https://plants.ensembl.org/Triticum_aestivum/Info/Index" target="_blank" rel="noopener"><i style="background:#1f6f84">E</i><div><b>Ensembl Plants</b><span>Triticum aestivum genome and genes</span></div></a>
        <a class="mgdb" href="https://urgi.versailles.inra.fr/" target="_blank" rel="noopener"><i style="background:#1d6b45">U</i><div><b>URGI</b><span>IWGSC wheat reference resources</span></div></a>
      </div>
    </div>
    <aside class="mgside" aria-label="WheatBase highlights">
      <div class="mgcard gold">
        <h3>Reference assembly</h3>
        <div class="mgbig">IWGSC CS RefSeq v2.1</div>
        <p class="mgsub">Chinese Spring. Positions can also be shown on RefSeq v1.0 and on 13 other wheat cultivar genomes.</p>
        <div class="mglk"><a data-go="v:locus" role="link" tabindex="0">Locus viewer</a><a data-go="v:sequence" role="link" tabindex="0">Genome browser</a><a data-go="t:genomic:conv" role="link" tabindex="0">Coordinate converter</a></div>
      </div>
      <div class="mgcard rose">
        <h3>Records by trait group</h3>
        <div id="mgTrait" aria-live="polite"></div>
        <button class="btn" type="button" data-go="v:locus">Open the Locus viewer</button>
      </div>
      <div class="mgcard green">
        <h3>WheatBase news</h3>
        <ul class="mgnews">
          <li><time>25 Dec 2026</time><b>Insect pests and nematodes are now separate trait groups, with one class for each organism.</b></li>
          <li><time>25 Dec 2026</time><b>The Locus viewer joins the Genetic tools, and the Home wheat plant links loci to plant parts.</b></li>
          <li><time>24 Dec 2026</time><b>PCR primer design: Standard, AS-PCR compatible, KASP compatible, GEAR and Dual-GEAR.</b></li>
        </ul>
        <p class="mgmore"><a data-go="v:about" role="link" tabindex="0">More news and changes</a></p>
      </div>
    </aside>
  </div>

  <!-- plant:start -->
'''

# the existing plant panel stays exactly as it is
m = re.search(r'<!-- plant:start -->\s*(<div class="panel plantpanel" id="plantPanel">.*?)<!-- plant:end -->', s, re.S)
if not m:
    # already converted: take the panel from inside the mghome block
    m = re.search(r'<!-- plant:start -->\s*(<div class="panel plantpanel" id="plantPanel">.*?)<!-- plant:end -->', s, re.S)
assert m, "plant panel not found"
plant = m.group(1)

TAIL = '''<!-- plant:end -->

  <div class="mgstats" id="stats"></div>
  <p class="mgrel">Release <b>v1.0 · November 2026</b> · Reference assembly IWGSC RefSeq v2.1</p>
</div>
<!-- mghome:end -->'''

block = HOME + plant + TAIL

if '<!-- mghome:start -->' in s:
    s = re.sub(r'<!-- mghome:start -->.*?<!-- mghome:end -->', lambda _m: block, s, count=1, flags=re.S)
else:
    old = re.search(r'\s*<div class="stats" id="stats"></div>\s*<!-- plant:start -->.*?<!-- plant:end -->', s, re.S)
    assert old, "old Home block not found"
    s = s[:old.start()] + "\n  " + block + s[old.end():]

# stylesheet
cssblock = '<style id="mghome-css">\n' + css + '</style>\n'
if '<style id="mghome-css">' in s:
    s = re.sub(r'<style id="mghome-css">.*?</style>\n', lambda _m: cssblock, s, count=1, flags=re.S)
else:
    s = s.replace('<style id="plant-css">', cssblock + '<style id="plant-css">', 1)

# number cards, filled from the live records
new_rs = '''function renderStats(){const all=Object.values(st.reports);const loci=computeLoci(all);const cl=clusters(loci);
  const anch=all.filter(r=>anchored(r,st.asm)).length;const studies=new Set(all.map(r=>r.source)).size;
  const nf=n=>Number(n).toLocaleString("en-US");
  const papers=studies+Object.values(st.papers).filter(p=>/^(No positions available|Not relevant)$/.test(p.status||"")).length;
  const items=[[all.length,"Reports","Published QTL, marker–trait associations and genes","#1d6b45"],
   [anch,"With a physical position","Placed on IWGSC RefSeq v2.1 and RefSeq v1.0","#9a6b00"],
   [loci.length,"Merged loci","Overlapping reports of one trait on one chromosome","#1f6f84"],
   [papers,"Papers reviewed","Sources behind the records","#a63d2a"],
   [new Set(all.map(r=>r.disease)).size,"Traits","Each class names one trait","#6b4e9e"],
   [cl.length,"Shared regions","Where loci of more than one trait overlap","#4a6e22"]];
  $("#stats").innerHTML=items.map(([n,t,d,c])=>`<div class="mgstat" style="--c:${c}"><b>${nf(n)}</b><strong>${t}</strong><span>${d}</span></div>`).join("");
  try{renderHomeTraits(all);}catch(e){}}
function renderHomeTraits(all){const el=$("#mgTrait");if(!el)return;
  const sec={};DIS.forEach(d=>{sec[d[0]]=d[2];});const top={};TRAIT_TREE.forEach(([t,cats])=>cats.forEach(c=>c[1].forEach(x=>{top[x]=t;})));
  const cnt={};all.forEach(r=>{const g=top[sec[r.disease]];if(g)cnt[g]=(cnt[g]||0)+1;});
  const cols={"Biotic stress":"#b3472f","Abiotic stress":"#1f6f84","Other traits":"#1d6b45"};
  const names=Object.keys(cols);const tot=names.reduce((a,n)=>a+(cnt[n]||0),0)||1;
  el.innerHTML=`<div class="mgbar" role="img" aria-label="Share of records by trait group">${names.map(n=>`<i style="width:${(100*(cnt[n]||0)/tot).toFixed(2)}%;background:${cols[n]}"></i>`).join("")}</div>`+
   `<div class="mgleg">${names.map(n=>`<div><em style="background:${cols[n]}"></em>${n}<b>${(cnt[n]||0).toLocaleString("en-US")}</b></div>`).join("")}</div>`;}'''
rs = re.search(r'function renderStats\(\)\{.*?\n(?=const TRAIT_TREE=)', s, re.S)
assert rs, "renderStats not found"
old_rs = rs.group(0)
# keep anything the old function ended with beyond the stats line (it is one statement block)
s = s.replace(old_rs, new_rs + "\n", 1)

# Home behaviour (tiles, tabs, search); plain script, uses only the DOM, location.hash and page globals when present
JS = r'''<script id="mghome-js">
(function(){
  var root=document.getElementById("mgHome");if(!root)return;
  function Q(s){return document.querySelector(s);}
  function toolsGo(grp,id){
    location.hash="#"+grp;var n=0;
    (function t(){var b=document.querySelector('.view.on .gbtn[data-gid="'+id+'"]');
      if(b&&b.dataset.gg===grp){b.click();return;}
      if(n++<40)setTimeout(t,60);})();}
  function act(a){
    if(a==="contribute"){if(window.WTM_contribute)window.WTM_contribute("new");}
    else if(a==="cite"){var c=document.getElementById("citeTxt");if(c)c.scrollIntoView({behavior:"smooth",block:"center"});}
    else if(a==="use"){var g=document.querySelector(".foot .foot-grid > div:nth-child(3)");if(g)g.scrollIntoView({behavior:"smooth",block:"center"});}
    else if(a==="notice"){var b=document.getElementById("cnOpen");if(b)b.click();}
    else if(a==="tour"){assistant(function(){var x=document.getElementById("asTour");if(x)x.click();});}}
  function assistant(cb){var pn=document.getElementById("asPanel");
    if(!pn||pn.hidden){var f=document.querySelector(".as-fab");if(f)f.click();}
    setTimeout(cb,120);}
  function go(code){
    var p=String(code||"").split(":");
    if(p[0]==="v")location.hash="#"+p[1];
    else if(p[0]==="t")toolsGo(p[1],p[2]);
    else if(p[0]==="a")act(p[1]);
    if(p[0]!=="a")setTimeout(function(){window.scrollTo(0,0);},60);}
  root.addEventListener("click",function(e){
    var el=e.target.closest("[data-go]");if(el&&root.contains(el)){e.preventDefault();go(el.getAttribute("data-go"));return;}
    var tb=e.target.closest(".mgseg button");if(tb){showTab(tb.dataset.tab);return;}
    var ch=e.target.closest(".mgs-sug button");if(ch){Q("#mgsIn").value=ch.dataset.q;Q("#mgsScope").value=ch.dataset.s;search();}});
  root.addEventListener("keydown",function(e){
    if((e.key==="Enter"||e.key===" ")&&e.target.matches&&e.target.matches(".mgtile,.mglk a,.mglinks a,.mgmore a")){e.preventDefault();var c=e.target.getAttribute("data-go");if(c)go(c);}});
  function showTab(k){
    var names={quick:"Quick Links",res:"Key Resources",task:"Common Tasks"};
    root.querySelectorAll(".mgseg button").forEach(function(b){b.setAttribute("aria-selected",b.dataset.tab===k?"true":"false");});
    root.querySelectorAll(".mgtiles").forEach(function(p){p.hidden=p.dataset.pane!==k;});
    var h=document.getElementById("mgQH");if(h)h.textContent=names[k]||"Quick Links";}
  function fire(el){el.dispatchEvent(new Event("input",{bubbles:true}));}
  function search(){
    var q=Q("#mgsIn").value.trim(),sc=Q("#mgsScope").value;if(!q)return;
    if(sc==="records"){var i=Q("#q");if(i){i.value=q;fire(i);}location.hash="#locus";setTimeout(function(){window.scrollTo(0,0);},60);}
    else if(sc==="genome"){location.hash="#sequence";var n=0;(function t(){var i=Q("#gbQ"),b=Q("#gbFind");if(i&&b&&i.offsetParent){i.value=q;b.click();window.scrollTo(0,0);return;}if(n++<40)setTimeout(t,60);})();}
    else if(sc==="papers"){var p=Q("#pq");if(p){p.value=q;fire(p);}location.hash="#papers";setTimeout(function(){window.scrollTo(0,0);},60);}
    else{assistant(function(){var i=document.getElementById("asIn"),f=document.getElementById("asF");
      if(i&&f){i.value=q;if(f.requestSubmit)f.requestSubmit();else f.dispatchEvent(new Event("submit",{cancelable:true,bubbles:true}));}});}}
  Q("#mgsForm").addEventListener("submit",function(e){e.preventDefault();search();});
})();
</script>
'''
if '<script id="mghome-js">' in s:
    s = re.sub(r'<script id="mghome-js">.*?</script>\n', lambda _m: JS, s, count=1, flags=re.S)
else:
    s = s.replace('<!-- mghome:end -->', '<!-- mghome:end -->\n' + JS, 1)

path.write_text(s, encoding="utf-8")
print("Home rebuilt:", len(s), "bytes")
