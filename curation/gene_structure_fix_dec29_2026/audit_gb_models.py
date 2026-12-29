"""Audit (and with --apply, repair) the stored gene models web/gb/genes_<chr>.json against the Ensembl Plants annotation.

Why: the genome browser draws gene structures from web/gb/genes_<chr>.json, which build_gb.py had filled from the transcript
whose name ends in .1. Ensembl Plants (and the gene viewer, which reads Gramene) show the transcript tagged Ensembl_canonical,
and for about 9 % of the genes that is not .1 (.2, .3 ...). The two figures then differ in exon, UTR and CDS counts.

Input : Ensembl Plants release 63 GFF3 (IWGSC RefSeq v1.1 annotation), path given as argument:
        https://ftp.ebi.ac.uk/ensemblgenomes/pub/release-63/plants/gff3/triticum_aestivum/Triticum_aestivum.IWGSC.63.gff3.gz
Output: a report on standard output; with --apply the exon (field 5) and CDS (field 6) lists of web/gb/genes_<chr>.json are
        replaced by those of the Ensembl_canonical transcript, and a seventh field is added: the number of that transcript
        (TraesCS3B02G086000.2 -> 2), so that a figure can carry the same transcript name as Ensembl Plants.
        Start, length and strand are never changed (checked).
Usage : python3 -I audit_gb_models.py <gff3.gz> [--apply] [--webdir /path/to/web]
"""
import gzip,json,re,sys,collections,os
args=[a for a in sys.argv[1:] if not a.startswith('--')]
apply='--apply' in sys.argv
web='/home/claude/wheatnhr-atlas/web'
if '--webdir' in sys.argv: web=sys.argv[sys.argv.index('--webdir')+1]
gff=args[0]
gene={};canon={};ex=collections.defaultdict(list);cd=collections.defaultdict(list)
for ln in gzip.open(gff,'rt'):
    if ln[0]=='#':continue
    p=ln.rstrip('\n').split('\t')
    if len(p)<9:continue
    t=p[2]
    if t=='gene':
        m=re.search(r'ID=gene:([^;]+)',p[8])
        if m:gene[m.group(1)]=(int(p[3]),int(p[4]),p[6])
    elif t=='mRNA':
        m=re.search(r'ID=transcript:([^;]+)',p[8]);g=re.search(r'Parent=gene:([^;]+)',p[8])
        if m and g and 'tag=Ensembl_canonical' in p[8]:canon[g.group(1)]=m.group(1)
    elif t in('exon','CDS'):
        m=re.search(r'Parent=transcript:([^;]+)',p[8])
        if m:(ex if t=='exon' else cd)[m.group(1)].append((int(p[3]),int(p[4])))
def flat(iv,gs):return [x for a,b in sorted(iv) for x in (a-gs,b-gs)]
def counts(exf,cdf,strand):
    exons=[(exf[i],exf[i+1]) for i in range(0,len(exf),2)]
    c={'exons':len(exons),'u5':0,'cds':0,'u3':0}
    if not cdf:return c
    cs,ce=cdf[0],cdf[-1]
    for a,b in exons:
        lo=a<=min(b,cs-1);hi=max(a,ce+1)<=b
        if strand>0:c['u5']+=lo;c['u3']+=hi
        else:c['u3']+=lo;c['u5']+=hi
        c['cds']+=max(a,cs)<=min(b,ce)
    return c
tot=collections.Counter();changed=[];examples=[]
for chrom in sorted(f[6:-5] for f in os.listdir(web+'/gb') if f.startswith('genes_')):
    path=f'{web}/gb/genes_{chrom}.json'
    rows=json.load(open(path));new=[]
    for r in rows:
        num,s21,L,strand,exf,cdf=r[:6];gid=f'TraesCS{chrom}02G{num:06d}'
        g=gene.get(gid);tot['genes']+=1
        if not g or gid not in canon:
            tot['not in GFF3 or no canonical tag']+=1;new.append(r);continue
        gs,ge,st=g;sg=1 if st=='+' else -1
        if ge-gs+1!=L or sg!=strand:tot['start/length/strand differ (left untouched)']+=1;new.append(r);continue
        tid=canon[gid];nex=flat(ex[tid],gs);ncd=flat(cd[tid],gs);tn=int(tid.rsplit('.',1)[1])
        if not tid.endswith('.1'):tot['canonical is not .1']+=1
        if nex!=exf[:] or ncd!=cdf:
            tot['model replaced']+=1
            a,b=counts(exf,cdf,strand),counts(nex,ncd,strand)
            if a!=b:tot['counts (exons/UTR/CDS) change']+=1
            changed.append((gid,tid,a,b))
        new.append([num,s21,L,strand,nex,ncd,tn])
    if apply:json.dump(new,open(path,'w'),separators=(',',':'))
print(dict(tot))
for c in changed[:15]:print(c)
json.dump([c[:2] for c in changed],open('/tmp/gb_changed.json','w'))
print('APPLIED' if apply else 'audit only (no files changed)')
