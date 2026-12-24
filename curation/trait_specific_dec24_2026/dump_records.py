"""Dump st.reports, st.sources and st.papers from the page running on the SEED files (bundles disabled), as in curation/fastload_dec2026/README.md.
Usage: python3 -I dump_records.py <web dir> <dump dir> [port]"""
import sys, os, json, subprocess, time
from playwright.sync_api import sync_playwright
web, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); port = sys.argv[3] if len(sys.argv) > 3 else '8765'
os.makedirs(out, exist_ok=True)
man = os.path.join(web, 'fast', 'manifest.json'); hid = man + '.hidden'
os.rename(man, hid)
srv = subprocess.Popen([sys.executable, '-m', 'http.server', port, '--bind', '127.0.0.1'], cwd=web, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    time.sleep(2)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--js-flags=--max-old-space-size=6144']); pg = b.new_page()
        pg.goto(f'http://127.0.0.1:{port}/index.html', timeout=300000)
        pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000", timeout=900000)
        n = pg.evaluate("()=>{window.__ids=Object.keys(st.reports);return window.__ids.length}")
        print('records in page:', n, flush=True)
        for i in range(0, n, 5000):
            open(f'{out}/part{i//5000:03d}.json', 'w').write(pg.evaluate(f"()=>JSON.stringify(window.__ids.slice({i},{i+5000}).map(k=>st.reports[k]))"))
        for name, expr in (('sources', 'st.sources'), ('papers', 'st.papers')):
            open(f'{out}/{name}.json', 'w').write(pg.evaluate(f"()=>JSON.stringify({expr})"))
        b.close()
finally:
    srv.terminate(); os.rename(hid, man)
print('dump done')
