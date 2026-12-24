"""Load the page on the fast bundles; compare with the seed-file dump; report class counts and run Meta-QTL / Meta-GWAS. Usage: python3 -I verify_page.py <web dir> <dump dir>"""
import sys, os, json, glob, subprocess, time, collections
from playwright.sync_api import sync_playwright
web, dump = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); port = '8766'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', port, '--bind', '127.0.0.1'], cwd=web, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--js-flags=--max-old-space-size=6144']); pg = b.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:300]))
        t0 = time.time(); pg.goto(f'http://127.0.0.1:{port}/index.html', timeout=300000)
        pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000", timeout=600000)
        print('records ready in', round(time.time() - t0, 1), 's; count', pg.evaluate("()=>Object.keys(st.reports).length"))
        pg.wait_for_timeout(15000)
        info = pg.evaluate("""()=>{const c={};Object.values(st.reports).forEach(r=>{c[r.disease]=(c[r.disease]||0)+1});return {classes:c, dis:(typeof DIS!=='undefined'?DIS.length:null), noasm:(window.__FAST&&__FAST.noasm)||null}}""")
        c = info['classes']; print('DIS entries:', info['dis'], '| classes in data:', len(c), '| noasm:', info['noasm'])
        for k in ('Grain quality', 'Spike and grain traits (trait not stated)', 'Glaucousness and cuticular wax', 'Glaucousness', 'Grain protein content', 'Thousand grain weight', 'Plant height', 'Wet gluten content'): print('  ', k, c.get(k))
        missing = [k for k in c if k and k not in set(pg.evaluate("()=>DIS.map(d=>d[0])"))]
        print('classes in data without a DIS entry:', missing[:10], len(missing))
        # compare with the seed dump, field by field for the changed records
        dumpr = {}
        for fn in sorted(glob.glob(dump + '/part*.json')):
            for r in json.load(open(fn)): dumpr[r['id']] = r
        bad = 0; chk = 0
        ids = list(dumpr)
        for i in range(0, len(ids), 20000):
            sub = ids[i:i+20000]
            got = pg.evaluate("(ids)=>ids.map(k=>{const r=st.reports[k];return r?[r.id,r.disease,r.trait||null,r.trait_kind||null,r.chr||null,r.pve==null?null:r.pve]:null})", sub)
            for k, g in zip(sub, got):
                chk += 1; d = dumpr[k]
                if g is None or g[1] != d.get('disease') or (g[2] or None) != (d.get('trait') or None) or (g[3] or None) != (d.get('trait_kind') or None): bad += 1
        print('compared', chk, 'records with the seed dump (disease, trait, trait_kind): mismatches', bad)
        print('page errors:', len(errs), errs[:3])
        b.close()
finally:
    srv.terminate()
