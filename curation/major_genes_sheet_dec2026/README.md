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
