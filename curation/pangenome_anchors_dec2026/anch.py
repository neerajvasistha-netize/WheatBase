import sys,gzip,re,json,mappy,os
MIN_ID,MIN_COV=0.95,0.6
HDR=re.compile(r"(?:chromosome|primary_assembly):[^:]+:([^:]+):(\d+):(\d+)"); GENE=re.compile(r"gene:(\S+)")
def chrname(c):
    m=re.search(r"([1-7][ABD])$",c.replace("chr","").replace("Chr",""));return m.group(1) if m else None
def fasta(p):
    op=gzip.open if p.endswith('.gz') else open; name=None;seq=[]
    with op(p,'rt') as fh:
        for l in fh:
            if l.startswith('>'):
                if name: yield name,''.join(seq)
                name=l[1:].strip();seq=[]
            else: seq.append(l.strip())
    if name: yield name,''.join(seq)
ref=json.load(open('/mnt/user-data/uploads/WheatNHR_liftover/output/_ref_cache.json'))['ref']
qfa='/home/claude/work/anch/query.fa'
q={n:s for n,s in fasta(qfa)}
idx=mappy.Aligner(qfa,preset='asm10')
for cds in sys.argv[1:]:
    asm=os.path.basename(cds).split('.cds.all')[0]
    out=f'/home/claude/work/anch/rest_{asm}.tsv'
    if os.path.exists(out): continue
    best={};n=0
    for name,seq in fasta(cds):
        n+=1;m=HDR.search(name);gm=GENE.search(name)
        gene=gm.group(1) if gm else name.split()[0]
        pos=(chrname(m.group(1)),(int(m.group(2))+int(m.group(3)))/2e6) if m else None
        for h in idx.map(seq):
            ident=h.mlen/max(h.blen,1);cov=(h.r_en-h.r_st)/max(len(q[h.ctg]),1)
            if ident<MIN_ID or cov<MIN_COV: continue
            cs=ref.get(h.ctg,[None])[0];same=pos is not None and pos[0]==cs;key=(same,h.mlen)
            if h.ctg not in best or key>best[h.ctg][0]: best[h.ctg]=(key,gene,pos,round(ident,4))
            break
    k=0
    with open(out+'.tmp','w') as fh:
        fh.write("v11_gene\tchr\tmid_Mb\tidentity\tcultivar_gene\n")
        for g,(key,gene,pos,ident) in best.items():
            if pos and pos[0]: fh.write("%s\t%s\t%.4f\t%s\t%s\n"%(g,pos[0],pos[1],ident,gene));k+=1
    os.rename(out+'.tmp',out); print(asm,n,k,len(q),flush=True)
