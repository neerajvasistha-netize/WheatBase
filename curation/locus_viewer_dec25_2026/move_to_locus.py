# Genome view and Records live only under Genetic tools > Locus viewer (not on Home). Idempotent.
# Run from the repository root: python3 -I curation/locus_viewer_dec25_2026/move_to_locus.py
import re
p='web/index.html'; s=open(p,encoding='utf-8').read()
def rep(a,b,count=1):
    global s
    assert s.count(a)==count,(s.count(a),a[:80])
    s=s.replace(a,b)
# 1. move the block into the Locus viewer host, permanently
i=s.index('<div id="gvrec">')
if s.index('id="v-locus"')>i:           # still on Home
    depth=0
    for m in re.finditer(r'<div\b|</div>',s[i:]):
        depth+=1 if m.group()=='<div' else -1
        if depth==0: j=i+m.end();break
    blk=s[i:j]; s=s[:i]+s[j:]
    rep('<div id="locusHost"></div>','<div id="locusHost">\n'+blk+'\n</div>')
# 2. the header line of the Locus viewer
rep('<span class="muted small">· the genome view and the records, the same live view and filters as on Home</span>',
    '<span class="muted small">· every locus on the 21 chromosomes (Genome view) and the full records table; filter by trait, chromosome, region or text</span>')
# 3. locusPlace is no longer needed (block is static); keep the function so route() still works
rep('function locusPlace(on){','function locusPlace(on){return;')
# 4. links that used to land on Home's map and table now open the Locus viewer
rep('execute:i=>{location.hash="#browse";if(i.diseases','execute:i=>{location.hash="#locus";if(i.diseases')
rep('[["Open the map and table",()=>{location.hash="#browse";}]]','[["Open the map and table",()=>{location.hash="#locus";}]]')
rep('const qq=$("#q");if(qq){location.hash="#home";','const qq=$("#q");if(qq){location.hash="#locus";')
# 5. guided tour: map and table steps move to the Locus viewer; one new Home step for the plant
old_tour=s[s.index('const TOUR=['):s.index('const TT={i:0')]
new_tour=old_tour
new_tour=new_tour.replace(' ["#browse","#ideo","The chromosome map',' ["#browse","#plantSvg","Home shows the wheat plant. Hover a part (spike, grain, leaves, stem and tillers, roots, flowering time, abiotic stress or the whole plant) to see the loci linked to it; click to open them in the Locus viewer."],\n ["#locus","#ideo","The chromosome map')
for sel in ('#trBtn','#q','#tbl'):
    new_tour=new_tour.replace(' ["#browse","%s",'%sel,' ["#locus","%s",'%sel)
new_tour=new_tour.replace('["#locus","#ideo","The chromosome map shows','["#locus","#ideo","The Locus viewer (Genetic tools) draws the chromosome map: it shows')
s=s.replace(old_tour,new_tour)
open(p,'w',encoding='utf-8').write(s)
print(p,len(s.encode()))
