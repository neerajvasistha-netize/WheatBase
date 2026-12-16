# Hammers et al. (2026), wheat stem sawfly: traits, positions and a duplicate table (16 Dec 2026)

Theoretical and Applied Genetics 139:221, doi 10.1007/s00122-026-05317-3, "Identifying marker-trait
associations for wheat stem sawfly resistance". Citation checked against Crossref. The owner supplied the
paper and its supplementary file (122_2026_5317_MOESM1_ESM.docx).

## What the atlas held before

279 records from the December bulk import, every one of them filed under the umbrella class "Wheat insect
pests", with no trait on 268 of them, **no physical position at all**, `ref` set to RefSeq v1.0 and a note
saying "Population: RIL". The paper is not a biparental study: it is a GWAS over 2,503 lines of the Colorado
State University hard winter wheat breeding programme (F3 bulks to released cultivars), 11,502 observations
in 45 site-year environments, 2014-2025.

## What changed

**The 268 rows of Supplemental Table 5** carry the model that produced each association, and the model names
the trait. All 268 now carry a trait and a class:

| model | n | class | trait |
|---|---|---|---|
| CUT, C1, C2, C3 | 114 | Wheat stem sawfly | Wheat stem sawfly cutting score (CUT, 1-9 visual scale) |
| SOLID, S1, S2, S3 | 104 | Stem solidness | Stem solidity rating (SOLID, 5-25 scale over internodes) |
| HT | 31 | Plant height | Plant height (HT, cm) |
| HD | 19 | Days to heading | Heading date (HD, Julian days) |

The fixed-effect and split-population models (C1-C3, S1-S3) are named in each record's note, so a C3
association is marked as coming from the hollow-stem subset and not from the whole panel. Supplemental
Table 12 gives a trait for the 11 peak markers of those models, and it agrees with the model column for all
11 - an independent check on the assignment.

**Positions.** Every SNP name carries its coordinate (S3B_844887153 = chromosome 3B, 844,887,153 bp), and the
Methods state the reads were aligned to IWGSC RefSeq Chinese Spring v2.1. The Position column of
Supplemental Table 5 matches the name on all 268 rows (asserted in the import). So all 268 now have a
position on v2.1, lifted with the gene-anchor tools to RefSeq v1.0 and to all 13 cultivar assemblies; grade
raised from D to A (peak SNPs read from the paper's own table on a stated assembly). The SSt1 peak marker
S3B_844887153 lands at 829.4 Mb on v1.0, in the known SSt1 region of 3BL.

**Statistics.** Each record gained the effect and its standard error, -log10(p) with the p-value, MAF and the
alleles, and whether the association clears the Bonferroni threshold or only the paper's exploratory
threshold (4 <= -log10(p) < 5.65). PVE is the paper's RLR2, **multiplied by 100**: RLR2 is a proportion, and
the first import had stored 0.01 as "0.01%" rather than 1.00%.

**Eleven records dropped.** They came from `tbl[11]`, which is Supplemental Table 12 - not a locus table but a
cross-reference of *other* publications that found QTL on the same chromosomes as this study. Its Marker
column repeats this paper's own 11 peak markers, which Supplemental Table 5 already supplies with full
statistics, so the 11 were duplicate rows of the same reference and carried no numbers of their own. The
other papers it names (Varella, Nilsen, Sherman, Ávila, Hai, Dreccer, Ren) correctly became no records here.

Records: 152,791 -> 152,780.

## Checked on the page

268 records, all with a trait and a position; classes Wheat stem sawfly 114, Stem solidness 104, Plant height
31, Days to heading 19; both new classes now appear in the trait menu (Insect and Agronomic, in alphabetical
order) and in the genetic-tool trait pickers, which they did not before because they had no records; a
Meta-GWAS run over the two new traits reads all 218 positioned MTAs, all with a reported p, and returns no
region, because a region needs two independent studies and these traits are so far carried by this one; no
page errors.

## Left for the owner

Two other sawfly studies in the atlas are still filed under umbrella classes and were left alone, as only
this paper's records were in scope: Sherman et al. (2010), 1 record under "Other agronomic traits", and
Varella et al. (2015), 3 records under "Wheat insect pests". Say the word and they move to Wheat stem sawfly
or Stem solidness.
