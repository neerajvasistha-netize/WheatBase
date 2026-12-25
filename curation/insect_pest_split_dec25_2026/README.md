# Insect and pest split (25 Dec 2026)

Request: "Wheat Insect and pest two different thing please split in trait section".

The generic class **Wheat insect pests** mixed insects (aphids, Hessian fly, midge, sawfly, Sunn pest) with
nematodes (root lesion, cereal cyst). It is retired. Every record, paper entry and expression study now sits under
the organism the source paper studied. `apply_split.py` makes the change (idempotent); the trait menu keeps its two
biotic groups, "Diseases caused by nematodes" and "Insect pests", each with one class per organism.

Tools: Python 3.13.18, Playwright for Python 1.63.0 with Chromium 158.0.8127.88 (page dump and checks); PubMed (NCBI)
and publisher pages for paper metadata; `pdftotext` (poppler) on the owner's Mac for the tables.

## Assignment by source paper (547 seed entries = 520 unique records; the mk seed files repeat some ids)

| Source id | Paper | Class |
|---|---|---|
| EX_10_1007_S00122_026_05377_5 | Yang 2026 TAG, English grain aphid tolerance GWAS | English grain aphid |
| EX_10_3390_AGRONOMY14030637 | Zhang 2024 Agronomy, English grain aphid RIL QTL | English grain aphid |
| EX_10_1007_S00122_011_1704_7 | Liu 2011 TAG, English grain aphid gene in durum C273 | English grain aphid |
| EX_10_1038_S41598_021_80996_0 | Kumar 2021 Sci Rep, P. thornei GWAS | Root lesion nematode |
| EX_10_1007_S00122_019_03495_X | Rahman 2019 TAG, P. thornei 6D and 2B | Root lesion nematode |
| EX_10_1046_J_1439_0523_2000_00451_X | **Schmidt 2005 AJAR 56:1059, P. thornei, Middle-Eastern landraces** (see below) | Root lesion nematode |
| EX_10_1007_S001220050451 | locus names QRlnn/QRlnt (P. neglectus / P. thornei); citation in the workbook is Bryan 1997 (microsatellite paper), a mismatch left as found | Root lesion nematode |
| EX_10_1007_S11032_012_9790_Z | Mulki 2012 Mol Breed: ids EXB064380-064390 (Table 1a) | Cereal cyst nematode |
| | ids EXB064391-064402 (Table 1b, P. neglectus) | Root lesion nematode |
| EX_10_1007_S11032_013_9924_Y | Joukhadar 2013 Mol Breed, five pests: EXB019093-099 | Sunn pest |
| | EXB019100-101 | Russian wheat aphid |
| | EXB019102-106 | Wheat stem sawfly |
| | EXB019107-109 | Hessian fly |
| Hao 2013, Ando 2018 (QHf loci), Bagwell 2023, Xu 2025, Anderson 2025, Niu 2020 (h4), Winn 2021, Bassi 2019, Kong 2007 (H16/H17) | Hessian fly papers | Hessian fly |
| EX_10_1007_S00122_019_03419_9 | Hao 2019, Sitodiplosis mosellana BSR-seq | Wheat blossom midge |
| Singh 2010, Al-Ateeq 2021, Pariyar 2016 | cereal cyst nematode (Heterodera avenae, H. filipjevi) | Cereal cyst nematode |
| Stanková 2015, Valdez 2012, Šimková 2011 | Russian wheat aphid | Russian wheat aphid |
| EX_10_2135_CROPSCI2014_12_0852 | Varella 2015, stem solidness and stem sawfly | Wheat stem sawfly |

Duplicate classes folded into the class naming the same trait: "Hessian fly resistance" into "Hessian fly" (2 records),
"Cereal cyst nematode resistance" into "Cereal cyst nematode" (1 record).

Expression studies (`expr_degs.json`): E039 maize weevil, E109 and E116 greenbug (Schizaphis graminum; E109 also
compares Sitobion avenae), E154 cereal leaf beetle. New classes (section Insect): Russian wheat aphid, Greenbug,
Sunn pest, Cereal leaf beetle, Maize weevil. The plant-part rule for the Home wheat plant knows them (leaf for Russian
wheat aphid, greenbug and cereal leaf beetle; spike for Sunn pest and maize weevil).

Record text: the note now reads "... for <class> resistance"; the evidence line keeps the original label and adds the
organism: "trait as reported: Insect/pest resistance; organism taken from the paper (Dec 2026): <class>".

## Corrections found on the way

- The 22 records filed under DOI 10.1046/j.1439-0523.2000.00451.x are Schmidt et al. 2005 (Aust J Agric Res 56:1059-1068,
  https://doi.org/10.1071/AR05016): every P value, %Var and marker matches Tables 1 and 2 of that paper (PDF on the
  owner's Mac, "Additional studies/1308"). Source entry, paper entry and record notes now cite Schmidt et al. 2005.
- Marker names stored as a bare chromosome were restored from the table row with the same P value: EXB077682 = gdm6.1,
  EXB077698 = gdm43, EXB077701 = gdm132. Variance explained: EXB077690 (gwm154) 0.76476 was a P value, now 16.0;
  EXB077698 now 5.0.
- Not changed, for the owner to decide: EXB080871 (Šimková 2011, marker "from", LOD 10.0) is a text-mining artefact; the page
  already leaves it out, the seed row remains. EXB-records of EX_10_1007_S001220050451 cite a paper that does not
  match the locus names; the true source (probably a Zwart et al. root lesion nematode paper) needs the PDF.

## Rebuild

After `apply_split.py`: dump the records from the seed files, `python3 -I curation/fastload_dec2026/build_core.py <dump> web/fast`,
check 160,054 records and zero records in the retired classes, then publish `index.html` plus the changed `fast/` files.
