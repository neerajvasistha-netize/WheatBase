-- WheatBase on Cloudflare D1
-- Derived from web/seed_*.json (the source of truth in this repo); rebuilt by cloudflare/build_d1.py.
PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS reports;
CREATE TABLE reports (
  id        TEXT PRIMARY KEY,
  name      TEXT,
  cls       TEXT,     -- QTL, MTA, QTN, DG, CG, SG, BSA, MQTL
  trait     TEXT,     -- the atlas trait (DIS name)
  chr       TEXT,
  start_mb  REAL,
  end_mb    REAL,
  peak_mb   REAL,
  ref       TEXT,     -- assembly the source reported on
  source    TEXT,     -- source key in sources
  grade     TEXT,
  marker    TEXT,
  pve       TEXT,
  stat      TEXT,
  effect    TEXT,
  donor     TEXT,
  country   TEXT,
  curation  TEXT,
  note      TEXT,
  evidence  TEXT,
  v21_chr   TEXT, v21_start REAL, v21_end REAL, v21_peak REAL, v21_flag TEXT,
  v1_chr    TEXT, v1_start  REAL, v1_end  REAL, v1_peak  REAL, v1_flag  TEXT,
  asm       TEXT      -- JSON: every assembly entry, the 13 cultivars included
);
CREATE INDEX reports_trait   ON reports(trait);
CREATE INDEX reports_chr_pos ON reports(v21_chr, v21_peak);
CREATE INDEX reports_source  ON reports(source);
CREATE INDEX reports_cls     ON reports(cls);
CREATE INDEX reports_name    ON reports(name);
CREATE INDEX reports_marker  ON reports(marker);

DROP TABLE IF EXISTS sources;
CREATE TABLE sources (
  key       TEXT PRIMARY KEY,
  citation  TEXT,
  url       TEXT,
  short     TEXT,
  country   TEXT,
  donor     TEXT,
  race      TEXT
);

DROP TABLE IF EXISTS papers;
CREATE TABLE papers (
  id        TEXT PRIMARY KEY,
  trait     TEXT,
  type      TEXT,
  authors   TEXT,
  title     TEXT,
  journal   TEXT,
  link      TEXT,
  status    TEXT,
  in_atlas  INTEGER,
  notes     TEXT
);
CREATE INDEX papers_trait ON papers(trait);

-- full-text search over the record text: the website queries this instead of downloading every note
DROP TABLE IF EXISTS reports_fts;
CREATE VIRTUAL TABLE reports_fts USING fts5(
  id UNINDEXED, name, marker, trait, note, evidence, src,
  tokenize = 'porter unicode61'
);

DROP TABLE IF EXISTS meta;
CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT);
