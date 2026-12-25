"""Home: no blank band in the 'Related wheat resources' panel at any width (owner, 25 Dec 2026 17:49: "fill this gap", with a screenshot
of the panel with empty space under the last card row).
Cause: in the two-column Home layout the right column grows to the height of the left one (apply_home_resources.py gives the panel
flex:1), but at widths of about 1050 to 1300 px the news card wraps onto more lines, the left column becomes up to 360 px taller than
the right, and the panel only gains blank space.
Fix (idempotent; CSS marker /*home-fit*/, script id home-fit-js):
(1) the number of WheatBase news entries shown (at least three, all of them stay on 'More news and changes') is chosen by measuring,
    for each count, the blank band under the resource cards plus any surplus blank in the news card, and keeping the count with the
    smallest total; one column layouts show every entry;
(2) the panel is a flex column and its card grid takes the free height, so any small remainder is shared by the card rows, and the news
    entries share spare height in the same way (measurements are taken with both set to their natural height, class fit-m);
(3) it re-runs on window width changes, when the Home view is shown again and when the trait card has been drawn.
Run from the repo root after apply_home_more_resources.py: python3 -I curation/home_layout_dec25_2026/apply_home_fit.py"""
import sys
P = "web/index.html"
h = open(P, encoding="utf-8").read()
if 'id="home-fit-js"' in h:
    print("already applied"); sys.exit(0)
CSS = """/*home-fit*/
.mgnews li.fit-off{display:none!important}
.mgside>.mgres{display:flex;flex-direction:column}
.mgside>.mgres>.mgdbs{flex:1 1 auto}
.mgcard.green>.mgnews{flex:1 1 auto}
.mgcard.green>.mgnews>li{display:flex;flex-direction:column;justify-content:center}
.mgmain.fit-m .mgside>.mgres{flex:none}
.mgmain.fit-m .mgcard.green>.mgnews{flex:none}
"""
i = h.index('<style id="plant-css">'); j = h.index('</style>', i)
h = h[:j] + CSS + h[j:]
JS = r'''<script id="home-fit-js">
(function(){
  var main=document.querySelector("#mgHome .mgmain");if(!main)return;
  var side=main.querySelector(".mgside"),res=document.getElementById("mgRes"),left=main.children[0];
  var news=left&&left.querySelector(".mgcard.green"),ul=news&&news.querySelector(".mgnews"),more=news&&news.querySelector(".mgmore");
  if(!side||!res||!ul||!more)return;
  var lis=[].slice.call(ul.children),busy=false,timer=0,lastW=-1;
  function show(k){lis.forEach(function(li,i){li.classList.toggle("fit-off",i>=k);});}
  function two(){return getComputedStyle(main).gridTemplateColumns.split(" ").length>1;}
  function score(){
    var gap=Math.max(0,side.getBoundingClientRect().bottom-res.getBoundingClientRect().bottom);
    var nb=Math.max(0,more.getBoundingClientRect().top-ul.getBoundingClientRect().bottom-16);
    return gap+nb;}
  function fit(){
    if(busy)return;busy=true;
    try{
      if(!main.getClientRects().length)return;
      if(!two()){show(lis.length);return;}
      main.classList.add("fit-m");
      var best=lis.length,bs=1e9,k,s;
      for(k=lis.length;k>=3;k--){show(k);s=score();if(s<bs-2){bs=s;best=k;}if(s<=2)break;}
      main.classList.remove("fit-m");show(best);
    }finally{main.classList.remove("fit-m");busy=false;}}
  function later(ms){clearTimeout(timer);timer=setTimeout(fit,ms||120);}
  if(window.ResizeObserver)new ResizeObserver(function(){var w=Math.round(main.getBoundingClientRect().width);if(w!==lastW){lastW=w;later(120);}}).observe(main);
  else window.addEventListener("resize",function(){later(150);});
  var tr=document.getElementById("mgTrait");
  if(tr&&window.MutationObserver)new MutationObserver(function(){later(60);}).observe(tr,{childList:true,subtree:true});
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(function(){later(60);});
  window.addEventListener("load",function(){later(60);setTimeout(fit,1500);setTimeout(fit,4000);});
  later(200);
})();
</script>
'''
anchor = '<script id="mghome-js">'
assert h.count(anchor) == 1, "mghome-js not found exactly once"
h = h.replace(anchor, JS + anchor, 1)
open(P, "w", encoding="utf-8").write(h)
print("applied")
