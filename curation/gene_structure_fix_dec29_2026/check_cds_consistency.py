"""Compare, for every gene, the CDS length implied by web/gb/genes_<chr>.json (sum of the CDS segments) with the length of the
CDS stored in web/gb/cds_<chr>.txt. Prints how many agree. Usage: python3 -I check_cds_consistency.py [web dir]"""
import json,sys,os
web=sys.argv[1] if len(sys.argv)>1 else '/home/claude/wheatnhr-atlas/web'
tot=ok=0
for f in sorted(os.listdir(web+'/gb')):
    if not f.startswith('genes_'):continue
    ch=f[6:-5];rows={r[0]:r for r in json.load(open(f'{web}/gb/{f}'))}
    H=json.loads(open(f'{web}/gb/cds_{ch}.txt').readline())
    for n,l in zip(H['n'],H['l']):
        r=rows.get(n)
        if not r:continue
        c=r[5];m=sum(c[i+1]-c[i]+1 for i in range(0,len(c),2))
        tot+=1;ok+=(m==l)
print(f'genes with a stored CDS: {tot}; CDS length from the exon model equals the stored CDS length for {ok} ({100*ok/tot:.2f} %)')
