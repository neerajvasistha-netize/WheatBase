import sys,json,os,urllib.request,time,gzip,gc
U='https://ftp.ensemblgenomes.ebi.ac.uk/pub/plants/current/fasta/triticum_aestivum/dna/Triticum_aestivum.IWGSC.dna.chromosome.%s.fa.gz'
J=json.load(open('epcr_job2.json'))
comp=str.maketrans('ACGTN','TGCAN');rc=lambda s:s.translate(comp)[::-1]
chs=sorted({c for v in J.values() for c in v[2]})
for ch in chs:
    out=f'ep98b_{ch}.json'
    if os.path.exists(out): continue
    t=time.time();fn=f'chr{ch}.fa.gz'
    for a in range(4):
        try: urllib.request.urlretrieve(U%ch,fn);break
        except Exception as e: print('retry',ch,e,flush=True);time.sleep(15)
    parts=[]
    with gzip.open(fn,'rt') as g:
        for line in g:
            if line[0]!='>': parts.append(line.rstrip())
    os.remove(fn);S=''.join(parts).upper();del parts;gc.collect()
    def find(core):
        o=[];i=S.find(core)
        while i>=0: o.append(i);i=S.find(core,i+1)
        return o
    E={}
    for m,(f,r,cl) in J.items():
        if ch not in cl: continue
        hits=[]
        for a,b,lab in ((f,r,'F/R'),(r,f,'R/F')):
            for i in find(a[-12:]):
                st=i-(len(a)-12)
                if st<0: continue
                win=S[i:i+1500];j=win.find(rc(b)[:12])
                if j>=0:
                    end=i+j+len(b);prod=end-st
                    mmA=sum(1 for x,y in zip(S[st:st+len(a)],a) if x!=y);mmB=sum(1 for x,y in zip(S[end-len(b):end],rc(b)) if x!=y)
                    if 50<=prod<=1500 and mmA<=3 and mmB<=3: hits.append((st,end,prod,mmA,mmB,lab))
        E[m]=hits
    json.dump(E,open(out,'w'));del S;gc.collect()
    print(ch,sum(1 for v in E.values() if v),'/',len(E),round(time.time()-t),flush=True)
print('ALLDONE',flush=True)
