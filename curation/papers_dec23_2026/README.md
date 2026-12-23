# Twelve papers supplied on 23 Dec 2026

`build.py` (run `python3 -I curation/papers_dec23_2026/build.py` on a clean checkout) turns the tables transcribed in
`data_tables.py`, `sharma_rows.json`, `zh_rows.json`, `gupta_rows.json` and `zhao2019_table4.tsv` into `web/seed_sx30.json`
(255 new records), corrects/enriches existing records in `seed_dx02`, `seed_ad84`, `seed_ad98`, updates paper entries in
`seed_ab01`/`seed_ad73`, adds the source extras to `seed_fields.json` and 17 trait classes to the `DIS` list in `index.html`.
After running it, rebuild the fast bundles (see `curation/fastload_dec2026/README.md`).

| Paper | Source key | What was done | Not available in the files supplied |
|---|---|---|---|
| Abdolmalaki et al. 2026, BMC Plant Biol (cadmium GWAS, 169 Iranian accessions) | `SX_ABDOLMALAKI2026` | 42 MTAs (Tables 2-5), RefSeq v1.0; PB005 updated | 15 AFss MTAs (Fig. 9 only) |
| Sidhu et al. 2026, BMC Plant Biol (basal internodes) | `DX_WB_B35_1696` | 31 QTL (Tables 5-7) replace 21 earlier records without a trait; RefSeq v2.1; 5 left unplaced (lead marker on another chromosome or Un) | |
| Sharma et al. 2026, Plant Cell Environ (stripe rust, 5,618 accessions) | `SX_SHARMA2026YR` | 30 stable MTAs (Table 3), RefSeq v2.1 | 25 MTAs (Table S4); 4 MTAs named only in the text |
| Zhang et al. 2026, J Triticeae Crops (spike architecture) | `SX_ZHANGX2026SPIKE` | 77 stable QTL (59 spike length, 11 spikelet density, 7 spikelet number), RefSeq v2.1 | |
| Cao et al. 2026, Agriculture (drought, germination) | `SX_CAO2026DROUGHT` | 13 multi-trait SNPs -> 29 records (one per trait), RefSeq v1.0 | 132 MTAs of Table S1 |
| Lv et al. 2026, Plant Biotechnol J (metabolite/grain GWAS) | `SX_LV2026METABOLITE` | 4 loci named with a Mb interval in the text, RefSeq v1.0 | supplementary Tables S15-S24 |
| Gupta et al. 2020 supplement (durum heading date) | `DX_WB_B9_0422` | 4 records enriched, 40 added; 27 placed from the atlas marker table, 13 unplaced | |
| Zhao et al. 2019, J Agric Sci (heading/flowering QTL) | `DX_WB_B39_1892` | 25 records enriched from Table 4; 6 placed from SSR flanking markers | |
| Vasistha et al. 2026, Plant Pathol (spot blotch GWAS) | `SH_vasisthankacharyabsravat` | 10 records: mixed-model R2LR ranges and threshold notes | |
| Cai et al. 2026, Crop J (Jianzimai FHB) | `Y26_jcj202609013` | QFhb.jaas-7DS corrected (108.14-117.61 Mb, RefSeq v2.1); 2DL and 3BS added | 8 single-experiment QTL without a tabulated position |
| Pan et al. 2026, BMC Plant Biol (PmXP544) | `Y26_s12870026103458` | PmXP544 moved to RefSeq v2.1 4A 738.8-739.7 Mb (712.0-714.1 Mb on WEW_v1.0 in the note) | |
| Perumal et al. 2026, Physiol Mol Plant Pathol | `Y26_jpmpp2026103454` | not checked against the paper | |

Candidate genes named in the papers are deliberately not entered in the record notes.
