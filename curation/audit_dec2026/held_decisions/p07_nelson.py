from common import *
# ---- Nelson et al. 2006 (Euphytica 149:145) Table 3, ITMI lines. Columns: character, location, trait name, year, chr, LOD, add. effect, R2, flanking markers.
def ne(i,cls,trait,ch,lod,eff,r2,fl,loc,yr):
    D(i,name=fl,marker=fl,cls=cls,trait=f'{trait} ({loc}{", "+yr if yr else ""})',pve=round(r2*100,1),stat=f'LOD {lod}',effect=eff,
      why=f"Table 3 row {trait} ({loc}{', '+yr if yr else ''}), chromosome {ch}, LOD {lod}, additive effect {eff}, R2 {r2}, flanked by {fl}. The earlier name was the first word of the character class and the stored PVE was the additive effect.")
ne('EXB083520','Dough extensibility','Alveogram L','1A',8.8,18.6,0.30,'Xcdo426, XksuD14.1','France','1995')
ne('EXB083522','Flour yield','Flour yield (adjusted)','4A',5.2,1.2,0.17,'XksuD9, Xcdo475','California','1995')
ne('EXB083526','Grain protein content','Grain protein','2A',4.1,0.4,0.15,'Xbcd152, Xfbb329','Mexico','')
ne('EXB083528','Sedimentation value','Zeleny score','1A',4.7,3.3,0.14,'Xcdo426, XksuD14.1','France','1997')
ne('EXB083535','Dough rheology','Mixogram envelope area','1A',3.9,6.1,0.20,'Xmwg706, Xmwg733','France','1997')
