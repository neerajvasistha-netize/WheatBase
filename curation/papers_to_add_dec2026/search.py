import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
import json,sys,time
Q=["wheat QTL mapping","wheat quantitative trait loci","wheat genome-wide association study","wheat GWAS marker-trait associations","wheat association mapping",
   "wheat fine mapping gene","wheat map-based cloning","wheat molecular mapping resistance gene","wheat QTN multi-locus GWAS","wheat bulked segregant analysis QTL",
   "wheat linkage mapping SNP","Triticum aestivum QTL","Triticum aestivum genome-wide association","durum wheat QTL","durum wheat GWAS","wheat recombinant inbred lines QTL",
   "wheat doubled haploid QTL","wheat KASP marker validation QTL","wheat stripe rust QTL","wheat leaf rust QTL","wheat stem rust resistance mapping","wheat powdery mildew resistance gene mapping",
   "wheat Fusarium head blight QTL","wheat spot blotch QTL","wheat tan spot QTL","wheat Septoria QTL","wheat yield QTL","wheat grain weight QTL","wheat plant height QTL","wheat heading date QTL",
   "wheat drought tolerance QTL","wheat heat tolerance QTL","wheat salinity tolerance QTL","wheat grain quality QTL","wheat grain zinc iron QTL","wheat root traits QTL","wheat spike traits QTL","wheat pre-harvest sprouting QTL",
   "wheat nitrogen use efficiency QTL","wheat grain protein content QTL","wheat aphid resistance QTL","wheat Hessian fly resistance gene mapping","wheat BSR-seq","wheat QTL-seq","wheat GWAS haplotype"]
out={}
for q in Q:
    for y0,y1 in [(2000,2015),(2016,2020),(2021,2026)]:
        for attempt in range(3):
            try:
                r=crossref_search(q,from_year=y0,to_year=y1,max_results=1000); break
            except Exception as e:
                print('retry',q,e,file=sys.stderr); time.sleep(20); r={'papers':[]}
        for p in r['papers']:
            if p.get('doi'): out.setdefault(p['doi'].lower(),p)
    print(q,len(out),flush=True)
json.dump(out,open('crossref_raw.json','w'))
