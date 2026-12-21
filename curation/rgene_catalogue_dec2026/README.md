# Major R gene catalogue, and a triage of WheatBase_Extracted_All_Excel (21 Dec 2026)

The owner asked for anything in `/Users/neerajvasistha/Downloads/WheatBase_Extracted_All_Excel` not yet
taken. The folder was read over the device bridge and triaged.

## Already in the atlas, nothing to do

Atlas record notes name the workbook each record came from, which settles most of the folder:
`Codex_ReExtraction_Additional_and_Remaining_Revised.xlsx` (38,368 records), `Codex_ReExtraction_Master_Revised.xlsx`
(15,881), `WheatBase_DeepSearch_Batch1-7` (about 20,000 together), `Root_Remaining` and
`ReExtraction_Left_Papers_Recovered` (7,735). The unrevised `WheatBase_ReExtraction_*` files sit beside the
`_Revised` versions that superseded them.

`Wheat_mapping_MASTER_combined.xlsx` is `Wheat_mapping_database_FINAL.xlsx` plus 38 sheets from three other
workbooks. Its main sheets are already held, by marker: GWAS QTLs 99.6%, Stable QTLs 100%, Durum linkage
QTLs 100%, Rustamova supplementary MTAs 99.1%, GWAS QTNs 89.5%. Under-represented and still open: Candidate
genes (18.8%), Waterlogging marker map (8.6%), Hussain S3 MTAs (28.7%), Wang QTLs (20.5%), Sugar
associations (47.3%), Batch 3 mapping (63.1%).

## Not imported: WheatBase_Supplementary_Atlas.xlsx

195,915 rows, more than the whole atlas, and not a curated product. The trait column is unusable on most of
it: 28,684 rows have "GWAS p-value (two-tailed)" as the trait, 22,956 have the sheet name
`Table_Gene_List_MTA_dist`, 15,238 "Matrix eQTL GWAS p-value", 6,914 "Raw p-value eQTL", 2,406 `"fdr"`, and
34,210 say "trait not named in supplementary file" - 56,525 rows in all whose trait is a statistic or a
column header. 55% have no chromosome, only 2.9% name a reference assembly, 0.3% have a peak marker, and
the `chr` column is sometimes a 1-21 index rather than a chromosome.

The file carries its own `verify` flag, and the two tests barely intersect: of 195,915 rows, 34,233 are
flagged verified and 79,701 have a real trait name, but **only 5 rows are both**. Importing it would roughly
double the atlas with rows that cannot be read. Left alone.

## Imported: the major R gene catalogue

`Wheat_Major_Resistance_Genes_Catalog_v2_2_with_Markers.xlsx`, "audit-verified edition": 286 major
resistance genes with chromosome arm, verified IWGSC RefSeq v2.1 position where one exists, molecular class,
diagnostic and linked markers, primary donor and key references.

Matching used the gene symbol and every synonym in its cell, so `Lr34 (= Yr18, Sr57, Pm38, Ltn1)` matches an
atlas `Lr34`: **232 of the 286 were already atlas records, 54 were not.**

**54 new records**, `RGC-001` to `RGC-054`, in `web/seed_rg01.json`, 12 of them with a verified position:
Leaf rust 8 (Lr23, Lr29, Lr51, Lr74, Lr81-83, Lr27+Lr31), Stripe rust 8 (Yr2, Yr3, Yr4, Yr8, Yr51, Yr80,
Yr83, Yr86), Powdery mildew 7 (Pm1a, Pm33, Pm36, Pm37, Pm60, Pm64, Pm69), Stem rust 6 (Sr25, Sr27, Sr61,
Sr62, Sr63, Sr66), Tan spot 6 (Tsr1-Tsr6), Wheat blast 3, Loose smut 3 (Ut1, Ut2, Ut11), Cereal cyst
nematode 3 (Cre2, Cre6, Cre7), and one or two each for Fusarium head blight (Fhb8, Fhb9), Septoria tritici
blotch (Stb19, Stb20q), Septoria nodorum blotch (Snb3), common bunt (Bt12), barley yellow dwarf (Bdv1),
soil-borne wheat mosaic (Sbm2), wheat yellow mosaic (Ym2) and bacterial leaf streak (Bls1). Cloned genes are
class CG (9), the rest DG (45). Graded A where the catalogue verifies a position, C where it does not.

**84 existing records enriched**: 19 gained a verified RefSeq v2.1 position they did not have (Lr10 at
11.52 Mb, Lr20 at 717.88, Lr24 at 605.33 and so on) and 81 gained the catalogue's diagnostic or linked
markers, with the catalogue's entry recorded in each note.

Records 158,691 -> 158,745. No page errors.

## Still unopened in that folder

`outputs/` with its 403+ paper subfolders, the four `WheatBase_Collection_Part*` files,
`Codex_Extracted_Major_Genes/`, `Book2.xlsx`, `Atlas_Complete_Wheat_Papers_Summary_v4.xlsx`, and the
`Collection index.csv` / `File sources.csv` indexes. `WheatBase_25_Studies_Trait_Reextraction.xlsx` is a
worklist rather than data: it tracks 25 studies by rows-without-trait, most still marked "To do".
