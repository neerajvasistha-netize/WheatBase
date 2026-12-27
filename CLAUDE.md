# WheatRLA repository: rules for Claude

The atlas lives in two places that must stay identical:
- GitHub: the `web/` folder of this repo (neerajvasistha-netize/WheatBase, formerly WheatNHR-Atlas), published by GitHub Pages at
  https://neerajvasistha-netize.github.io/WheatBase/ (deploys automatically on every push to `web/`).
- Claude: the private artifact "WheatRLA Database", slug `32c869ac-708e-4b31-90c1-b5907dd3ddc9`.

## Source of truth: this repo's `web/` folder
Every change to the atlas is made to the files in `web/` first, then sent to both places:
1. Edit or add files in `web/` (index.html, data JSON such as seed_*.json).
2. Commit and push to `main` (GitHub Pages redeploys by itself).
3. Republish the artifact from the same files with the claude-artifacts `publish_files` tool
   (slug above, `path` = absolute path of each changed file in `web/`, `as` = its name).
Never edit the artifact without committing the same files here.

## Daily check (artifact changed outside this workflow)
1. Call `list_files` on the artifact, save the JSON, run `python3 -I scripts/sync/compare.py <file>`.
2. For CHANGED/NEW files up to 4 MB: fetch them with `read_file` (`paths`, at most 4 MB per call),
   copy them into `web/`, commit "Sync from Claude artifact" and push.
3. A CHANGED file over 4 MB (index.html is about 8 MB) cannot be fetched this way, and live database
   edits are not files at all. Use the page's "Export for GitHub" button (bottom left, Claude only): it saves
   index.html and seed_live.json (all live database records) to the owner's Downloads; stage them from
   ~/Downloads with the device tools, copy into web/, commit and push.

Keep large data out of index.html where possible: put records in separate JSON files that the page
loads, so updates stay small and can be synced.

## GitHub is the complete copy; the Claude page has a size limit
- This repository holds everything needed to rebuild and update the atlas: `web/` (the site), `curation/` (lists,
  extraction scripts, source tables) and the tools in `curation/liftover_tools/` (gene-anchor liftover, RefSeq gene
  cache, v1.1 to v2.1 ID map) and `curation/pangenome_anchors_dec2026/` (anchors for the 13 cultivar assemblies,
  `relift.py`). Work from a clone of this repo; nothing should depend on files on the owner's Mac. When a session
  needs data, take it from here first.
- The Claude artifact can hold at most 256 MiB in one version (web/ is already about 240 MB) and the page cannot
  fetch anything from other sites at run time, GitHub included. Before publishing new data files to the artifact,
  check the size of `web/`. If a feature's data does not fit, keep it on GitHub/the website only and make the Claude
  page fall back gracefully (as the primer tool does: 20 kb from NCBI on the website, the stored 6 kb copy in
  `web/seq/` on the Claude page).
- Kept on GitHub/the website only (removed from the Claude artifact, Dec 2026): `web/gb/prom_*.txt` (promoter sequences, ~72 MB).
  Do not publish them to the artifact; the promoter tool on the Claude page tells users to open the website.
