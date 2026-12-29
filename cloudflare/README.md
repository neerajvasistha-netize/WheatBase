# WheatBase on Cloudflare (website + API)

The website and its API run as one Cloudflare Worker: `worker/index.js` answers `/api/*` from a D1
database, and every other path is served from `../web` as static assets. The Claude artifact keeps its own
copy of the page and cannot reach this API (an artifact cannot fetch other sites at run time), so it goes on
loading the bundles in `web/fast/`.

```
web/seed_*.json         source of truth (loci are still added here, from a Claude session)
  -> web/fast/*.json    bundles the page loads            (curation/fastload_dec2026/build_core.py)
     -> cloudflare/d1   SQL for D1, built from the bundles (cloudflare/build_d1.py)
```

Nothing about adding loci changes: edit the seed files, rebuild the bundles, push. The workflow
`.github/workflows/cloudflare.yml` then updates D1 and redeploys the site by itself.

## What the API serves

| endpoint | what it answers |
|---|---|
| `/api/stats` | record, paper, trait and study counts, and when D1 was last built |
| `/api/record/<id>` | one record with every assembly position |
| `/api/search?q=&trait=&chr=&cls=&limit=` | full-text search over names, markers, notes and evidence (FTS5) |
| `/api/interval?chr=2B&from=30&to=40&asm=` | records in a physical interval (RefSeq v2.1 by default) |
| `/api/trait/<trait>`, `/api/source/<key>` | records for one trait or one study |
| `/api/csv?trait=&chr=&cls=&grade=` | the same filters as CSV |

## One-time setup (the parts only the owner can do)

1. Create a free Cloudflare account, then **add the Workers Paid plan ($5/month)**. It is needed because the
   first import writes 313,505 rows and the free plan allows 100,000 D1 row-writes a day and fails queries
   once that is reached. Everything else here fits the free limits.
2. Create an API token (My Profile -> API Tokens -> Create Token -> Custom token) with:
   `Account / Workers Scripts: Edit`, `Account / D1: Edit`, `Account / Workers KV Storage: Edit`,
   `Account / Account Settings: Read`.
3. In GitHub -> Settings -> Secrets and variables -> Actions, add:
   - `CLOUDFLARE_API_TOKEN` - the token from step 2
   - `CLOUDFLARE_ACCOUNT_ID` - Cloudflare dashboard -> Workers & Pages -> Account ID
4. Run the workflow once from the Actions tab with **Reload every row into D1** ticked. It creates the
   database, loads the schema and every record, and deploys the site to `wheatbase.<your-subdomain>.workers.dev`.
5. Add the custom domain **wheatbase.org** (the address used in the citation, README and page) to the Worker in the
   Cloudflare dashboard (Workers & Pages -> wheatbase -> Settings -> Domains & Routes -> Add -> Custom domain). The
   domain must be a zone in the same Cloudflare account. It is deliberately not written into `wrangler.toml`: a
   `custom_domain` route for a zone that is not on the account makes `wrangler deploy` fail.

After that, every push to `main` that touches `web/` updates only the rows whose content changed (the
workflow reads the stored hashes from D1 first) and redeploys.

## Running it by hand

```bash
cd cloudflare
npx wrangler d1 create wheatbase            # once; put the printed id in wrangler.toml
python3 -I build_d1.py --full               # schema + all rows  -> d1/full_###.sql (about 262 MB)
for f in d1/full_*.sql; do npx wrangler d1 execute wheatbase --remote --file "$f"; done
npx wrangler deploy                         # Worker + the whole web/ folder
```

`build_d1.py --diff hashes.json` writes only the changed rows, where `hashes.json` is
`SELECT id,hash FROM reports` read back from D1.

## Limits worth remembering

- D1: 10 GB per database and 25 billion row-reads a month on Workers Paid; the atlas needs about 300 MB.
  Queries that scan the whole table are kept out of the API on purpose - the page still runs Meta-QTL,
  Meta-GWAS and the other analyses in the browser from `web/fast/`, so a visitor costs a handful of row-reads.
- Static assets are free and unlimited; only `/api/*` requests count against the Workers quota.
- Pages/Worker assets: 20,000 files per deployment and 25 MiB per file. The site has about 324 files,
  the largest 7 MB.
- `cloudflare/d1/` is generated and git-ignored; the workflow rebuilds it on every run.
