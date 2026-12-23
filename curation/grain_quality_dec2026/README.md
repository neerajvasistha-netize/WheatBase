# Grain-quality trait correction (23 Dec 2026)

Owner request: "correct trait and no combined", using `WheatBase_Traits_References.xlsx` (sheet Loci, one row per locus, 128 sources).

* `match.py` matches each atlas record to its workbook row (source, then locus name / peak marker / marker ID, then chromosome, then page and table of the note).
* `traits.py` maps every workbook trait wording to ONE atlas class (synonyms share a class, every other quantity gets its own class) and gives the section of each new class.
* `fix_gq.py` (dry run by default, `--apply` writes) gives each matched record one trait (`disease`, `trait`, `evidence`, note, curation), splits a locus listed for
  several traits into one record per trait (ids `<id>-t2`, `-t3`; PVE and LOD stay those of the locus), adds the new classes to DIS and writes the seed files.
* `loci_traits.csv.gz` is the part of the workbook that the scripts read (source, locus, markers, trait, basis, page and table).
* Outputs: `trait_to_class_map.csv` (workbook wording -> class), `left_unchanged.csv` (records not changed and why), `conflicts.csv`.

Rules used: rows with basis Source table, Study phenotype, QTL name and study terminology or Results text are applied; Candidate region only and Table scope only are
applied when the row names a single trait; Unresolved, Gene family only, Pathway only, Study scope only and combined rows with a weak basis are left, as are three
labels that are not traits (carotenoid marker panel, hydroxycinnamic acid metabolism, volume percentage of A- or B-type starch granules). A record whose atlas class is already
a specific, different trait is left and listed (8 records). The 340 records of five sources for which the workbook holds only a few rows (DX_WB_B25_1206, B28_1365, B31_1496,
B35_1705, B27_1321) are left. After `--apply` the fast bundles were rebuilt (`curation/fastload_dec2026`).
