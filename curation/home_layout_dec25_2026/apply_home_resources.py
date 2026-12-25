"""Home: move 'Related wheat resources' from the left column to the right column under the 'Loci by plant part' panel,
and add more wheat resources (owner request 25 Dec 2026: manage the space, add more wheat-related resources).
Each added site was opened on 25 Dec 2026 and its purpose read from its own front page (the one-line descriptions below):
IWGSC (wheatgenome.org), KOMUGI (shigen.nig.ac.jp/wheat/komugi), Gramene (gramene.org), Wheat Expression Browser (wheat-expression.com),
WheatExp (wheat.pw.usda.gov/WheatExp), WheatOmics (wheatomics.sdau.edu.cn); WheatIS (wheatis.org, described by the Wheat Initiative and Sen et al. 2020, F1000Research 9:536).
Idempotent. Run from the repo root after apply_plant_biotic.py: python3 -I curation/home_layout_dec25_2026/apply_home_resources.py"""
import re,sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if 'id="mgRes"' in h:
    print("already applied");sys.exit(0)
a=h.index('      <h3 class="mgdbh">Related wheat resources</h3>')
b=h.index('<div class="mgcards">',a)
h=h[:a]+h[b:]
R=[("G","#9a6b00","GrainGenes","https://graingenes.org","Wheat, barley, rye and oat genetics"),
   ("E","#1f6f84","Ensembl Plants","https://plants.ensembl.org/Triticum_aestivum/Info/Index","Triticum aestivum genome and genes"),
   ("U","#1d6b45","URGI","https://urgi.versailles.inra.fr/","IWGSC wheat reference resources"),
   ("I","#4a5fa8","IWGSC","https://www.wheatgenome.org/","International Wheat Genome Sequencing Consortium"),
   ("K","#a63d2a","KOMUGI","https://shigen.nig.ac.jp/wheat/komugi/","Wheat strains and genetic resources (NBRP, Japan)"),
   ("Gr","#2f7d4f","Gramene","https://www.gramene.org/","Comparative plant genomics"),
   ("X","#7a4aa0","Wheat Expression Browser","https://www.wheat-expression.com/","Gene expression across published RNA-seq studies (expVIP)"),
   ("We","#2c7a8c","WheatExp","https://wheat.pw.usda.gov/WheatExp/","Homoeologue-specific expression in polyploid wheat"),
   ("Wo","#8a6a1f","WheatOmics","http://wheatomics.sdau.edu.cn/","Wheat multi-omics platform"),
   ("Is","#3f6f2a","WheatIS","http://wheatis.org/","International Wheat Information System")]
items="\n".join(f'    <a class="mgdb" href="{u}" target="_blank" rel="noopener"><i style="background:{c}">{k}</i><div><b>{n}</b><span>{d}</span></div></a>' for k,c,n,u,d in R)
block=f'''<!-- res:start -->
<div class="panel mgres" id="mgRes">
  <h2>Related wheat resources</h2>
  <div class="mgdbs">
{items}
  </div>
</div>
<!-- res:end -->
'''
assert h.count('<!-- plant:end -->')==1
h=h.replace('<!-- plant:end -->\n','<!-- plant:end -->\n'+block,1)
css='''
/* related wheat resources: right column under the plant panel */
.mgside .mgres{margin:0;padding:14px 16px 12px;border-top:3px solid #9a6b00}
#v-browse .mgside .mgres h2{font:800 15px/1.2 var(--display);letter-spacing:0;margin:0 0 10px}
#v-browse .mgside .mgres h2::before{display:none}
.mgside .mgdbs{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.mgside .mgdb{padding:7px 9px;gap:8px;align-items:flex-start;min-width:0}
.mgside .mgdb i{width:26px;height:26px;border-radius:7px;font-size:11px}
.mgside .mgdb b{font-size:12.5px;line-height:1.2}
.mgside .mgdb span{font-size:11px;line-height:1.3;margin-top:1px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.mgside .mgdb>div{min-width:0}
@media (max-width:380px){.mgside .mgdbs{grid-template-columns:minmax(0,1fr)}}
'''
k=h.index('.mgpills{display:flex;gap:8px;margin-left:auto}')
h=h[:k]+css.lstrip("\n")+"\n"+h[k:]
open(P,"w",encoding="utf-8").write(h)
print("applied")
