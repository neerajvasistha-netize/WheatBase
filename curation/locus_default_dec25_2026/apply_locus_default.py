#!/usr/bin/env python3
"""Locus viewer: default trait on a plain visit, records open and restricted after a tap on the wheat plant.

Owner request, 25 Dec 2026 18:53: "in locus viewer, pigmentation should be default. but during the taping of trait on plants,
record should open and restrict. If we want see record from home, that should be open by default trait".

Before: a tap on a plant part restricted the Locus viewer to that part's traits but left the records table collapsed, and the
restriction stayed for every later visit (Home -> Locus viewer showed e.g. "38 traits" instead of Pigmentation).
Now:
1. Plant tap (and the "Show these loci in the Locus viewer" button): the filters are cleared, the Locus viewer opens restricted to the part's
   traits, the records table is opened ("Hide records") and the page scrolls to the filter row above the records.
2. Plain visits from another page (Home tiles and links, Tools menu, tool pill bar) first call window.WTM_locusDefault(): the same as
   "Clear filters" (default trait = Pigmentation, no search, chromosome, class or interval) with the records table collapsed.
   Visits that carry their own state (Home search, Major genes hits, assistant, plant tap, the tour) are unchanged.
   Clicking Locus viewer while already in it changes nothing.
Idempotent patch of web/index.html (guards: id="locus-default-js").
"""
import pathlib
P = pathlib.Path(__file__).resolve().parents[2] / "web" / "index.html"
h = P.read_text(encoding="utf-8")
if 'id="locus-default-js"' in h:
    print("already applied"); raise SystemExit

def sub(old, new, count=1):
    global h
    assert h.count(old) == count, (h.count(old), old[:80])
    h = h.replace(old, new)

# 1. plant tap: clean filters, open the records
sub('''["#q","#fChr","#fFrom","#fTo"].forEach(s=>{const e=document.querySelector(s);if(e)e.value="";});''',
    '''["#q","#fChr","#fFrom","#fTo","#fGrade","#fCur"].forEach(s=>{const e=document.querySelector(s);if(e)e.value="";});st.mapD=null;''')
sub('''st.dOn=new Set(names);renderLegend();renderTable();
  if(location.hash!=="#locus")location.hash="#locus";
  setTimeout(()=>{window.scrollTo(0,0);},60);}
function pick(id)''',
    '''st.dOn=new Set(names);renderLegend();renderTable();
  const rw=document.getElementById("recWrap"),sb=document.getElementById("showRec");
  if(rw&&rw.hidden){rw.hidden=false;if(sb){sb.textContent="Hide records";sb.setAttribute("aria-expanded","true");}}
  if(location.hash!=="#locus")location.hash="#locus";
  setTimeout(()=>{const f=document.getElementById("homeFilt");window.scrollTo(0,f?Math.max(0,f.getBoundingClientRect().top+window.scrollY-84):0);},150);}
function pick(id)''')

# 2. plain visits reset to the default trait
sub('''if(p[0]==="v")location.hash="#"+p[1];''',
    '''if(p[0]==="v"){if(p[1]==="locus"&&location.hash!=="#locus"&&window.WTM_locusDefault)window.WTM_locusDefault();location.hash="#"+p[1];}''')
sub('''if(k==="view"){location.hash="#"+id;return;}''',
    '''if(k==="view"){if(id==="locus"&&location.hash!=="#locus"&&window.WTM_locusDefault)window.WTM_locusDefault();location.hash="#"+id;return;}''', count=2)

# 3. the helper itself, right after the plant script
js = '''<script id="locus-default-js">
/* Locus viewer: back to the default view (default trait Pigmentation, no filters, records collapsed). Used by plain visits from other pages. */
window.WTM_locusDefault=function(){
  try{var rs=document.getElementById("reset");if(rs)rs.click();
    var rw=document.getElementById("recWrap"),sb=document.getElementById("showRec");
    if(rw&&!rw.hidden){rw.hidden=true;if(sb){sb.textContent="Show records";sb.setAttribute("aria-expanded","false");}}}catch(e){}};
</script>'''
sub('<!-- plant-js:end -->', '<!-- plant-js:end -->\n' + js)
P.write_text(h, encoding="utf-8")
print("applied")
