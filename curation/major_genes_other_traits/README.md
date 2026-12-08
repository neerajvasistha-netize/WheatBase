# Major (cloned) genes for abiotic stress and other traits (8 Dec 2026)

`web/seed_mg01.json`: 19 cloned genes (cls CG, ids MG-0001 to MG-0019) so the Major genes explorer covers traits other than
disease: Rht-B1, Rht-D1 (plant height); Ppd-A1, Ppd-D1, Vrn-A1, Vrn-B1, Vrn-D1, Vrn-B3, FT-A1 (phenology); Q (spike);
Pina-D1, Pinb-D1, Wx-A1, Wx-B1, Wx-D1 (grain quality); TaGW2-6A (grain weight); TaHKT1;5-D/Kna1 (salinity);
TaALMT1 (aluminium); TaMFT-3A (pre-harvest sprouting).
Positions: gene model coordinates from the Ensembl REST API (IWGSC RefSeq v1.0, v1.1 annotation); RefSeq v2.1 from the gene
position cache (curation/liftover_tools); cultivar positions by relift.py. Each gene ID was checked against Ensembl: the
gene's display name (Rht-B1, Rht-D1, Vrn-A1, Vrn-B1, vrn-B3, Q, Pina, Pinb, Wx-1, GbssI, waxy, TaGW-A2, HKT8, TaMFT, ALMT1)
or its protein/GO cross-references (Ppd-A1 and Ppd-D1: pseudo-response regulator, photoperiodic flowering; FT-A1: FT/RFT1
flowering; Vrn-D1: TaMADS#11). Citation DOIs checked against Crossref (none retracted).
Left out because the gene ID could not be confirmed: TaMKK3-A position.

Added 8 Dec 2026 (MG-0020 to MG-0028), after a web/database search:
- Glu-A1, Glu-B1, Glu-D1 (grain quality): HMW-GS gene models TraesCS1A02G317311; TraesCS1B02G329711 + TraesCS1B02G329793;
  TraesCS1D02G317211 + TraesCS1D02G317301, as listed by Zhao et al. 2023 (Foods 12:361); positions from Ensembl (v1.0).
  Cited to Payne 1987.
- Tamyb10-B1 TraesCS3B02G515900 (Ensembl name Tamyb10-B1) and Tamyb10-D1 TraesCS3D02G468400 (Afonnikova et al. 2024),
  Ensembl v1.0 positions; Tamyb10-A1 is low-confidence in v1.1 (TraesCS3A02G631500LC), so NCBI LOC123059287 on v2.1 is used.
  Cited to Himi et al. 2011.
- Ppd-B1 (unplaced TraesCSU02G196100 in v1.0): NCBI LOC123043495 (alias Ppd-B1) on v2.1, 2B:63.37 Mb; further CNV copies
  LOC123043496/7. Cited to Diaz et al. 2012.
- TaMATE1B: NCBI LOC101290670 (aliases MATE1, MATE1B), 4B:505.31 Mb on v2.1. Cited to Tovkach et al. 2013.
- NAM-B1 (low-confidence TraesCS6B02G207500LC): NCBI LOC123136203, 6B:140.48 Mb on v2.1. Cited to Uauy et al. 2006.
v2.1-based records get their v1.0 and cultivar positions from relift.py.
