# Liftover tools (copied from the owner's Mac folder data/WheatNHR_liftover, 8 Dec 2026)

- `liftover_atlas.py`: gene-anchor liftover (RefSeq v1.0 <-> v2.1 and to the 13 cultivar assemblies); `lift(chr, lo, hi, anchors, target)`.
- `_ref_cache.json.gz`: IWGSC v1.1 HC gene positions on RefSeq v1.0 (`ref`) and v2.1 (`v21`), used as anchors.
- `v11_to_v21_HC.tsv.gz`: v1.1 to v2.1 gene ID map.
- `pangenome_anchors.py`: the October anchor builder (genes near loci only); superseded by
  `../pangenome_anchors_dec2026/anch.py` (genome-wide).
- `validate_liftover.py`, `shared_region_genes.py`: checks and shared-region gene lists used in October.
- `README.txt`: the original notes.
Not copied (too large, public): cultivar CDS/GFF files from Ensembl Plants and the IWGSC annotation files; download them
again from Ensembl Plants / URGI if the anchors must be rebuilt.
