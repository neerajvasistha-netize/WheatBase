"""Srinivasa J (Jayasudha Srinivasa) et al. 2014 TAG 127:1643-1651 (doi 10.1007/s00122-014-2327-6), owner: 'Jayasudha et al. 2014'.
From the abstract only (the full QTL table needs the PDF): the three QTL named there. Marker positions from the atlas marker table;
the SNP 1101425|F|0 aligns to 3A, not 2B, so QZn.bhu-2B stays unplaced."""
import json,os,sys
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
base="Grain {el} QTL in a RIL population from Triticum spelta x T. aestivum, grain from three locations over two seasons and a greenhouse trial (seven environments) (Srinivasa et al. 2014). "
def rec(i,name,ch,dis,el,mk,pve,ev,extra,mb=None):
    r={"id":i,"name":name,"cls":"QTL","disease":dis,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":mk,"pve":pve,"stat":"",
       "source":"SX_SRINIVASA2014","grade":"C" if mb else "D","curation":"abstract of Srinivasa et al. 2014 (TAG), Dec 2026","evidence":ev,"note":base.format(el=el)+extra}
    if mb:
        res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o['peak']=res['start']
        r.update(peak=mb,asm={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':mb},'RefSeq v2.1':o})
    return r
reps=[rec("SX-SR001","QZn.bhu-2B","2B","Grain zinc (Zn)","zinc","1101425|F|0","16","Grain Zn concentration; consistently expressed across environments; PVE >16%",
          "Consistently expressed across environments; PVE >16%; closely linked to SNP 1101425|F|0. That SNP aligns to 3A (739.95 Mb) in the atlas marker table, which contradicts 2B, so the QTL is not placed; awaiting placement from the paper's map."),
      rec("SX-SR002","QZn.bhu-6A","6A","Grain zinc (Zn)","zinc","3026160|F|0","7.0","Grain Zn concentration; consistently expressed across environments; PVE 7.0%",
          "Consistently expressed across environments; PVE 7.0%; closely linked to DArT marker 3026160|F|0, placed at its position on 6A in the atlas marker table (DArT consensus map 4.0 alignment, RefSeq v1.0).",579.8119),
      rec("SX-SR003","QFe.bhu-3B","3B","Grain iron (Fe)","iron","","26.0","Grain Fe concentration; PVE 26.0%","PVE 26.0%; no linked marker given in the abstract; awaiting placement.")]
src={"SX_SRINIVASA2014":{"citation":"Srinivasa J, Arun B, Mishra VK, Singh GP, Velu G, Babu R, Vasistha NK, Joshi AK (2014) Zinc and iron concentration QTL mapped in a Triticum spelta × T. aestivum cross. Theoretical and Applied Genetics 127:1643-1651. https://doi.org/10.1007/s00122-014-2327-6","url":"https://doi.org/10.1007/s00122-014-2327-6","short":"Srinivasa et al. (2014)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx28.json','w'),ensure_ascii=False,separators=(',',':')); print('ok')
