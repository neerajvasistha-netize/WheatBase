"""Promoter sequences for the atlas Promoter finder.
gb/prom_<chr>.txt : same layout as gb/cds_<chr>.txt. For every gene in genes_all.json order (v1.1 numbers), the 2,000 bp
immediately upstream of the annotated gene start (5' end, strand-aware, written 5'->3' on the gene strand), from
IWGSC RefSeq v1.0 (Ensembl Plants) with the IWGSC v1.1 gene models. Bases: 2 bits (A0 C1 G2 T3); N runs listed in "N"."""
import gzip,json,re,base64,collections,os,subprocess,sys,bisect
D='/home/claude/work/prom/dl/';W='/home/claude/wheatnhr-atlas/web/'
BASE='https://ftp.ensemblgenomes.ebi.ac.uk/pub/plants/current/'
UP=2000
def get(url,dst):
    if not os.path.exists(dst): subprocess.run(['curl','-sSfL','-o',dst+'.part',url],check=True);os.rename(dst+'.part',dst)
lst=subprocess.run(['curl','-s',BASE+'gff3/triticum_aestivum/'],capture_output=True,text=True).stdout
gffn=re.search(r'href="(Triticum_aestivum\.IWGSC\.\d+\.gff3\.gz)"',lst).group(1)
get(BASE+'gff3/triticum_aestivum/'+gffn,D+gffn)
gene={}
for ln in gzip.open(D+gffn,'rt'):
    if ln[0]=='#':continue
    p=ln.split('\t',9)
    if len(p)>8 and p[2]=='gene':
        m=re.search(r'ID=gene:([^;]+)',p[8])
        if m: gene[m.group(1)]=(p[0],int(p[3]),int(p[4]),p[6])
G=json.load(open(W+'genes_all.json'))
CODE={'A':0,'C':1,'G':2,'T':3};RC=str.maketrans('ACGTN','TGCAN')
chs=sys.argv[1:] or list(G['g'])
for ch in chs:
    out=W+f'gb/prom_{ch}.txt'
    if os.path.exists(out): continue
    fa=D+f'chr{ch}.fa.gz'
    get(BASE+f'fasta/triticum_aestivum/dna/Triticum_aestivum.IWGSC.dna.chromosome.{ch}.fa.gz',fa)
    seq=''.join(l.strip() for l in gzip.open(fa,'rt') if l[0]!='>').upper()
    n=[];o=[];l=[];parts=[];off=0
    for r in G['g'][ch]:
        num=r[1];g=gene.get(f'TraesCS{ch}02G{num:06d}')
        if not g or g[0]!=ch: continue
        if g[3]=='+': s=seq[max(0,g[1]-1-UP):g[1]-1]
        else: s=seq[g[2]:g[2]+UP].translate(RC)[::-1]
        if not s: continue
        n.append(num);o.append(off);l.append(len(s));parts.append(s);off+=len(s)
    s=''.join(parts);N=[]
    for m in re.finditer(r'[^ACGT]+',s):
        gi=bisect.bisect_right(o,m.start())-1;N.append([gi,m.start()-o[gi],m.end()-m.start()])
    s2=re.sub(r'[^ACGT]','A',s);b=bytearray((len(s2)+3)//4)
    for i,c in enumerate(s2): b[i>>2]|=CODE[c]<<((i&3)*2)
    with open(out,'w') as f: f.write(json.dumps({'n':n,'o':o,'l':l,'N':N,'up':UP},separators=(',',':'))+'\n'+base64.b64encode(bytes(b)).decode()+'\n')
    os.remove(fa);print(ch,len(n),len(s),flush=True)
