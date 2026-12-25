# Rahim, Kumar and Roy (2022), Plant Science 325:111452 (25 Dec 2026)

Genetic dissection of quantitative traits loci identifies new genes for gelatinization parameters of starch and amylose-lipid complex
(resistant starch 5) in bread wheat. doi 10.1016/j.plantsci.2022.111452. Atlas source `DX_WB_B15_0724`. The PDF was supplied by the owner
(not committed). Study: 186 Indian bread wheat genotypes, 3,691 ddRAD-GBS SNPs aligned to Ensembl Plants release 47 (IWGSC RefSeq v1.0), GLM with
the population-structure Q matrix (TASSEL 5), two seasons (2017-2018, 2018-2019), differential scanning calorimetry; ten traits (Methods 5.3):
SGTo, SGTp, SGTc, SGTe, SGTr (starch gelatinization onset, peak, conclusive temperature, enthalpy, temperature range) and ALcGTo, ALcGTp, ALcGTc,
ALcGTe, ALcGTr (the same five for the amylose-lipid complex).

## What was done

| step | result |
|---|---|
| Tables 3 and 4 read from the PDF text layer (`parse_tables.py`) | 144 SNP-trait rows (31 + 113); every SNP name agrees with its printed chromosome and bp position |
| 144 new MTA records, `web/seed_nw02.json` (`DX-RAHIM22-001..144`) | grade A (bp position as reported on RefSeq v1.0), PVE = R2, P and FDR P, season in the note, lifted to RefSeq v2.1 and the 13 cultivars |
| Tables 5 and 6 (gene tables) | 97 SNP rows; a gene takes a trait only when the trait column of Table 5/6 and Tables 3/4 agree for the same SNP and season |
| 15 of the 16 gene records still in "Grain quality" | trait set from the paper; one record per trait (`-t2`, `-t3`, `-t4` for the further traits); the old class is kept in `_disease_was` |
| `DX-08661`, `DX-08672` | already specific; the extra trait the paper lists gets its own record |
| 12 candidate genes the atlas lacked | added as class TG, one record per trait (`DX-RAHIM22-G..`), placed at the gene model (RefSeq v1.0 gene cache, lifted to v2.1 and the cultivars), grade B |
| two trait classes added to the trait menu (section Quality) | Starch gelatinization onset temperature, Starch gelatinization temperature range |

Not taken (`traits_not_taken.csv`): four gene-table traits that Tables 3/4 do not list for the same SNP and season. `TraesCS7B02G170900`
(`DX-08671`) stays in Grain quality because Table 6 names ALcGTp and ALcGTc for its SNP while Table 4 lists ALcGTe; the paper disagrees with
itself, so the trait is left for the owner to decide. `TraesCS7D02G279900` (Table 6 names ALcGTc, Table 4 lists ALcGTe) was not added for the same reason.

Files: `table3_4_snp_trait_rows.csv`, `table5_6_gene_rows.csv`, `rahim2022_snp_records.csv`, `gene_record_changes.csv`, `traits_not_taken.csv`.
Run `parse_tables.py <pdftotext -layout output>` then `add_rahim2022.py` from the repository root (it refuses to run twice).
Tools: pdftotext 24.02.0 (poppler), Python 3.13, relift lift-over of `curation/pangenome_anchors_dec2026`.

## Checks after the change (25 Dec 2026)

Bundles rebuilt from a dump of the seed files (160,004 records, 184 more than before: 144 SNP records, 18 new gene records, 22 extra records for
genes with several traits); bundles equal the seed dump on all 235 records of the source (0 mismatches); the page loads with no errors; both new
classes are in the trait menu (Playwright for Python 1.63.0, Chromium 158.0.8127.88). Meta-QTL 1,027 clusters (unchanged, its default input is
disease loci); Meta-GWAS 1,628 regions (was 1,629; the new SNPs join two existing regions). Grades: A 4,667, B 77,657, C 42,498, D 35,182.
