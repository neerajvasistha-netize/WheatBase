# Amiour et al. (2003): 3 records corrected from the paper (30 Dec 2026)

Paper: Amiour N, Merlino M, Leroy P, Branlard G (2003) Chromosome mapping and identification of amphiphilic proteins of hexaploid wheat kernels. Theor Appl Genet 108:62-72, doi 10.1007/s00122-003-1411-0 (atlas source `EX_10_1007_S00122_003_1411_0`). The PDF was supplied by the owner on 30 Dec 2026.

What the paper reports: Triton X-114 amphiphilic proteins of the 101 ITMI recombinant inbred lines (Synthetic W7984 x Opata) separated by 2D gels; spots mapped as loci (APL, LOD 5.0) and their quantities analysed as Protein Quantity Loci (PQL, Mapmaker/QTL 1.1b, major PQL at LOD >= 2.0). Table 1 lists the identified spots with the chromosome of the mapped locus and of its PQL, protein identity, pI/MW, sequence coverage (SC %), accession and species. Table 1 has no LOD or PVE per spot.

The three records were mis-extractions (a spot ID, an accession number and the word "precisely" stored as names; SC % stored as PVE and LOD; "Mineral / heavy metal trait" is not in the paper).

| Record | Before | After |
|---|---|---|
| EXB080009 | amp45, MTA, 1B, PVE 40.0, LOD 40.0, trait "Embryonic abundant protein group-3" | amp45, QTL, 1B (Table 1: MTL/PQL 1B/1B, Actin 104 and lysophospholipase isolog), no PVE or LOD printed, class Amphiphilic protein spot quantity |
| EXB080010 | Q9ZS41, QTL, 1B, marker 1B/1B, PVE 22.0, LOD 22.0, same trait | amp48 (Chalcone synthase 1, Q9ZS41, 1B/1B), QTL, 1B, no PVE or LOD printed |
| EXB080011 | "precisely", MTA, 2D, PVE 6.0, LOD 3.0, trait about spots amp261 and amp273 | "PQLs on 2D (spots not named)", QTL, 2D (text: two PQLs on 2D, spots not named; no 2D spot in Table 1), no PVE or LOD |

New class `Amphiphilic protein spot quantity` (section Quality): the quantity of one amphiphilic protein spot, as in the paper's PQL analysis; the spot is in the record name. The PA_ paper entry is moved to the same class. The earlier values are kept in each record's note.

Not done (needs the owner's decision): the other spots of Table 1 with a PQL (about 70 rows, mostly on 1A, 1B, 1D, 6A) are not in the atlas; they carry no LOD or PVE in the paper, so they would be unpositioned records without statistics. EXB080011 stands for two loci the paper does not separate and could be removed if the owner prefers.

Script: `apply_amiour.py` (dry run by default, `--apply` writes `web/seed_ex01.json`, `web/seed_ab01.json` and adds the class to `DIS` in `web/index.html`). Tools: Python 3.13.18, pdftotext 24.02.0.
