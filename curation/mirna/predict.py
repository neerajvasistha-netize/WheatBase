"""psRNATarget-style (schema V2) miRNA target prediction for wheat: miRBase tae mature miRNAs vs IWGSC v1.1 cDNA (Ensembl Plants).
Ungapped alignment; mismatch 1, G:U 0.5, weight 1.5 for miRNA positions 2-13; at most 2 mismatches (G:U = 0.5) in 2-13; expectation <= 3.0.
Inhibition: cleavage when positions 10-11 pair perfectly, otherwise translation."""
import gzip,re,json,sys,collections
D=sys.argv[1]
M=collections.OrderedDict()
name=None
for line in open(D+'/dl/mature.fa'):
    if line.startswith('>'):name=line[1:].split()[0];continue
    if name and name.startswith('tae-'):
        s=line.strip().upper().replace('U','T')
        M.setdefault(s,[]).append(name)
    name=None if not line.startswith('>') else name
print('unique tae miRNA sequences',len(M),sum(len(v) for v in M.values()))
comp={'A':'T','T':'A','G':'C','C':'G','N':'N'}
rc=lambda s:''.join(comp.get(c,'N') for c in reversed(s))
seqs=[];ids=[];cur=[];cid=None
with gzip.open(D+'/dl/cdna.fa.gz','rt') as f:
    for line in f:
        if line[0]=='>':
            if cid:seqs.append(''.join(cur));ids.append(cid)
            cid=line[1:].split()[0];cur=[]
        else:cur.append(line.strip().upper())
    seqs.append(''.join(cur));ids.append(cid)
starts=[];pos=0
for s in seqs:starts.append(pos);pos+=len(s)+1
T='#'.join(seqs);print('transcripts',len(seqs),'bp',len(T))
import bisect
WC={('A','T'),('T','A'),('C','G'),('G','C')};GU={('G','T'),('T','G')}
def score(m,site):
    L=len(m);e=0.0;seedmm=0.0;cleave=True;mm=0
    for i in range(L):
        a=m[i];b=site[L-1-i]
        if b=='#'or b=='N':return None
        if (a,b) in WC:p=0
        elif (a,b) in GU:p=0.5
        else:p=1.0
        if p:
            w=1.5 if 1<=i<=12 else 1.0
            e+=p*w
            if 1<=i<=12:seedmm+=p
            if i in(9,10):cleave=False
            if p==1.0:mm+=1
        if e>3.0:return None
    if seedmm>2:return None
    return e,cleave
best={}
for m,names in M.items():
    L=len(m);r=rc(m)
    seen=set()
    for (a,b) in ((L-8,L-1),(L-15,L-8)):
        if a<0:continue
        anc=r[a:b];off=a
        k=T.find(anc)
        while k!=-1:
            st=k-off
            if st>=0 and st not in seen:
                seen.add(st);site=T[st:st+L]
                if len(site)==L:
                    sc=score(m,site)
                    if sc:
                        ti=bisect.bisect_right(starts,st)-1;gene=ids[ti].split('.')[0]
                        key=(gene,m)
                        if key not in best or sc[0]<best[key][0]:best[key]=(sc[0],sc[1],ids[ti],st-starts[ti]+1)
            k=T.find(anc,k+1)
    print(names[0],len([1 for g,mm in best if mm==m]),flush=True)
out=collections.defaultdict(list)
for (gene,m),(e,cl,tid,p) in best.items():
    out[gene].append([M[m][0] if len(M[m])==1 else '/'.join(M[m]),round(e,1),'C' if cl else 'T'])
for g in out:out[g].sort(key=lambda x:x[1])
json.dump(out,open(D+'/targets_raw.json','w'))
print('genes with targets',len(out),'pairs',len(best))
