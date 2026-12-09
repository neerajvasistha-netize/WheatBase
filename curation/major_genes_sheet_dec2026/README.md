# Owner's major/candidate gene sheet (10 Dec 2026)
Source: WheatBase_Major_Genes_All_Traits.xlsx (sheet Major_and_Named_Genes; 1,923 rows from 1,914 studies:
852 named major/cloned gene mentions, 1,071 predicted candidate genes). The workbook itself is not committed.

Predicted candidate genes (TraesCS IDs): 744 were already in the atlas from the same study (seed_dx01-04); 318 new ones were added
as web/seed_dx05.json (DX-C0001...), class MTA with "Predicted candidate gene" in the note, positioned at the gene model
(RefSeq v1.1 annotation; v2.1 IDs mapped back with liftover_tools/v11_to_v21_HC.tsv.gz), plus v2.1 and the 13 cultivars.
9 IDs had no gene model position and were left out.

Named major genes: 134 distinct genes after merging allele names (Rht-B1b -> Rht-B1 ...); 43 were already in the atlas.
The sheet gives no physical positions for them and its chromosome column is often wrong (e.g. Ppd-D1 on 2B, Rht8 on 4B,
WAPO-A1 on 6B), so positions were taken only from gene databases. Found with an exact NCBI symbol/alias (ncbi_sym.json) and
added to seed_mg01.json: Rht24 (TaGA2ox-A9), WAPO-A1, NAM-A1, Rht-A1. The other ~87 genes (Rht8, Rht18, Rht12, Rht13, Rht25,
TaSus1/2, TaGS5-3A, TaGW8, TaCKX6, GNI-A1, TaGS3, TaTGW6 ...) still need a verified gene ID/position from their cloning papers.

## Second batch (10 Dec 2026): genes searched in their cloning papers
Script: add_named_genes_batch2.py (MG-0033 to MG-0045; sources and PA_ entries checked against Crossref).
Added with a verified gene ID/position:
- Rht18 = GA2oxA9, TraesCS6A02G221900 (Ford et al. 2018, Plant Physiol); same gene as Rht24 (MG-0029), different allele
- Rht25 = TaPLATZ-A1, TraesCS6A02G156600 (Zhang et al. 2023, PNAS)
- TaGS5-3A, TraesCS3A02G212900 (Ma et al. 2016, PBJ)
- TaGS3-4A/7A/7D, TraesCS4A02G474000, TraesCS7A02G017700, TraesCS7D02G015000 (Yang et al. 2019, BMC Genet)
- TaGW8-B1, NCBI LOC123159884 alias GW8-B1 (Yan et al. 2019, Sci Rep)
- TaCKX6-D1, NCBI LOC123074281 alias CKX6-D1 (Zhang et al. 2012, New Phytol)
- TaSus1-7A/7B, NCBI LOC123151259 (ss1), LOC543390 (Ss1) (Hou et al. 2014, Plant Physiol); 7D left out (two candidate genes, no alias)
- TaSus2-2A/2B/2D, NCBI sucrose synthase 2 genes LOC123187938, LOC542972, LOC123052082 (Jiang et al. 2011, Funct Integr Genomics)
Not added (no verifiable Chinese Spring position):
- Rht8 (RNHL-D1; Mol Plant 2022): gene model TraesCSU02G024900 / TraesCSU03G0022100 is on chrUn in both RefSeq v1.0 and v2.1
- Rht12 (GA2oxA13, 5AL; Buss et al. 2020): no gene ID in the abstract or accessible text
- Rht13 (NB-LRR, 7BL; Borrill et al. 2022): annotated only as MSTRG.55039 on a non-Chinese Spring haplotype
- GNI-A1 (HD-Zip I, 2AL; Sakuma et al. 2019): gene ID only in SI Table S1, not accessible here
- TaTGW6 (4A; Hu et al. 2016) and TaTGW6-A1 (3AL; Hanif et al. 2015): no gene ID published in accessible text
