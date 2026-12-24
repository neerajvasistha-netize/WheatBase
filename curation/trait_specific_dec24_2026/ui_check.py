import sys, os, subprocess, time, json
from playwright.sync_api import sync_playwright
web = os.path.abspath(sys.argv[1]); port = '8770'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', port, '--bind', '127.0.0.1'], cwd=web, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--js-flags=--max-old-space-size=6144']); pg = b.new_page(viewport={'width': 1500, 'height': 1000})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{port}/index.html', timeout=300000)
        pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000", timeout=600000)
        pg.wait_for_timeout(20000)
        r = pg.evaluate("""()=>{
          const sec={};DIS.forEach(d=>sec[d[0]]=d[2]);
          const names=['Glaucousness','Amylopectin content','Instantaneous water use efficiency','Cadmium translocation factor','Mixograph width at 2 minutes','Seed longevity','Kernel size'];
          const c={};Object.values(st.reports).forEach(r=>c[r.disease]=(c[r.disease]||0)+1);
          const sample=Object.values(st.reports).filter(r=>/-t2$/.test(r.id)).slice(0,3).map(r=>({id:r.id,disease:r.disease,trait:r.trait,name:r.name,source:r.source,ev:r.evidence}));
          return {sections:names.map(n=>[n,sec[n],c[n]]), sample, generic:['Grain quality','Spike and grain traits (trait not stated)','Glaucousness and cuticular wax'].map(n=>[n,c[n]||0])};}""")
        print(json.dumps(r, indent=1)[:2500])
        ids = [x['id'] for x in r['sample']][:1]
        # try opening the drawer for one split record through the records table search if available
        has = pg.evaluate("()=>typeof drawerIdx==='function'")
        print('drawerIdx function present:', has)
        print('page errors:', errs[:3])
        b.close()
finally:
    srv.terminate()
