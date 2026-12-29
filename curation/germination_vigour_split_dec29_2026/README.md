# Germination and seedling vigour: split into one class per trait (29 Dec 2026)

Germination (the seed sprouting) and seedling vigour (how the emerged seedling grows) are different traits, so the atlas class
"Germination and seedling vigour" (685 records) was removed and every record was moved to a class that names one trait.

* Decisions rest only on the trait each record itself states (`trait_to_class_map.csv`, one line per source and stated trait;
  `decisions_germination_split.csv`, one line per record and class). Nothing was added that a record does not state.
* Records whose stated trait names several traits became one record per trait (ids ending `-t2`, `-t3`). 146 records were added:
  145 for the deep-sowing study SX_034 (joint multi-trait tests of seedling emergence and coleoptile length: one record for emergence,
  one for coleoptile length; PVE and p-value are those of the joint test, said in the note) and 1 for GM-00938 (shoot length + primary
  root length; the printed PVE is for shoot length only, so it is not given for the root-length record).
* 15 per-trait records were not created because the atlas already held them (plant height and lodging for the Lucas et al. 2017 loci,
  `already_held_not_created.csv`).
* New classes: Seedling emergence from deep sowing, Germination percentage under drought, Relative germination (drought to control;
  the paper defines relative values as drought divided by control times 100), Primary root length.
* Old class removed from the trait list (DIS). Fast bundles rebuilt: 160,170 records (160,024 + 146); Meta-QTL 1,030 clusters from
  12,899 loci and Meta-GWAS 1,628 regions, unchanged.
* Papers without text on the Mac (SX_034, FES3_70289, AB_Maccaferri2016, GM_Genome2026b) were decided from the record's own stated trait;
  IJMS21072372, S10142_017_0563_Y and S00299_026_04014_1 were also checked against the paper text.

Script: `split_germ.py` (dry run by default, `--apply` writes).
