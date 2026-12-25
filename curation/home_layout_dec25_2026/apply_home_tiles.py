"""Home Quick Links: two more tool tiles, so the last row is full (owner, 25 Dec 2026: "here two hide button may also come").
Promoter finder and miRNA finder were in the Tools menu but had no Home tile; they go in front of Coordinate converter (20 tiles = 5 full rows of 4, 10 rows of 2).
Still only in the Tools menu: miRNA targets, Sequence toolkit, CAPS enzyme finder.
Idempotent. Run from the repo root: python3 -I curation/home_layout_dec25_2026/apply_home_tiles.py"""
import sys
P="web/index.html"
h=open(P,encoding="utf-8").read()
if 'data-go="t:genomic:promo"' in h:
    print("already applied");sys.exit(0)
anchor='<a class="mgtile" role="link" tabindex="0" data-go="t:genomic:conv">'
assert h.count(anchor)==1
def tile(go,svg,label):
    return (f'<a class="mgtile" role="link" tabindex="0" data-go="{go}"><span class="mgic" style="--a:#1f6f84;--b:#3ba3bb">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true">{svg}</svg></span><span>{label}</span></a>')
new=(tile("t:genomic:mirfind",'<path d="M3 15c2.2-8 4.3 8 6.5 0s4.3 8 6.5 0 3.2 4 5 0"/><path d="M5 6.5h6M13 6.5h6"/>',"miRNA finder")+
     tile("t:genomic:promo",'<path d="M4 19h16"/><path d="M6 19V9h9"/><path d="M12.5 5.5L16 9l-3.5 3.5"/>',"Promoter finder"))
h=h.replace(anchor,new+anchor,1)
open(P,"w",encoding="utf-8").write(h)
print("applied")
