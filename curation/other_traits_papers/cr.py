import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
import json,re,time
J=["Molecular Breeding","Euphytica","The Crop Journal","Field Crops Research","Journal of Cereal Science","Cereal Research Communications","Plant Breeding","Crop Science","Crop and Pasture Science","Agronomy","Journal of Integrative Agriculture","Agriculture","Genetic Resources and Crop Evolution","Cereal Chemistry","Plant Genetic Resources","Acta Agronomica Sinica","Journal of Genetics","Indian Journal of Genetics and Plant Breeding","Plant Growth Regulation","Agricultural Sciences in China","Journal of Agricultural Science","Crop Breeding and Applied Biotechnology","Frontiers of Agricultural Science and Engineering","aBIOTECH","Seed Science Research","Journal of Experimental Botany"]
Q=["wheat QTL","wheat genome-wide association mapping","wheat fine mapping gene loci"]
out=json.load(open('cr_recs.json')) if os.path.exists('cr_recs.json') else {}
done=set(json.load(open('cr_done.json'))) if os.path.exists('cr_done.json') else set()
for j in J:
    if j in done: continue
    n0=len(out); bad=0
    for q in Q:
        try: r=crossref_search(q,journal=j,max_results=1000)
        except Exception as e: print('ERR',j,q,str(e)[:120]); bad+=1; time.sleep(65); continue
        for p in r['papers']:
            if p.get('doi'): out[p['doi'].lower()]=dict(p,journal_q=j)
    print(j,len(out)-n0,flush=True)
    json.dump(out,open('cr_recs.json','w'))
    if not bad: done.add(j); json.dump(sorted(done),open('cr_done.json','w'))
