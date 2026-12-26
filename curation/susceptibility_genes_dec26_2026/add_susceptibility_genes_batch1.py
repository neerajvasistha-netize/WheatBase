"""Susceptibility related genes, batch 1 (26 Dec 2026). New gene class SU in the Major genes explorer: wheat susceptibility (S) genes, i.e. genes whose loss of function or knockdown
raises resistance or whose product promotes compatibility with the pathogen. The old section 'Susceptibility genes' (class SG: Tsn1, Snn and Tsc series) holds effector (toxin) SENSITIVITY genes and
is now called Sensitivity genes.
1. Adds web/seed_mg04.json (SU-0001 ...): one record per paper and gene copy. Chromosomes are those stated in the source papers or, for MLO, in Acevedo-Garcia et al. (2017, who give
   5AL, 4BL and 4DL for TaMlo-A1, -B1, -D1). No RefSeq coordinate could be verified from the open text, so every record is chromosome-only (no position is invented).
2. Adds PA_ entries for the new sources to web/seed_ab01.json (citations from Crossref, crossref_meta.json).
3. Registers seed_mg04.json in the index.html seed list.
Tools: Python 3.13, Crossref REST API and NCBI E-utilities (PubMed, PMC) accessed 26 Dec 2026.
Run: python3 -I curation/susceptibility_genes_dec26_2026/add_susceptibility_genes_batch1.py"""
import json,os,re,sys,collections
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..','..'); W=os.path.join(ROOT,'web')+'/'
sys.path.insert(0,os.path.join(ROOT,'curation','pangenome_anchors_dec2026'))
import relift as R
META=json.load(open(os.path.join(HERE,'crossref_meta.json')))
for _m in META.values():
    _m['title']=re.sub(r'\s+([\-\u2010\u2011\u2013])',r'\1',_m['title']).replace('\u2010','-').replace('\u2011','-')
    _m['authors']=[[f.replace('\u2010','-'),g.replace('\u2010','-')] for f,g in _m['authors']]
SP="Triticum aestivum (bread wheat)"
def initials(g): return ''.join(p[0] for p in re.split(r'[\s.\-]+',g) if p)
def cite(k):
    m=META[k]; au=[f"{f} {initials(g)}" for f,g in m['authors']]
    a=', '.join(au) if len(au)<=3 else ', '.join(au[:3])+', et al.'
    pg=m.get('page'); vol=m.get('volume')
    tail=f"{m['journal']} {vol}"+(f":{pg}" if pg else '')
    return f"{a} ({m['year']}) {m['title']}. {tail}", m['doi'], f"{m['authors'][0][0]} et al. ({m['year']})"
def short(k): return f"{META[k]['authors'][0][0]} et al. ({META[k]['year']})"
CUR=("curated susceptibility related gene (26 Dec 2026): chromosome from the source paper (see note); no verifiable RefSeq coordinate could be assigned from the open text, "
     "so this is a chromosome-only record")
n0=0
RECS=[]
def mk(name,trait,ch,key,grade,ev,note):
    global n0
    n0+=1
    r={"id":f"SU-{n0:04d}","name":name,"cls":"SU","disease":trait,"trait":trait,"trait_kind":"named","chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v2.1",
       "marker":"","pve":"","stat":"","source":"SU_"+key,"grade":grade,"curation":CUR,"evidence":ev,"note":f"{ev}. {note} Chromosome-only record. Added as a Susceptibility related gene (26 Dec 2026). See {short(key)}.",
       "asm":{},"species":SP}
    RECS.append(r); return r
PM="Powdery mildew"; SR="Stripe rust"
CHR_MLO="Chromosomes as stated by Acevedo-Garcia et al. (2017): TaMlo-A1, TaMlo-B1 and TaMlo-D1 are on 5AL, 4BL and 4DL."
# ---------------------------------------------------------------- MLO (Mildew resistance locus o), powdery mildew
for sub,ch in (("A1","5A"),("B1","4B"),("D1","4D")):
    ev=("TALEN-induced mutation of all three TaMLO homoeologs (TaMLO-A1, -B1 and -D1) in the same plant confers heritable broad-spectrum resistance to powdery mildew (Blumeria graminis f. sp. tritici); "
        "genetic redundancy among the three copies had prevented testing this, and the resistance is not found in natural wheat populations")
    if sub=="A1": ev+="; CRISPR-Cas9 was also used to make transgenic plants with mutations in TaMLO-A1"
    mk(f"TaMLO-{sub}",PM,ch,"Wang2014","A",ev,CHR_MLO+" An Author Correction to this paper was published in 2025 (doi 10.1038/s41587-025-02916-1).")
for sub,ch in (("A1","5A"),("B1","4B"),("D1","4D")):
    ev=("TILLING (non-transgenic) identified 16 missense mutations in the three TaMlo homoeologues; stacking selected alleles gave four independent lines with non-conservative mutations in each of the three copies, "
        "and homozygous triple mutants, and some homozygous double mutants, showed enhanced but incomplete resistance to Bgt without discernible pleiotropic phenotypes")
    mk(f"TaMlo-{sub}",PM,ch,"AcevedoGarcia2017","A",ev,CHR_MLO+" The paper states the chromosomes (citing Elliott et al. 2002).")
