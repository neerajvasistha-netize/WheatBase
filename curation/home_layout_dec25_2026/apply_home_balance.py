"""Home: no empty space at the bottom of the left column (owner, 25 Dec 2026: "no empty space require, arrange and manage the home").
(1) Two real news items (trait search; searchable trait box in Contribute > Add a record) go on top of the WheatBase news list.
(2) The left column stretches to the height of the right column: the bottom cards (Reference assembly + Records by trait group, and news)
    share the free height, the 'Open the Locus viewer' button and 'More news and changes' link sit at the foot of their cards.
Idempotent (marker /*home-balance*/). Run from the repo root after apply_home_trim.py: python3 -I curation/home_layout_dec25_2026/apply_home_balance.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if "/*home-balance*/" in h:
    print("already applied");sys.exit(0)
old='<ul class="mgnews">\n'
assert h.count(old)==1
new=old+('          <li><time>25 Dec 2026</time><b>Search finds traits: type fertility restoration, restorer, CMS or hybrid necrosis in the Locus viewer search box.</b></li>\n'
         '          <li><time>25 Dec 2026</time><b>Contribute, Add a record: the trait box is alphabetical, searchable by typing and accepts a new trait.</b></li>\n')
h=h.replace(old,new,1)
css='''/*home-balance*/
.mgmain{align-items:stretch}
.mgmain>div:first-child{display:flex;flex-direction:column;min-width:0}
.mgmain>div:first-child>.mgcards{flex:1 1 auto;align-items:stretch}
.mgcol>.mgcard.rose{flex:1 1 auto;display:flex;flex-direction:column}
.mgcol>.mgcard.rose>.btn{margin-top:auto;align-self:flex-start}
.mgcards>.mgcard.green{display:flex;flex-direction:column}
.mgcards>.mgcard.green>.mgmore{margin-top:auto;padding-top:10px}
'''
end='</style>'
i=h.index('<style id="plant-css">'); j=h.index(end,i)
h=h[:j]+css+h[j:]
open(P,"w",encoding="utf-8").write(h)
print("applied")
