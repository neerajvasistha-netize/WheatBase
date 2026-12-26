"""Major genes explorer, all traits (26 Dec 2026): the 7 named-gene records (class DG) that an extraction placeholder had filed under 'Grain quality'
('trait as reported: Mineral / heavy metal trait') get the trait of the gene itself, taken from the source paper's title or abstract (PubMed/Crossref/OpenAlex).
Also adds the DIS class 'Pathogen-induced PR-1 gene expression' (section Physiology) to web/index.html.
Run: python3 -I curation/major_genes_all_traits_dec26_2026/fix_generalised_gene_labels.py"""
import json,os,re
HERE=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(HERE,'..','..','web')+'/'
OLD="Mineral / heavy metal trait"
FIX={ # id -> (seed file, new trait, reason sentence)
 "EXB084873":("seed_ex20.json","Plant height","Trait: plant height (Rht4 is a dwarfing gene; title of Wang et al. 2023: genetic analysis and mapping of a dwarf gene in a gamma-ray-induced wheat mutant)."),
 "EXB084929":("seed_ex22.json","Plant height","Trait: plant height (Rht-B2 on 4B, a dwarf mutant; title of Jin et al. 2013: characterization and molecular mapping of a dwarf mutant in wheat)."),
 "EXB085512":("seed_ex12.json","Awning","Trait: awning (B1 is the awn-suppressor locus on 5AL; title of Wang et al. 2020: bulked QTL-seq of the awnless trait in spring wheat)."),
 "EXB087037":("seed_ex17.json","Awning","Trait: awning (B1 is the awn-suppressor locus on 5AL, as named in the text of Mellers et al. 2020)."),
 "EXB085499":("seed_ex17.json","Tiller number","Trait: tiller number (TaPIN1-6D, the gene of Yao et al. 2021, whose down-expression increases tiller number and grain yield; cited by Zhang et al. 2025)."),
 "EXB064698":("seed_ex04.json","Vernalization response","Trait: vernalization response (Vrn-B1 is the vernalization gene on 5B; named in Ren et al. 2025, whose own traits are stem strength and lodging indices)."),
 "EXB084862":("seed_ex05.json","Pathogen-induced PR-1 gene expression","Trait: pathogen-induced expression of the PR-1 (pathogenesis-related protein 1) gene family; Lu et al. 2011 mapped 23 TaPr-1 genes and showed that 12 were induced by pathogen challenge, with no resistance phenotype."),
}
done=0
for fn in sorted({v[0] for v in FIX.values()}):
    p=W+fn; d=json.load(open(p,encoding='utf-8'))
    for r in d['reports']:
        f=FIX.get(r.get('id'))
        if not f or f[0]!=fn: continue
        assert r['disease'] in ('Grain quality',) or r.get('_disease_was')=='Grain quality', (r['id'],r['disease'])
        r.setdefault('_disease_was',r['disease']); r['disease']=f[1]; r['trait']=f[1]; r['trait_kind']='named'
        r['note']=r['note'].replace('for '+OLD,'for '+f[1].lower() if f[1]!='Awning' else 'for awning')
        r['evidence']=f[2]+" The earlier label 'Mineral / heavy metal trait' was an extraction placeholder."
        done+=1
    json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False)
assert done==len(FIX),done
# DIS class
p=W+'index.html'; s=open(p,encoding='utf-8').read()
new='["Pathogen-induced PR-1 gene expression","#7a8f3f","Physiology"],'
if new not in s:
    k='["Herbicide resistance","#8a7f4a","Herbicide"]'
    assert s.count(k)==1; s=s.replace(k,new+k)
    a='"Metribuzin tolerance":"metribuzin;'
    assert s.count(a)==1
    s=s.replace(a,'"Pathogen-induced PR-1 gene expression":"PR-1; PR1; TaPr-1; pathogenesis-related protein 1; pathogenesis-related; defence gene; defense gene; induced defence","Metribuzin tolerance":"metribuzin;')
    open(p,'w',encoding='utf-8').write(s)
print('records fixed',done)
