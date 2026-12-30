# Round 6 of the trait specification: Grain area and shape and Grain quality split into one-trait classes (30 Dec 2026)

Aim: the two umbrella classes "Grain area and shape" and "Grain quality" held loci whose paper names one particular trait. Each such locus now sits in a class that names that one trait, with the paper's own wording in the trait field. A locus is moved only when the paper (or the source file) states the trait; nothing was inferred or invented.

## Method

1. Grain area and shape (1,883 records): the trait is read from the trait field of the source file, from the QTL name code (QGa, QKa, QKdr, ...) checked against the trait list or table of the paper, or from the paper's table (`r6_gas.py`, one rule per source).
2. Grain quality (679 records): the papers were read one by one and each record was matched to its table row by locus name, marker or chromosome plus printed PVE (`r6_gq.py`, one decision per record). A locus the paper lists for two traits gets one record per trait.
3. `apply_r6.py` writes the decisions into the seed files: the record keeps its id and gets the first trait, further traits become `<id>-t2`; the trait wording, the evidence and a note ("Trait specified 30 Dec 2026 from the source paper ...") are added and the curation field carries the mark "trait specified from the source paper (30 Dec 2026)". Paper-list entries (PA_) follow when a paper maps to one class.
4. The fast bundles were rebuilt from the seed files (`curation/fastload_dec2026/`).

## Result

* 2,023 records now carry one named trait: 1,882 of the 1,883 Grain area and shape records and 127 of the 679 Grain quality records; 14 more came from other classes (see Corrections).
* 6 new records (`-tN`) for loci that the paper reports for two traits (Colasuonno 2017 yellow index and yellow pigment content, Wu 2024 combined AVI/ASVI locus).
* 57 classes are used, 41 of them existing ones (`trait_to_class_map_r6.csv`, `decisions_r6.csv`). Largest: Grain roundness (871 records), Crease depth (298), Grain perimeter (287), Grain area (104), Grain surface area (90), Grain area ratio (85), Grain diameter (84), Grain circumference (44), Kernel diameter ratio (17).
* 16 new one-trait classes. Grain: Grain diameter, Grain circumference, Grain area ratio, Crease depth. Quality: A-type starch granule content, Lipoxygenase activity, Mixograph curve height at 8 minutes, Mixolab starch gelatinization peak torque (C3), Water-soluble oligosaccharide content. Micronutrient: Zinc deficiency score, Seedling zinc concentration, Seedling iron concentration. Phenology: Seed electrical conductivity. Physiology: Flag leaf starch content. Agronomic: Tiller inhibition, Brittle culm.
* Records of the Grain quality class that were not quality traits were moved to the existing class of the trait the paper maps: for example aluminium tolerance (Aluminium toxicity), cadmium tolerance (Cadmium Toxicity), harvest index (Harvest index), wax W1 (Glaucousness), yellow leaf colour (Leaf colour), midge resistance Sm1 (Wheat blossom midge).
* Pages: 160,250 records (160,244 before). Meta-QTL 968 clusters from 12,918 collapsed loci and Meta-GWAS 1,628 regions, the same as before the change; no page errors; the page loaded from the bundles equals the page loaded from the seed files.

## Corrections of earlier classes

* Ren et al. 2021 (DX_WB_B35_1676): the 17 records named QKdr.sau-* are the kernel diameter ratio (KDR = KL/KW), not kernel width (11 records), kernel diameter (3) or an unnamed agronomic trait (3). They are now in Kernel diameter ratio and say so in their note.
* Feng et al. 2013 (EX_10_1016_J_CJ_2013_07_003): Qga is the content of A-type starch granules (Table 3), not grain area (3 records, and 1 record that was in Grain quality). They are now in A-type starch granule content.

## Left unchanged (553 records in 68 groups, `left_unchanged_r6.csv`, with the reason for each)

* 1 record of Grain area and shape (DX-11117): no source text on file.
* 552 records of Grain quality. Most are not trait loci: SNPs of gene lists and annotation tables (Colasuonno Table 2, Jin Table S5, Lpx genes, a 1DS candidate gene list), regions of selection or segregation distortion (Cabrera 2014 and 2015), chromosome rows of count tables, BAC contigs, and rows whose paper pools several traits. 34 records of one paper have no source text and unverified QTL codes. 64 records in 37 papers have no per-record trait in the paper or no text on file. These need an owner decision (move to another class, or keep as they are).

## Tools

Python 3.13.18; Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (headless dumps and the Meta-QTL/Meta-GWAS check); git 2.43.0; pdftotext (poppler 24.02.0) for the paper texts; the fast-bundle packer uses fflate 0.8.4 (bundled with esbuild 0.28.2).
