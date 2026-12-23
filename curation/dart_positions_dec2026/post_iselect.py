"""Run in the scratch folder of aln_relaxed.py (iSelect/Axiom probe sequences from iselect_all.tdt.gz): writes snp_probe_positions_refseq_v1.tsv.gz
(same columns as the DArT tables so place_dart-style placement can use it). Accept: >=80% of the probe at >=92% identity on the stated chromosome; best hit unique (or all equal hits within 2 Mb)."""
import json,glob,gzip
rows=[]
for f in sorted(glob.glob('hits_*.json')):
    ch=f[5:-5]
    for h,hs in json.load(open(f)).items():
        m=h.split('|')[0];sc=[]
        for rs,re_,st,mlen,blen,nm,qs,qe,ql in hs:
            if (qe-qs)>=0.8*ql and mlen/blen>=0.92: sc.append((mlen-nm,rs,re_,st,mlen/blen,qe-qs,ql))
        sc.sort(reverse=True)
        if not sc: continue
        top=[x for x in sc if x[0]>=sc[0][0]-2]
        if len(top)>1 and max(x[1] for x in top)-min(x[1] for x in top)>2e6: continue
        b=top[0]
        rows.append([m,'SNP probe','NA','',b[6],ch,b[1]+1,b[2],'+' if b[3]>0 else '-',round(b[4]*100,1),b[5],1,'unique (probe alignment on the stated chromosome)'])
with gzip.open('snp_probe_positions_refseq_v1.tsv.gz','wt') as o:
    o.write('\t'.join(['Marker','Type','Chromosome (DArT consensus map 4.0)','Position (cM, map 4.0)','Sequence length (bp)','RefSeq v1.0 chromosome','Start (bp)','End (bp)','Strand','Identity (%)','Aligned length (bp)','Equal best hits','Status'])+'\n')
    for r in rows: o.write('\t'.join(map(str,r))+'\n')
print(len(rows))
