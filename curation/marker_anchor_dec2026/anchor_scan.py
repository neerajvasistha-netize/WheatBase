"""Map single SSR sequences (one per marker, no primer pair) onto a chromosome by exact match.

Each sequence is searched on both strands; every exact occurrence is reported. A marker is only useful
for placing a record when its occurrences are unique enough, which place_anchor.py decides.
Usage: anchor_scan.py <url_file> <out.json> <sequences.json>
"""
import json,sys,gzip,urllib.request,io,time,ahocorasick
S=json.load(open(sys.argv[3]))
comp=str.maketrans('ACGTN','TGCAN');rc=lambda s:s.translate(comp)[::-1]
A=ahocorasick.Automaton();W={}
for m,seqs in S.items():
    for q in seqs:
        q=q.upper()
        W.setdefault(q,[]).append((m,'+'))
        W.setdefault(rc(q),[]).append((m,'-'))
for k in W: A.add_word(k,k)
A.make_automaton()
def scan(name,seq,base,out):
    for end,key in A.iter(seq):
        st=end-len(key)+1
        for m,strand in W[key]:
            out.append((m,name,base+st,base+end+1,strand))
def run(url):
    for att in range(4):
        try:
            g=gzip.GzipFile(fileobj=urllib.request.urlopen(url,timeout=600));name=None;buf=[];bl=0;base=0;out=[];OV=200;CH=20_000_000
            for line in io.TextIOWrapper(g):
                if line[0]=='>':
                    if name: scan(name,''.join(buf).upper(),base,out)
                    name=line[1:].split()[0];buf=[];bl=0;base=0
                else:
                    s=line.rstrip();buf.append(s);bl+=len(s)
                    if bl>=CH:
                        sq=''.join(buf).upper();scan(name,sq,base,out);base+=len(sq)-OV;buf=[sq[-OV:]];bl=OV
            if name: scan(name,''.join(buf).upper(),base,out)
            return sorted(set(out))
        except Exception as e: print('retry',e,flush=True);time.sleep(10)
    print('FAILED');return []
o=run(open(sys.argv[1]).read().strip());json.dump(o,open(sys.argv[2],'w'));print('DONE',len(o))
