# Specific traits for the three generic classes (24 Dec 2026)

Request (owner, 24 Dec 2026): the classes **Glaucousness and cuticular wax**, **Spike and grain traits (trait not stated)** and
**Grain quality** are too general. Find the trait in the source papers on the Mac, give every locus its own specific trait, and say which
papers or supplementary tables still have to be downloaded. No generalising.

## Result

| | records |
|---|---|
| locus records that were in the three classes | 6,353 |
| now one specific trait class, read from the paper | 4,551 (4,345 existing records plus 206 new records for loci that the paper lists for several traits) |
| still in a generic class (the paper files on the Mac do not give the trait) | 2,008 (Grain quality 1,529; Spike and grain traits 479; Glaucousness and cuticular wax 0) |
| trait classes the specified records now sit in | 148, of which 52 are new classes (each names one trait; sections set in `sections.py`) |

Glaucousness and cuticular wax is finished: all 532 records are now **Glaucousness** (Zahedi 2026, Sharma 2025 and the other papers give a
visual glaucousness score). Paper-list entries (PA_) of 46 papers were set as well (14 papers that report several traits take the most frequent
trait and name all traits in the paper note).

## How the trait was read (in this order, per record)
1. the trait wording the record already carries, when it names one trait (matched to a class through `alias.py` / `alias_more.py`; the exact wording stays in `trait`);
2. a rule for papers with a single trait, or a code list printed in the paper (`rules.py`);
3. the trait code inside the QTL name (for example `QGW.xxx-2A`) or a trait column of the paper's marker table;
4. the trait code or wording printed on the record's own table row (rows are matched on marker/QTL name, narrowed by the record's PVE and p-value);
5. a record is never given a trait the paper does not state; when the paper lists a locus for several traits it becomes one record per trait (ids `<id>-t2`, `-t3`; PVE and p-value are those of the locus as printed).

Every changed record carries `_disease_was` (the old class), `trait` / `trait_kind`, an `evidence` line, a sentence in `note` and the marker
`trait specified from the source paper (24 Dec 2026)` in `curation`. The old class names stay in the class list because 2,008 records still use them.
The page merges seed files by record id (later files replace earlier ones), so every copy of an id was changed and each new split id was made once.

## Files
- `fix_traits.py` (dry run by default, `--apply` writes the seed files and the new classes into `web/index.html`), `fix_pa.py` (paper entries), `engine.py`, `rules.py`, `alias*.py`, `lines.py`, `join.py`, `abbr.py`, `sections.py`: the method.
- `dump_records.py`, `verify_page.py`, `meta_check.py`, `ui_check.py`: rebuild-and-check helpers (see `curation/fastload_dec2026/README.md`).
- `finalize.py`: builds the review files below from the seed files.
- `trait_to_class_map.csv`: every trait wording read from a paper, its class, section and how it was read.
- `left_unchanged.csv`, `source_status.csv`, `download_list.csv`, `WheatBase_trait_download_list.xlsx`: what is still generic, per paper, and the papers or supplements to download (with a reason for each).
- `possible_duplicates_kept.csv`: 82 groups of records of one paper that now share locus, class, PVE and p-value. They were kept; check them (several are repeated rows of one table).
- `paper_entries_set.csv`, `numbers.json`, `sources_in_scope.csv`.
- `WheatBase_papers_to_download.bib`: the papers of `download_list.csv` for Zotero (227 entries, 229 of the 235 sources; the two sources that are the same paper share one entry). Built by `make_bib.py` from Crossref records (cached in `bib_crossref_cache.json`). Every item is tagged `WheatBase download` plus `no paper file`, `needs supplementary table` or `trait not beside loci`; `check DOI` marks the 13 sources whose DOI the atlas held only in part and was read from a file name or a title search (`bib_check.csv`). `bib_unresolved.csv` lists the 6 sources (143 loci) with no DOI.

## To continue
Put the papers and supplementary tables from `download_list.csv` on the Mac, extract their text into `/home/claude/work/txt/<SOURCE>.txt` (same names as the other sources), add any new wording to `alias_more.py`, and run `fix_traits.py --apply`, `fix_pa.py`, then the rebuild in `curation/fastload_dec2026/README.md`, `verify_page.py`, `meta_check.py` and `finalize.py`. Records already specified are skipped.

## Checks run (page on the rebuilt bundles)
159,757 records load; the bundle reproduces the seed-file dump for every record (disease and trait); Meta-QTL gives 998 clusters (same as before; 18,844 loci used instead of 18,826 because of the new split records) and Meta-GWAS 1,634 regions (same as before); no page errors.

## Second round (24 Dec 2026, evening): Grain quality read online
`../grain_quality_online_dec24_2026/` reads the open full texts and supplements of the 163 source papers of the "Grain quality" class. 720 of the 1,527 records
(plus 45 paper entries) now carry a specific trait, 36 records were split into 40 new ones, and 58 new trait classes were added. 807 records stay in "Grain quality"
(reasons per paper in `../grain_quality_online_dec24_2026/unresolved_by_source.csv`). After the change the page loads 159,797 records, Meta-QTL gives 998 clusters and
Meta-GWAS 1,634 regions, and the bundles match the seed files on every record (disease and trait). Totals in `numbers.json` (all three classes): 6,353 records, 5,311 specified, 1,288 still generic
(Grain quality 809, Spike and grain traits (trait not stated) 479).
