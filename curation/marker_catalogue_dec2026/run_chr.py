"""One pass over each RefSeq v1.0 chromosome (Ensembl Plants IWGSC): (a) minimap2 sr alignment of q.fa sequences stated on that chromosome, (b) in-silico PCR of primers_new.json
(3' 15-mer exact, partner 50-1500 bp, opposite strand). Writes hits_<chr>.json and out_<chr>.json in the current directory.
python3 -I run_chr.py 1A 1B ... (needs mappy, pyahocorasick)"""
import mappy,sys,json,os,urllib.request,gzip,gc,time,ahocorasick
U='https://ftp.ensemblgenomes.ebi.ac.uk/pub/plants/current/fasta/triticum_aestivum/dna/Triticum_aestivum.IWGSC.dna.chromosome.%s.fa.gz'
Q=[(h,s) for h,s,_ in mappy.fastx_read('q.fa')]
P=json.load(open('primers_new.json'))
comp=str.maketrans('ACGTN','TGCAN');rc=lambda s:s.translate(comp)[::-1]
A=ahocorasick.Automaton();W={}
for m,v in P.items():
    for lab,p in (('F',v[0].upper()),('R',v[1].upper())):
        W.setdefault(p[-15:],[]).append((m,lab,'+',p));W.setdefault(rc(p)[:15],[]).append((m,lab,'-',p))
for k in W: A.add_word(k,k)
A.make_automaton()
mm=lambda a,b: sum(1 for x,y in zip(a,b) if x!=y)
def epcr(seq,base,out):
    hits={}
    for end,key in A.iter(seq):
        st=end-14
        for m,lab,strand,p in W[key]:
            s0=st-(len(p)-15) if strand=='+' else st
            hits.setdefault(m,[]).append((s0,lab,strand,p))
    for m,hs in hits.items():
        plus=[h for h in hs if h[2]=='+'];minus=[h for h in hs if h[2]=='-']
        for s0,lab,_,p in plus:
            for s1,lab2,_,q in minus:
                e=s1+len(q)
                if lab2!=lab and 50<=e-s0<=1500 and s0>=0 and e<=len(seq): out.append((m,base+s0,base+e,e-s0,mm(seq[s0:s0+len(p)],p),mm(seq[s1:e],rc(q))))
CH=60_000_000;OV=20_000
for ch in sys.argv[1:]:
    if os.path.exists(f'hits_{ch}.json') and os.path.exists(f'out_{ch}.json'): continue
    qs=[(h,s) for h,s in Q if ch in h.split('|')[1].split(',')]
    fn=f'chr{ch}.fa.gz'
    for a in range(5):
        try: urllib.request.urlretrieve(U%ch,fn);break
        except Exception as e: print('retry',ch,e,flush=True);time.sleep(15)
    H={};O=[]
    def work(chunk,b):
        epcr(chunk.upper(),b,O)
        if qs:
            Al=mappy.Aligner(seq=chunk,preset='sr',best_n=5,k=15,w=5)
            for h,s in qs:
                for x in Al.map(s): H.setdefault(h,[]).append((x.r_st+b,x.r_en+b,x.strand,x.mlen,x.blen,x.NM,x.q_st,x.q_en,len(s)))
            del Al
        gc.collect()
    parts=[];ln=0;base=0
    with gzip.open(fn,'rt') as g:
        for line in g:
            if line[0]=='>': continue
            l=line.strip();parts.append(l);ln+=len(l)
            if ln>=CH+OV:
                buf=''.join(parts);parts=None;work(buf[:CH+OV],base);base+=CH;buf=buf[CH:];parts=[buf];ln=len(buf);del buf
    buf=''.join(parts);parts=None
    if len(buf)>OV or base==0: work(buf,base)
    del buf;os.remove(fn)
    json.dump(H,open(f'hits_{ch}.json','w'));json.dump(sorted(set(O)),open(f'out_{ch}.json','w'));print(ch,len(qs),len(H),len(set(O)),flush=True)
print('ALLDONE',flush=True)