ev=("Tamlo-R32 carries a 304-kb targeted deletion at the MLO-B1 locus and keeps crop growth and yield while giving robust powdery mildew resistance; the deletion alters the local chromatin landscape and "
    "activates Tonoplast monosaccharide transporter 3 (TaTMT3B), which alleviates the growth and yield penalties of MLO disruption; MLO is described as a susceptibility (S) gene whose loss of function confers durable broad-spectrum resistance")
mk("TaMLO-B1 (Tamlo-R32 deletion)",PM,"4B","Li2022","A",ev,"Chromosome 4B is the chromosome given for TaMlo-B1 (4BL) by Acevedo-Garcia et al. (2017); the abstract of Li et al. does not state it.")
# ---------------------------------------------------------------- TaCIPK14, stripe rust (chromosomes 4A, 4B, 4D stated in the paper)
for ch in ("4A","4B","4D"):
    ev=("Knockdown of TaCIPK14 increased wheat resistance to Puccinia striiformis f. sp. tritici (Pst), whereas overexpression increased susceptibility by decreasing ROS accumulation and pathogenesis-related gene expression; "
        "the Tacipk14 mutant made by CRISPR/Cas9 editing of all three homoeologues showed race-nonspecific broad-spectrum resistance to Pst with no significant difference in agronomic yield traits from Fielder in greenhouse and field")
    extra=" The TaCIPK14 clone from Suwon 11 shares 100% nucleotide identity with this 4D copy and has 35 nucleotide differences from the 4A and 4B copies." if ch=="4D" else ""
    mk(f"TaCIPK14-{ch}",SR,ch,"He2023","A",ev,f"The paper places the three homoeologous copies on chromosomes 4A, 4B and 4D.{extra}")
# ---------------------------------------------------------------- TaSTP13, stripe rust (copies on 4A, 4B, 4D stated in the paper)
for ch in ("4A","4B","4D"):
    ev=("TaSTP13 expression was strongly induced by Pst; suppression of TaSTP13 by barley stripe mosaic virus-induced gene silencing reduced wheat susceptibility to Pst, and overexpression in Arabidopsis promoted "
        "susceptibility to powdery mildew and increased leaf glucose; the authors propose that TaSTP13 contributes to susceptibility by promoting cytoplasmic hexose accumulation for fungal sugar acquisition")
    mk(f"TaSTP13 ({ch} copy)",SR,ch,"Huai2020","B",ev,"The paper finds three copies of TaSTP13 on chromosomes 4A, 4B and 4D (coding sequences differ in 54 nucleotides, 98.62% identity); the Lr67 resistance gene is a natural mutation of TaSTP13 (as stated in the abstract). The silencing was not tested copy by copy.")
cl=0
for r in RECS: cl+=bool(R.fix(r))
print('new susceptibility related records',len(RECS),'cultivar lifts',cl)
for r in RECS:
    assert '\u2014' not in r['note'] and '\u2014' not in r['evidence'] and 'Ã' not in r['note']
used=sorted({r['source'] for r in RECS}); sources={}
for s in used:
    c,d,sh=cite(s[3:]); sources[s]={"citation":f"{c} https://doi.org/{d}","url":f"https://doi.org/{d}","short":sh}
json.dump({"reports":RECS,"sources":sources},open(W+'seed_mg04.json','w'),ensure_ascii=False,separators=(',',':'))
def keepfmt(fn,d):
    raw=open(fn).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
    json.dump(d,open(fn,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
ab=json.load(open(W+'seed_ab01.json')); pa={r['id'] for r in ab['reports']}; cnt=collections.Counter(r['source'] for r in RECS); trs=collections.defaultdict(list)
for r in RECS: trs[r['source']].append(r['disease'])
for s in used:
    if 'PA_'+s in pa: continue
    c,d,sh=cite(s[3:]); tr=collections.Counter(trs[s]).most_common(1)[0][0]
    ab['reports'].append({"id":"PA_"+s,"disease":tr,"type":"Gene","authors":sh,"title":META[s[3:]]['title'],"journal":"","link":f"https://doi.org/{d}","check":"S","in_atlas":True,"status":"Added to atlas","assignee":"","where":"",
        "notes":f"{cnt[s]} susceptibility related gene record{'s' if cnt[s]>1 else ''} (26 Dec 2026)"})
keepfmt(W+'seed_ab01.json',ab)
h=open(W+'index.html',encoding='utf-8').read()
if '"seed_mg04.json"' not in h:
    assert h.count('"seed_mg03.json"')==1
    h=h.replace('"seed_mg03.json"','"seed_mg03.json","seed_mg04.json"')
a=h.index('const DIS=['); b=h.index('];',a); names=set(re.findall(r'\["([^"]+)","#',h[a:b]))
assert {r['disease'] for r in RECS}<=names,{r['disease'] for r in RECS}-names
open(W+'index.html','w',encoding='utf-8').write(h)
print('done',dict(cnt))
