# Fast-load bundles (December 2026)

Before this, index.html carried 7 MB of records inline and the page fetched 128 `seed_*.json` files with
synchronous XMLHttpRequest - 207 MB and 129 requests before anything was shown. Now:

| | before | after |
|---|---|---|
| first paint | 207 MB, 129 requests | 25 MB (about 4 MB gzipped), 14 requests |
| index.html | 7.84 MB | 0.86 MB |
| records ready (localhost) | 9.3 s | 2.7-3.5 s |
| notes and evidence | in the same blocking load | background, ready a few seconds later |
| cultivar positions | always loaded | per record, when a drawer or download needs them |

## Rebuilding after the seeds change

1. Serve `web/` (`python3 -m http.server 8765`) and dump the records **from the seed files**, so the dump is
   the source of truth and not the bundles it is about to replace:

   ```python
   # with web/fast/manifest.json temporarily renamed, the page falls back to the seed files
   from playwright.sync_api import sync_playwright
   with sync_playwright() as p:
       b=p.chromium.launch(args=['--js-flags=--max-old-space-size=4096']); pg=b.new_page()
       pg.goto("http://127.0.0.1:8765/index.html",timeout=240000)
       pg.wait_for_function("()=>typeof st!=='undefined'&&Object.keys(st.reports).length>150000",timeout=600000)
       n=pg.evaluate("()=>{window.__ids=Object.keys(st.reports);return window.__ids.length}")
       for i in range(0,n,5000):
           open(f'dump/part{i//5000:03d}.json','w').write(
               pg.evaluate(f"()=>JSON.stringify(window.__ids.slice({i},{i+5000}).map(k=>st.reports[k]))"))
       for name,expr in (('sources','st.sources'),('papers','st.papers')):
           open(f'dump/{name}.json','w').write(pg.evaluate(f"()=>JSON.stringify({expr})"))
   ```

2. `python3 -I build_core.py <dump dir> <web/fast>` (defaults: `/home/claude/work/d1/dump`, `web/fast`).
3. Check the bundles reproduce the records: dump again from the rebuilt page and diff the two dumps field by
   field (ids, every scalar, every assembly entry). The December 2026 build was verified this way - no
   mismatches across 154,709 records - and the analyses returned the same counts as the seed path
   (Meta-QTL 977, Meta-GWAS 1,628, 327 candidate genes / 74 defence-related in the first interval).

## Notes

- The encoding is lossless: chromosome, flag and `_note` strings are interned into tables built from the data
  itself, assembly entries keep `start`, `end` and `peak` together plus any other keys (`qc`, `method`), and
  rounding keeps 6 decimal places (1 bp).
- Positions must stay at 6 dp: rounding to 3 dp shifted cluster membership and changed the Meta-QTL count
  from 977 to 967.
- `index.html` reads the bundles with synchronous XHR (the atlas builds `st` synchronously), then loads
  `det*.json` with `fetch`, four at a time, on the window load event.
