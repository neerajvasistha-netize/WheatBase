"""Jasudasu et al. 2014 (owner asked for 'Jayasudha et al. 2014'): validation of Xgwm148 (QSb.bhu-2B) and Xgwm111 (QSb.bhu-7D)
for spot blotch resistance in 40 wheat genotypes against Bipolaris sorokiniana seed spore load. From the KrishiKosh record
(abstract); positions of the markers from the atlas marker table, as for the original QTL records of Kumar et al. 2009/2010."""
import json,os,sys
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
def rec(i,name,ch,mk,mb,band,q):
    res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    return {"id":i,"name":name,"cls":"QTL","disease":"Spot blotch","chr":ch,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":mk,"pve":"","stat":"",
      "source":"SX_JASUDASU2014","grade":"C","curation":"KrishiKosh record of Jasudasu et al. 2014 (abstract), added at the owner's request, Dec 2026",
      "evidence":f"Validation of {mk} for {q} in 40 genotypes of the Wheat Association Mapping panel (Varanasi): {band} band in the resistant cultivar; compared with B. sorokiniana seed spore load",
      "note":f"Marker validation of the spot blotch resistance QTL {q} (first mapped by Kumar et al.) by Jasudasu et al. (2014): {mk} was polymorphic across 40 genotypes and gave a {band} band in the resistant cultivar; genotypes were compared with seed spore load of Bipolaris sorokiniana (nematode plate and washing methods, r = 0.8). Placed at the position of {mk} on {ch} in the atlas marker table (RefSeq v1.0; Zhao et al. 2019 J Genet). Read from the abstract only.",
      "asm":{"RefSeq v1.0":{"chr":ch,"flag":"as_reported","peak":mb},"RefSeq v2.1":o}}
reps=[rec("SX-JS001","QSb.bhu-2B (Xgwm148 validation)","2B","Xgwm148",100.8481,"170 bp","QSb.bhu-2B"),
      rec("SX-JS002","QSb.bhu-7D (Xgwm111 validation)","7D","Xgwm111",13.4603,"150 bp","QSb.bhu-7D")]
src={"SX_JASUDASU2014":{"citation":"Jasudasu GS, Chand R, Singh AK, Mishra VK, Joshi AK (2014) Efficiency of two spore counting methods and validation of SSR markers associated with spot blotch resistance. Asian Journal of Microbiology, Biotechnology & Environmental Sciences 17:227-234. http://krishi.icar.gov.in/jspui/handle/123456789/31761","url":"http://krishi.icar.gov.in/jspui/handle/123456789/31761","short":"Jasudasu et al. (2014)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx26.json','w'),ensure_ascii=False,separators=(',',':')); print('ok')
