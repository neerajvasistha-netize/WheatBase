# Meta-QTL, meta-GWAS and high-confidence loci (computed in the atlas page)

All three analyses run inside web/index.html (Genetic tools) on the current atlas records, including
live database records. They are recomputed automatically whenever records are added or edited while
one of the three panes is open, and when a pane is opened after a change.

## Input: physical positions only (IWGSC RefSeq v2.1)
A record is used only if it has a position on RefSeq v2.1. Position basis (physBasis in index.html):
- reported: the position is printed by the source (grades A and B);
- marker: the source's markers placed on the genome by sequence (in silico PCR / BLAST; grade C);
- interp: interpolated from consensus genetic maps (excluded by default);
- none: arm only, unplaced, or arm conflict (grade D): always excluded.

## Meta-QTL (QTL from linkage mapping)
Each QTL is a normal distribution on RefSeq v2.1: an interval is taken as its 95% CI (sd = length/3.92);
a peak-only QTL gets peak ± 2.5 Mb. Intervals over 60 Mb are excluded. Weight = grade weight × (1 + PVE/50)
× (1 + LOD/20) where LOD is used only when the source reports it (no default). A Gaussian mixture is fitted
per chromosome by EM, the number of meta-QTL chosen by BIC (or AIC), after Veyrieras et al. 2007
(BioMercator). A meta-QTL needs at least 2 loci from at least 2 independent studies. Reported per
meta-QTL: peak, 95% CI, loci, studies, diseases with the number of studies each, mean PVE, maximum
reported LOD, catalogued genes in the CI, pangenome projection, genes and defence genes in the CI.

Validation through GWAS (column in the meta-QTL table): MTAs, QTNs and GWAS-derived QTL (records whose resistance
source is "Association panel") from studies other than those of the member loci, whose RefSeq v2.1 position lies inside the
meta-QTL 95% CI; reported as number of loci and number of studies, with the list in the CSV.

## Meta-GWAS (MTAs and QTNs from association mapping)
Each association is its SNP ± the LD decay distance of its subgenome (settings, default placeholders
A 3, B 3, D 5 Mb; replace with the values cited). Regions are found by clumping on study support: the
association with the most independent studies within ± LD (ties: smaller p) is the lead, all associations
within ± LD join it, repeat. Each study contributes its strongest association per region; a region needs
at least 2 studies. Reported p-values are combined by Fisher (or Stouffer); associations published without
a p-value add study support but no p-value is assumed. Bonferroni threshold over regions.

## High-confidence loci
Overlap of a meta-QTL CI with a meta-GWAS LD interval. Priority = independent studies + 2 (multi-disease:
at least two diseases each backed by two or more studies) + 1 (catalogued gene in the overlap) + 1 (meta-GWAS
combined p passes Bonferroni) + 1 (overlap at most 2 Mb) + 1 (projects to at least 80% of pangenome
assemblies). Markers to test: most frequently reported markers of the member MTAs and QTL.

Exports: WheatTraitMap_metaQTL.csv, WheatTraitMap_metaQTL_members.csv, WheatTraitMap_metaGWAS.csv,
WheatTraitMap_high_confidence_loci.csv.
