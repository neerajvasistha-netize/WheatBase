# Predicted miRNA regulators of wheat genes (web/mirna_targets.json)

- miRNAs: miRBase (www.mirbase.org/download/mature.fa, downloaded 2 Dec 2026), all 230 Triticum aestivum (tae-) mature
  miRNAs (identical sequences merged, names joined with "/").
- Transcripts: Ensembl Plants Triticum_aestivum.IWGSC.cdna.all.fa.gz (IWGSC RefSeq v1.1 annotation, 133,744 transcripts).
- Scoring (predict.py), after psRNATarget schema V2: ungapped miRNA-target pairing; mismatch 1, G:U 0.5, penalties at
  miRNA positions 2-13 weighted 1.5; at most 2 mismatch units in positions 2-13; expectation <= 3.0 kept (lower = stronger).
  Cleavage when positions 10-11 pair, otherwise translational inhibition. Best site per miRNA-gene pair.
- Result: 7,343 miRNA-gene pairs in 3,056 genes (2,990 keyed by IWGSC v1.1 gene ID in the JSON: "chr:number" ->
  "miRNA|expectation|C or T;...").
- Shown in the atlas as the "miRNA (predicted)" column next to the gene ID in every gene table (v2.1 IDs mapped back to v1.1).
  These are sequence-based predictions, not experimentally validated interactions.

## 2 Dec 2026: owner's conserved-miRNA catalogue (Conserved_Wheat_miRNAs_and_Targets_owner.xlsx, 35 families)
- 14 families with no member among miRBase wheat miRNAs (miR162, miR165/166, miR168, miR172, miR390, miR393, miR394,
  miR396, miR397, miR827, miR482/2118, miR528, miR1432, miR1119) were added by their canonical sequence from the
  catalogue (conserved_family_extra_miRNAs.fa; names end in "-cons", shown with *): 82 further pairs in 83 genes. The hits
  match the known target families (miR165/166 -> HD-ZIP III, miR172 -> AP2, miR393 -> TIR1, miR394 -> F-box, miR827 -> SPX,
  miR482/2118 -> NBS-LRR resistance genes, miR1432 -> calmodulin).
- mirna_families.json: each family's known target class, conservation and validation evidence from the catalogue,
  shown on hover; conserved-family miRNAs are bold in the column.
- The catalogue's own example gene IDs were checked for a target site of the family's canonical sequence
  (catalogue_listed_targets_site_check.json): of 54 listed IDs, 5 have a site with expectation <= 3, 3 between 3 and 5,
  44 have none and 1 is not an IWGSC v1.1 ID. These example IDs were therefore not used.
