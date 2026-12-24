from common import *
# ---- Rebetzke 2001, Table 5 (Cranbrook x Halberd DH). Rows matched on chromosome and the phenotypic % variance.
NEWCLS['Seedling internode length']=('#7a9a4b','Agronomic')
NEWCLS['Leaf 1 length']=('#5f8f5a','Agronomic')
NEWCLS['Leaf 1 width']=('#6aa06a','Agronomic')
def reb(i,trait,cls,mk,arm,lr,pv,gv):
    D(i,name=mk,marker=mk,trait=trait,cls=cls,pve=pv,stat=f'LR {lr}',
      why=f"Table 5 of the source row '{trait}', arm {arm}, nearest marker {mk}, likelihood ratio {lr}, {pv}% phenotypic ({gv}% genotypic) variance. The earlier name was the first word of the trait name.")
reb('EXB084570','Coleoptile length (8°C)','Coleoptile length','XcsME1','4BS',26,20,27)
reb('EXB084573','Coleoptile length (11°C)','Coleoptile length','XcsME1','4BS',27,21,28)
reb('EXB084576','Coleoptile length (15°C)','Coleoptile length','XcsME1','4BS',38,24,34)
reb('EXB084579','Coleoptile length (19°C)','Coleoptile length','XcsME1','4BS',67,38,45)
reb('EXB084582','Seedling internode length (+GA)','Seedling internode length','XcsME1','4BS',140,61,68)
reb('EXB084583','Seedling internode length (+GA)','Seedling internode length','XksuC2','4BL',54,34,38)
reb('EXB084585','Leaf 1 length (+GA)','Leaf 1 length','XcsME1','4BS',93,49,54)
reb('EXB084589','Leaf 1 width','Leaf 1 width','P38/M51-1','5BL',18,13,42)
reb('EXB084594','Spike compactness','Spike compactness','P37/M49-2','2DS',27,16,18)
# ---- Ayala et al. 2002 (Euphytica 128:249), Tables 3 (Opata x Synthetic, ITMI) and 4 (Frontana x INIA 66). Same ten rows in two source keys.
def ay(i,tab,trait,iv,pos,lr,r2,pv_old=None):
    pop='Opata x synthetic (ITMI)' if tab==3 else 'Frontana x INIA 66'
    extra=''
    if pv_old is not None: extra=f" The earlier value {pv_old[0]} was the {pv_old[1]} column, not the R2."
    D(i,name=iv,marker=iv,trait=f'BYDV tolerance: {trait}',cls='Barley yellow dwarf virus',pve=r2,stat=f'LR {lr}',
      why=f"Table {tab} ({pop}) row '{trait}', marker interval {iv}, QTL position {pos} cM, likelihood ratio {lr}, R2 {r2}%. Traits are tolerance to BYDV-PAV-Mex expressed relative to the non-inoculated control; the earlier name and class were fragments of the trait name and an umbrella class."+extra)
rows=[('No. of tillers',3,'bcd1103 – wg90','64',13.7,9.8,(5.3,'QTL effect')),
('Height (4D)',3,'cdo949 – fba177b','9',9.0,7.2,None),
('Biomass (2D)',3,'bcd1970b – bcd18a','158',20.1,15.8,None),
('Yield (2D)',3,'bcd1970b – bcd18a','159',18.4,14.6,None),
('Yellowing (2D)',3,'bcd611 – bcd102a','139',18.7,10.5,None),
('Dwarfism',3,'wg546a – kabaG','61',12.9,5.6,None),
('Biomass reduction (2B)',3,'kabaG','65',11.1,7.2,None),
('Biomass reduction (3B)',3,'wg69a – wg818','125',12.2,10.5,None),
('Height (4B)',4,'pACCmCTA7','34.0',14.9,4.1,(14.9,'likelihood ratio')),
('Yellowing (7D)',4,'Ltn','83.0',10.6,7.0,None)]
for ids in (['EXB083424','EXB083425','EXB083427','EXB083430','EXB083437','EXB083441','EXB083443','EXB083444','EXB083446','EXB083449'],
            ['EXB084497','EXB084498','EXB084500','EXB084503','EXB084510','EXB084514','EXB084516','EXB084517','EXB084519','EXB084522']):
    for i,(t,tab,iv,pos,lr,r2,po) in zip(ids,rows):
        ay(i,tab,t.split(' (')[0] if 'Biomass reduction' not in t else 'Biomass reduction',iv,pos,lr,r2,po)
