# Three papers supplied on 1 Jan 2027

Script: `build.py` (run once from the repo root on a clean checkout: `python3 -I curation/three_papers_jan01_2027/build.py`).
Input table: `li2027_table2_rows.json` (the 49 detection rows of Table 2 of Li et al., read from the PDF with pdftotext 24.02.0 and checked by eye;
`L` and `R` are the positions of the flanking Axiom probes in `curation/axiom_positions_dec2026/axiom_positions_refseq_v1.tsv.gz`).

| Paper | Status in the atlas before | What was done |
|---|---|---|
| Tidakbi et al. 2026, G3 16(12):jkag291, doi 10.1093/g3journal/jkag291 | In the atlas: source `Tidakbi2026G3`, records S180-001 to S180-020 (`seed_ad64.json`) | Nothing added. The 22 loci of Table 3 are there: 19 SNP records plus the Jamestown 1BL haplotype record, which holds the three 1B SNPs (166.44, 332.26, 435.47 Mb). |
| Li et al. 2026, Theor Appl Genet 140:1, doi 10.1007/s00122-026-05458-5 | In the atlas as 53 records without positions (source `DX_WB_B31_1483`, `seed_dx03.json`; markers cut to six characters) | 38 QTL records completed from Table 2 and Table 3 (full flanking probes, LOD, PVE, additive effect, note); 15 of them now have a RefSeq v1.0 interval, lifted to v2.1 and the 13 cultivars. Three Table 2 QTL that were missing are new records (LI27-01 to LI27-03, in `seed_j27a.json`). |
| Kaur et al. 2026, Plant Pathology 76(1):e70352, doi 10.1111/ppa.70352 | Not in the atlas | New record KA27-01, QPm.eubs-2B, in `seed_j27a.json` (source `Kaur2026QTLseqPM`, paper entry `PA_Kaur2026QTLseqPM` in `seed_ab01.json`). |

Crossref was checked for all three DOIs (titles, authors, volume, article number; Kaur online 31 Dec 2026, issue 1 of 2027).

## Li et al.: how records were treated
* One record per QTL name, as in the earlier extraction. Where a QTL was detected in several environments (PD Pidu, XJ Xiaojian, QY Qingyi) the PVE field holds the range, the
  statistics field the highest LOD, and the note lists every detection (cM position, markers, LOD, PVE, additive effect).
* Position, in this order: (1) the two flanking markers are the pair of a Table 3 cluster and the printed interval is 50 Mb or less: that interval, grade B (clusters 1 on 2D,
  34.43 to 37.04 Mb, and 3 on 5D, 459.21 to 495.06 Mb); (2) both flanking Axiom probes are on the stated chromosome and within 30 Mb: the interval between them, grade C
  (the positions of Table 3 are these probe positions plus 35 bp); (3) otherwise the record stays chromosome-only, grade D, and the note says why (span above 30 Mb,
  probe missing from the table, or the wide Table 3 clusters 2 on 2A, 527 Mb, and 4 on 6A, 354 Mb).
* 23 QTL stay chromosome-only. The four entries that repeat a QTL already listed (later mentions in Tables 4 and 5 or in the text) and the 11 marker (MTA) records of the same
  intervals were left as they were; the notes of the four repeats point to the record that carries the values, so the locus is not counted twice.
* Inconsistencies in the paper are recorded in the notes, not corrected: the abstract gives PVE 21.13% for QWGC.swust-2DL, Table 2 gives 23.13% (used);
  QZS.swust-6AL has identical values for Pidu and Qingyi; QTW.swust-4DL.2 has the chromosome 4DS and a left probe (AX-169335100) that is not in the probe table;
  QZS.swust-7AS is listed on 7AL but both probes are at 11.0 and 27.1 Mb on 7A; QGH.swust-6AL has markers different from cluster 4, in which Table 3 lists it.
* Sign of the additive effect: positive, the increasing allele comes from MM902; negative, from Taichung 29 (as stated in the paper).

## Kaur et al.
QPm.eubs-2B: RefSeq v2.1 2B 530,048,993 to 540,080,260 bp (Table 3), peak delta-SNP-index 0.94 at 531,297,586 bp, tightest-linked marker SNP_2B_530235618 (exon 4 of
TraesCS2B03G0943300), grade A. The PVE of 98% comes from 15 resistant plus 15 susceptible selected F2 plants, so it is written in the statistics field with that
caveat, not in the PVE field. The QTL-seq peak region (530.24 to 538.41 Mb) and the population are in the note. Raw reads: GitHub repository QTLseq_PM_wheat.

## Tools and versions
Python 3.13.18; pdftotext (poppler) 24.02.0; the atlas liftover (`curation/liftover_tools/liftover_atlas.py`) and `curation/pangenome_anchors_dec2026/relift.py`;
bundles rebuilt with `curation/fastload_dec2026/build_core.py` and checked headless with Playwright 1.63.0 (Chromium 158.0.8127.88) and Node 22.23.5.
