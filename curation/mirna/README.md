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
