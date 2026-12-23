"""Relaxed realignment (minimap2 sr) of DArTseq tags (Sansaloni 2020 MOESM7 sequences) that missed the 90%-identity cut in Nov 2026,
only against the RefSeq v1.0 chromosome the citing source stated. Run in a scratch directory with q.fa (>id|chr list)."""
import mappy,sys,json,os,urllib.request,gzip,gc,time
U='https://ftp.ensemblgenomes.ebi.ac.uk/pub/plants/current/fasta/triticum_aestivum/dna/Triticum_aestivum.IWGSC.dna.chromosome.%s.fa.gz'
Q=[(h,s) for h,s,_ in mappy.fastx_read('q.fa')]
CH=300_000_000;OV=20_000
for ch in sys.argv[1:]:
    out=f'hits_{ch}.json'
    if os.path.exists(out): continue
    qs=[(h,s) for h,s in Q if ch in h.split('|')[1].split(',')]
    fn=f'chr{ch}.fa.gz'
    for a in range(4):
        try: urllib.request.urlretrieve(U%ch,fn);break
        except Exception as e: print('retry',ch,e,flush=True);time.sleep(15)
    parts=[];ln=0;base=0;chunks=[]
    def flush(s,b):
        cf=f'c_{ch}_{b}.fa';open(cf,'w').write(f'>{ch}\n{s}\n');chunks.append((cf,b))
    with gzip.open(fn,'rt') as g:
        for line in g:
            if line[0]=='>':continue
            l=line.strip();parts.append(l);ln+=len(l)
            if ln>=CH+OV:
                buf=''.join(parts);flush(buf[:CH+OV],base);base+=CH;buf=buf[CH:];parts=[buf];ln=len(buf);del buf
    buf=''.join(parts);parts=None
    if buf: flush(buf,base)
    del buf;os.remove(fn);gc.collect();H={}
    for cf,b in chunks:
        A=mappy.Aligner(cf,preset='sr',best_n=5,**({'k':11,'w':4} if os.environ.get('RELAX') else {}))
        for h,s in qs:
            for x in A.map(s): H.setdefault(h,[]).append((x.r_st+b,x.r_en+b,x.strand,x.mlen,x.blen,x.NM,x.q_st,x.q_en,len(s)))
        del A;gc.collect();os.remove(cf)
    json.dump(H,open(out,'w'));print(ch,len(qs),len(H),flush=True)
print('ALLDONE',flush=True)
