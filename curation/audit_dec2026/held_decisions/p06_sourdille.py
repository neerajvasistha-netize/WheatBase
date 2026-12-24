from common import *
# ---- Sourdille et al. 2003 (TAG 106:530) Table 2, Courtot x Chinese Spring DH. Columns: trait, locus, chr, position (CI), r2, power, Pr(F), additive effect.
def sd(i,cls,trait,mk,chr_,r2,pf,add):
    D(i,name=mk,marker=mk,cls=cls,trait=trait,pve=r2,stat=f'Pr(F) {pf}',effect=add,
      why=f"Table 2 row {trait}, locus {mk} ({chr_}), r2 {r2}%, Pr(F) {pf}, additive value {add}. The earlier name was the trait abbreviation of the table and the stored LOD and PVE were other columns (r2, position or Pr(F) digits).")
sd('EXB077543','Grain protein content','Protein content (Prot.)','Xcdo1188','1BL',6.5,'8.70e-5','-0.31')
sd('EXB077545','Grain hardness','Grain hardness (Hard.)','Xfba92','1AL',3.1,'7.46e-4','4.0')
sd('EXB077561','Spike length','Spike length (Sl)','XksuG34','1AL',11.6,'3.89e-5','0.45')
sd('EXB077566','Spikelet number per spike','Number of spikelets (Ns)','Xfba106','2AS',9.5,'2.47e-4','-0.76')
sd('EXB077569','Spike compactness','Ear compactness (Cp)','XksuG34','1AL',9.3,'2.47e-4','-0.10')
