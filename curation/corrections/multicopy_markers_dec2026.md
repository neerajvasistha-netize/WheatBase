# Markers with several positions on the same chromosome (10 Dec 2026)

Owner's request: check loci placed from a marker that occurs at more than one place.
Audit of all positioned records placed from the atlas marker table or by in silico PCR (16,132): the marker of 12 record copies (10 loci) has two copies more than 10 Mb apart on the record's own chromosome, and the position used sits on one of them. Positions were not changed (the source gives no basis to choose); every copy is listed in the note and grades A/B were lowered to C. List: multicopy_markers_dec2026.tsv. Script: multicopy_markers_dec2026.py. Live database records S44-047 and S101-001 updated in the database and in web/seed_live.json.
Copies 1-10 Mb apart (e.g. Xgwm210 1.3/3.4 Mb, Xgwm371 446.0/447.2 Mb) do not change the placement and were left as they are. Markers that also map to other chromosomes were placed on the chromosome the source states, so they need no change. In silico PCR products with two copies (Xu et al. 2022: 6D116-9, 7D104) were already noted in their records.

## Resolved with flanking markers (owner, 10 Dec 2026; multicopy_resolve_dec2026.py)
- K0238 tsn2 (3BL): Xwmc366.2 taken at 312.86 Mb (3BL side), interval Xgwm285 273.05 - 312.86 Mb.
- PM-0001 (Xwmc366-Xgwm77): Xwmc366 at 230.03 Mb, next to Xgwm77 214.82 Mb (unchanged position).
- K0370 QSb.bhu-5BL (Xgwm67-Xgwm371): Xgwm67 at 315.53 Mb, nearer to Xgwm371 446-447 Mb (unchanged).
- K0409 QLr.fcu-3AL: Xgwm666 3AL copy 723.89 Mb, as the source states 3AL (unchanged).
- S101-001 (Xwmc386-Xgwm67, 5BS): Xgwm67 at 304.45 Mb, the copy nearer to Xwmc386 163.08 Mb; interval end moved from 315.53 to 304.45 Mb (live database updated).
Grades restored for these. Still unresolved (no placed flanking marker): K0445 (Xbarc89 gives no in silico PCR product on 5B), SH-1567 (Xwmc640 no position or primers), S44-047 (wPt1688 maps to 4A only), SH-1572 Psp3027 and AB-09618 gwm67 (single marker); their caution notes and grade C stay.

## Tour text (10 Dec 2026)
The first tour step said the atlas is 'on IWGSC RefSeq version 2.1', heard as the atlas version. Now: 'Welcome to WheatBase version 1 ... Positions are shown on ... IWGSC RefSeq v2.1, and can be switched to RefSeq v1.0 or to 13 other wheat cultivar genomes.'

## Remaining unplaced records (10 Dec 2026, owner asked for in silico PCR of all unplaced markers)
Of 15,030 unplaced records: 10,721 name no marker (nothing to amplify); 2,535 name array SNPs (IWB/AX/BS...) not in the marker
table, which need SNP flanking sequences, not primers; about 485 name SSRs, but public primer sequences exist for only 63 of these
markers (BARC, GWM, WMC lists already run on the target chromosomes in Nov 2026); GrainGenes (CFA, CFD, GDM and later WMC/GWM
primers) cannot be reached from the session. 1,712 records list markers that map only to other chromosomes (chromosome conflict,
kept unplaced by the atlas rule).
Placed now (place_from_marker_table_dec2026.py): 39 records whose markers gained a position on the record's own chromosome since
import (grade C); 27 left unplaced (5 earlier decisions kept, 4 wrong arm, 13 markers more than 30 Mb apart, 5 only a multi-copy marker).

## Grain protein and micronutrients as separate traits (10 Dec 2026)
Owner: micronutrients and grain protein are different traits. New DIS traits 'Grain protein content' and 'Grain micronutrients' (Quality group). Records of 'Grain quality' whose reported trait(s) are all grain protein (GPC, grain protein content/deviation, crude or soluble protein) or all grain micronutrients (Fe, Zn, Mn, Cu, Se, Mo, B, Ni) were moved (224 and 1,559 record copies; 224 and 1,454 records in the atlas); records reporting both or together with other quality traits stay in Grain quality; root/shoot/leaf element concentrations untouched. Papers-list category 'Grain micronutrients (Zn, Fe, Se)' renamed 'Grain micronutrients'. Script: split_grain_quality_dec2026.py.

## Grain micronutrient subclasses (10 Dec 2026)
One trait per element under a new trait-menu group 'Grain micronutrients' (group Micronutrient): Grain iron (Fe) 693 (includes GFeC, GFe, Fe), Grain zinc (Zn) 654 (GZnC, GZn, GrZnc, Zn), Grain nickel (Ni) 42, Grain manganese (Mn) 39, Grain copper (Cu) 24, Grain micronutrients (several elements) 2; Se, Mo and B defined but no records yet (shown when records exist). Script: micronutrient_subclasses_dec2026.py.
