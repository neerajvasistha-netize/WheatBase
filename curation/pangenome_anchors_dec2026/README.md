# Genome-wide pangenome anchors and re-liftover (8 Dec 2026)

Problem: the October anchor files (`pangenome/anchors_*.tsv`) were built only from the 31,156 Chinese Spring genes lying near the
loci the atlas held then, so loci added later in other regions (most abiotic and Gemini records) came out "unmapped" in all 13
cultivar assemblies (about 8,600 loci).

Fix: `anch.py` matched the other 75,757 IWGSC v1.1 HC genes (CDS taken from RefSeq v2.1 via the v1.1 to v2.1 ID map) against each
cultivar's Ensembl Plants CDS with minimap2 (mappy, preset asm10), with the original thresholds (identity >= 0.95, >= 60% of the
Chinese Spring CDS covered, primary hit, same-chromosome hit preferred). New anchors were added to the October ones
(`anchors_*.tsv.gz` here: 52,763 for Kariega, 80,583 to 90,633 for the others).

`relift.py` then re-lifted, with `liftover_atlas.lift` (unchanged gene-anchor method), every cultivar entry flagged unmapped,
few_anchors or wide_gap or missing, keeping an old entry when the new one was not better. RefSeq v2.1 records without a v1.0
position were first converted to v1.0. Check: on 400 previously lifted loci the denser anchors reproduce the old positions
(median difference 0 Mb, over 90% within 1 Mb).
Result: 27,267 of 27,281 positioned loci have cultivar positions (the rest are chromosome-arm placements).
