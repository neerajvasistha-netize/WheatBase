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
- Large source data that the site does not load (full anchor sets, caches) goes under `curation/`, gzipped, with
  each file under 100 MB (GitHub's per-file limit).

## Curation files
All atlas-making material (paper lists, screening decisions, download trackers, curation notes) is kept in this
repository under `curation/` (one subfolder per module, e.g. `curation/biotroph_papers/`). Update the files there
whenever a list or tracker changes; never commit PDFs of papers.