- When the Claude artifact is full (owner's standing instruction): ALWAYS update GitHub/the website completely anyway, and publish to
  the artifact only what fits under the limit (code first, then seed files). Seed files that do not fit stay listed in index.html; the
  Claude page skips a missing seed (404) and shows a note pointing to the website (`#website-only-note`). Tell the owner which files
  are website-only.
- Large source data that the site does not load (full anchor sets, caches) goes under `curation/`, gzipped, with
  each file under 100 MB (GitHub's per-file limit).

## When the owner supplies new loci (standing rule)
Update every part of the atlas in the same change, not only the records:
1. Records: new `web/seed_*.json` file(s) (<4 MB each) listed in index.html's seed list; skip papers already in the atlas (DOI),
   drop rows whose chromosome contradicts the locus name and duplicate rows of the SAME reference (same DOI); the same locus
   reported by different references is always kept, one record per reference; never invent values the source lacks.
2. Positions: RefSeq v1.0 and v2.1 (liftover_tools) and all 13 cultivars (`curation/pangenome_anchors_dec2026/relift.py`).
3. Traits: map to existing DIS traits; add a DIS entry only when nothing fits.
4. Papers list: one `PA_` entry per new source in `seed_ab01.json`, citation checked against Crossref.
5. Tools and analyses read st.reports live (home statistics, trait menu, map, records table, Meta-QTL, Meta-GWAS, Mega locus explorer,
   Genomic interval search, Candidate gene mapping, Marker info and mapping, Annotate hits, Major genes explorer, CSV): after the import,
   load the page headless and confirm the new records appear in the statistics, the trait menu and a Meta-QTL/Meta-GWAS run.
6. Curation note and scripts under `curation/<module>/`; check the artifact size before publishing.


## How the page loads (since December 2026): fast bundles
`web/fast/` holds the page's load path, built by `curation/fastload_dec2026/build_core.py` from a dump of
`st.reports` taken from the live page (see that folder's README):
- `fast/core01..08.json` - columnar core: every field needed to draw, filter and analyse, with RefSeq v1.0/v2.1
  positions. Read synchronously at startup (about 22 MB, ~4 MB on the wire).
- `fast/pa.json`, `fast/rare.json`, `fast/sources.json`, `fast/papers.json` - paper entries, rare fields, sources.
- `fast/det01..20.json` - note and evidence, fetched in parallel in the background after first paint.
- `fast/asmc_<assembly>_NN.json` - the 13 cultivar assemblies, fetched per record when a drawer or a download
  needs them (`ensureRecord`, `ensureAsmAll`).
- `fast/manifest.json` - the file list, with the id range of every det and asmc shard.

`web/seed_*.json` (and `web/seed_base.json`, the records that used to be inline in index.html) remain the
**source of truth**: new loci are still added there, exactly as before. They are no longer fetched by the page
when the bundles are present; the seed-file path stays in index.html as the fallback and runs whenever
`fast/manifest.json` is missing.

**After changing any seed file, rebuild the bundles and verify, or the page will still show the old data:**
1. serve `web/` and dump the records: see `curation/fastload_dec2026/README.md` (Playwright, with the bundles
   disabled, so the dump comes from the seed files);
2. `python3 -I curation/fastload_dec2026/build_core.py`;
3. load the page headless and check the record count, the trait menu and a Meta-QTL/Meta-GWAS run;
4. commit, push, and republish `index.html` plus the changed `fast/` files to the artifact.

The artifact carries `index.html`, `fast/core*`, `fast/det*` and the small `fast/` files (since 25 Dec 2026 not `seed_base.json` either: the artifact was within 400 KB of its cap, and that file is read only when `fast/manifest.json` is missing).
Website-only, because the artifact is near its 256 MiB cap: all `web/seed_*.json` including `seed_base.json` (the build input) and
`fast/asmc_*` (cultivar positions, about 49 MB). When a cultivar shard is not served the page marks that
assembly unavailable (`__FAST.noasm`) and leaves it out of the assembly list, so the Claude page shows every
record on RefSeq v2.1/v1.0 with its notes, and the website shows the 13 cultivar assemblies as well.

## Curation files
All atlas-making material (paper lists, screening decisions, download trackers, curation notes) is kept in this
repository under `curation/` (one subfolder per module, e.g. `curation/biotroph_papers/`). Update the files there
whenever a list or tracker changes; never commit PDFs of papers.

## Consortium contributions (Dec 2026)
The consortium is named **International Wheat Trait Discovery Consortium** (27 Dec 2026); use this exact name wherever the member group is mentioned on the page.
Members add or edit records through the Contribute form with proof; the owner approves on the Claude page; approved changes reach
the website through `web/fast/community.json` (an overlay read at start-up, no bundle rebuild). The scheduled sync, the database
collections (`submissions`, `approved`) and the test are described in `curation/consortium/README.md`. When the owner supplies new
loci the standing rule above still applies; community records are not seed records, so never merge `community.json` into a seed file
without removing the same ids from it.
