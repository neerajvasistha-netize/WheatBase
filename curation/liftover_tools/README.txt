WheatNHR-Atlas liftover: RefSeq v1.0 -> RefSeq v2.1 and the wheat pangenome
===========================================================================

Put the downloaded files in these folders (inside ~/data/WheatNHR_liftover). Keep the original file names; do not unzip.

1) refs/   (IWGSC files, from URGI: https://urgi.versailles.inrae.fr/download/iwgsc/IWGSC_RefSeq_Annotations/)
   - v1.1/iwgsc_refseqv1.1_genes_2017July06.zip
   - v2.1/iwgsc_refseqv2.1_gene_annotation_200916.zip   (contains the v2.1 GFF3 and the v1.x -> v2.1 ID mapping)

2) pangenome/   (Ensembl Plants FTP, one GFF3 per assembly: https://ftp.ebi.ac.uk/ensemblgenomes/pub/plants/current/gff3/)
   Open each folder whose name starts with "triticum_aestivum_" (one per cultivar: Jagger, Mace, Lancer,
   Landmark, Julius, Norin61, ArinaLrFor, Stanley, SY Mattis, Cadenza, Claire, Paragon, Robigus, Weebill,
   Alchemy, Renan, Kariega and the others listed) and download the single file ending in ".gff3.gz"
   (not the "chr"/"chromosome" split files and not the "abinitio" files).
   Ensembl's cultivar annotations carry the projected IWGSC v1.1 gene IDs, which the script uses as anchors.
   Optional: other Triticum species folders (spelta, dicoccoides, turgidum) can be added the same way.

The script (liftover_atlas.py) then writes to output/:
   liftover_wide.tsv     one row per atlas report, columns for every assembly (chr, start, end, flag)
   liftover_long.tsv     one row per report x assembly, with anchor counts
   liftover_summary.tsv  count of each quality flag per assembly

Quality flags
   ok                 3 or more collinear anchor genes, locus ends within 2 Mb of an anchor
   few_anchors        fewer than 3 anchors: treat position as approximate
   wide_gap           a locus end is more than 2 Mb from the nearest anchor
   inverted           local gene order is reversed in the target assembly (orientation differs)
   other_chromosome   anchors land on another chromosome (possible translocation or assembly error)
   unmapped           no anchor genes found
   as_reported        report was already on RefSeq v2.1 in the source paper
