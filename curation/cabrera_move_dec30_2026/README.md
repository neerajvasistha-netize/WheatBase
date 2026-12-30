# Round 7 (30 Dec 2026): 86 Cabrera records moved out of Grain quality

Round 6 left 552 records in the umbrella class Grain quality because their papers do not tie them to a trait. 86 of them are
the two Cabrera papers, whose supplementary tables list regions of the genome, not trait loci. At the owner's word ("Move")
they are now in two classes, one per phenomenon, so that no class names two things.

| Paper | Table | Records | Class now |
|---|---|---|---|
| Cabrera et al. 2014, Crop Science (10.2135/cropsci2013.09.0601) | Supplementary Table S1: regions where allele frequency changed with release year (R2, p-value and frequency change of the main marker) | 58 | Allele frequency change over release years |
| Cabrera et al. 2015, Theoretical and Applied Genetics (10.1007/s00122-015-2580-3) | Supplementary Table 3: blocks longer than 20 cM with significantly skewed allele frequencies, per population | 28 | Segregation distortion |

Both classes are in a new section, Population genetics (menu group "Population genetics and genome evolution", under
"Other traits/characters"), because no existing section fits. The records keep their ids and stay chromosome only (no physical position).

## What was checked

`match_tables.py` matches every record to its row of the supplementary table, from the extracted paper text (`table_match_r7.csv`):
* 2014: 56 records match one table row (chromosome, R2 and p-value); 2 records share chromosome, R2 and p-value with a second row of another marker type, so they carry no marker type and no name role. The 56 matched records are 44 DArT and 12 SNP.
* 2015: all 28 records match exactly one row (chromosome, number of markers, block length, frequency and parent of the predominant allele). Populations: 91193D1/92210D5 (9), Foster/Pioneer 25R26 (9), USG 3209/Jaypee (5), Foster/Kanqueen (5).
* The extraction had read table columns as marker fields. In 2014 the locus name is the number of markers in the region (34 records) or the number of loci gaining or losing an allele (22 records), and the PVE field is the regression R2. In 2015 the locus name is the number of markers in the block, the "genetic position" is the block length in cM, and "favourable allele" and "donor" are the frequency and the parent of the predominant allele; the population is not an association panel. Each record's note now says this.
* The 2014 table lists 82 regions (59 DArT, 23 SNP); the atlas holds 58 of them. The other 24 rows were never extracted.

## What changed

* 86 records: class, trait wording, evidence and note (a correction paragraph), curation mark "moved out of Grain quality: not a trait locus (30 Dec 2026)". The earlier class is kept in `_disease_was`.
* The two paper entries (PA_ lines in seed_ab01.json) now carry the new classes.
* index.html: two classes added to `DIS`, one group added to `TRAIT_TREE`.
* Fast bundles rebuilt from the seed files (160,250 records, unchanged count): core01 to 09, det17 to 26, manifest.json, papers.json.
* Page check (headless, Playwright): Grain quality 548 to 462 records on the page, the two new classes 58 and 28; Meta-QTL 968 clusters from 12,918 collapsed loci (22,571 records) and Meta-GWAS 1,628 regions, identical to round 6; no page errors; the bundle dump equals the seed dump record for record (apart from empty string versus null and float rounding, as in round 6).

## Not changed

* The record type field `cls` stays MTA for these 86 records (the page has no other value that fits). Say if you want a new value.
* 466 records remain in Grain quality and 1 in Grain area and shape (see ../grain_split_dec30_2026/left_unchanged_r6.csv for the reasons); the 86 above are no longer in that list.

## Files

`match_tables.py` (needs the extracted paper texts), `table_match_r7.csv`, `apply_r7.py` (dry run without `--apply`), `decisions_r7.csv`.

Tools: Python 3.13.18, Playwright for Python 1.63.0 with Chromium 158.0.8127.88, git 2.43.0.
