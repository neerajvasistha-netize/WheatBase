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

## Statistics added (10 Dec 2026, owner's request: statistics suited to physical positions)
Positions in Mb are not genetic distances, so the tests use a background that follows how published loci are spread along wheat
chromosomes: gene density (RefSeq v2.1 genes in genes_all.json), which tracks recombination (gene-rich distal regions).
- Study enrichment (meta-QTL and meta-GWAS): for every study with loci on the chromosome, P(study hits the window) =
  1 - prod over its loci of (1 - share of the chromosome's genes in the window); for meta-QTL the window is the CI widened by each
  locus's own 95% half-width, for meta-GWAS the LD interval. The observed number of independent studies is compared with this
  Poisson-binomial distribution (exact), giving observed/expected studies and p; Benjamini-Hochberg FDR q over all clusters/regions.
  Clusters are found from the same data, so q ranks support and is not an exact post-selection test.
- Heterogeneity (meta-QTL): Cochran's Q of member positions around the peak, sum((x_i - mu)/sd_i)^2 with n-1 df, p from the chi-square
  distribution, and I2 = (Q - df)/Q. I2 under 50%: members consistent with one locus; high I2: the cluster may join neighbouring loci.
- Meta-GWAS combined p: each study's smallest p among its m associations in the region is Sidak-adjusted, 1-(1-p)^m, before Fisher or
  Stouffer, so studies that report many SNPs in one region are not favoured; Bonferroni and BH FDR over regions.
All values are in the tables (columns "Studies obs/exp (FDR q)", "I2 (p het.)", "FDR q") and in the CSV exports.
First run on 10 Dec 2026: 922 meta-QTL, 57 enriched (q < 0.05), 303 homogeneous (I2 < 50%); 1,833 meta-GWAS regions, 1,745 with
combined-p q < 0.05 (inputs are already significant associations), 21 enriched in independent studies (q < 0.05).

## PVE values (10 Dec 2026)
Mean PVE of MQTL-1B.26 showed 887.8%: the member SX-05427 (Yu et al. 2021) had the marker IWB6924 in its PVE field and the page read 6924. Fixes: index.html reads PVE through pveNum() (scientific notation such as 5.2E-2 read correctly; marker/environment codes ignored; R2 fractions converted to % when the field says 'fraction' or every PVE of that source is <= 1; values over 100 dropped), used for the meta-QTL weights and mean PVE; 266 PVE fields that held marker or environment codes were emptied, the code kept in the note (curation/corrections/pve_field_cleanup_dec2026.py). MQTL-1B.26 mean PVE is now 25.5%. Because PVE enters the locus weights, the mixture model now gives 883 meta-QTL (was 922).

## Speed fix (10 Dec 2026)
pveNum() re-counted all 63,000 records on every call (Object.keys), so Meta-QTL took about 77 s. The per-source fraction list is now built once per run (pmqInputs); Meta-QTL runs in about 11 s again, Meta-GWAS about 2.5 s, page load unchanged (about 3 s headless).

## Independence and random effects (10 Dec 2026, owner: "fix the problem")
1. One observation per study per locus (meta-QTL): loci of the same study on the same chromosome whose centres lie within each
   other's 95% intervals (several environments, years, traits or models of one population) are merged before the mixture is fitted
   (collapseStudy in index.html). Position = precision-weighted mean; sd = median sd of the reports (not reduced: not independent).
   9,601 records -> 7,832 independent loci. The member CSV still lists every record, with the merge noted.
2. Independent study identity (studyOf): sources with the same DOI are one study; a compiled record naming "Original study: Author
   et al. YEAR" joins the atlas source of that paper when exactly one source has that first author and year (otherwise it is its own
   study). Used for study counts, minimum-studies filters, disease study counts, GWAS validation (other studies only), enrichment,
   meta-GWAS clumping/combination and the high-confidence loci.
3. Random-effects meta-QTL (DerSimonian-Laird): tau2 = max(0,(Q-df)/(sum w - sum w^2/sum w)), peak = sum w*x/sum w* with
   w* = 1/(sd^2+tau2), 95% CI = peak +/- 1.96/sqrt(sum w*). A heterogeneous cluster gets a wider interval; tau2 is in the CSV.
Run on 10 Dec 2026: 827 meta-QTL (median 95% CI 2.8 Mb), 38 enriched in studies (q < 0.05), 211 with I2 < 50%; 714 validated by GWAS
(wider, more honest CIs contain more GWAS loci); 1,830 meta-GWAS regions; 1,147 high-confidence overlaps. Meta-GWAS LD windows are
still the placeholder settings (A 3, B 3, D 5 Mb) until cited values are supplied.

## Meta-GWAS LD windows (10 Dec 2026, owner: "take standard LD which is acceptable in several papers")
Defaults now A 4.2, B 4.8, D 8.0 Mb (were placeholders 3/3/5): means of two bread wheat panels genotyped with the 35K Axiom array
that report LD decay per subgenome on the physical map:
- Kumar S, Kumari J, Bhusal N, et al. (2020) Front Plant Sci 11:549743, doi 10.3389/fpls.2020.549743: 205 accessions, 11,911 SNPs;
  A 3.2, B 4.3, D 6.8 Mb (whole genome 6.4 Mb) at the background r2 0.167.
- Devate NB, Krishna H, Parmeshwarappa SKV, et al. (2022) Front Plant Sci 13:943033, doi 10.3389/fpls.2022.943033: 282 lines,
  10,546 SNPs; A 5.24, B 5.26, D 9.22 Mb (whole genome 7.15 Mb) at half LD decay.
Both show slower decay in the D genome, the usual pattern in wheat. Densely genotyped panels (GBS, exome capture) report much
shorter decay (e.g. well under 1 Mb), so these array-based values are conservative. Result: 1,389 meta-GWAS regions (wider windows
merge neighbouring regions; was 1,830), 19 enriched in independent studies (q < 0.05), 1,130 high-confidence overlaps.

## Candidate genes inside the analyses (14 Dec 2026)
Owner: no candidate genes with Meta-QTL, Meta-GWAS and the Mega locus viewer. The detail view shared by the three (pmqView) now
holds a "Candidate genes" section: the high-confidence genes of the IWGSC RefSeq v2.1 annotation inside the interval (meta-QTL 95%
CI, meta-GWAS LD interval, mega-locus overlap), defence-related classes first and then by distance to the peak, with class counts,
v1.1 and v2.1 gene IDs, position, distance to the peak, description, a CSV of all of them and a button to the gene tools. When no
gene lies inside, the nearest defence-related genes within 2 Mb are named. The Meta-GWAS table gained a "Genes (defence)" column
(Meta-QTL and the Mega locus viewer already had one) and its CSV two columns, genes_in_LD_interval and defence_related_genes.
