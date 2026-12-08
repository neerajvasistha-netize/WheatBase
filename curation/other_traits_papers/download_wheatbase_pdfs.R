# ---------------------------------------------------------------------------
# Download PDFs for the WheatBase "not yet downloaded" paper list
#
# Order tried for each paper:
#   1. PubMed Central (free)              - PMC open-data store, then Europe PMC
#   2. Unpaywall (free, legal OA copies)  - needs your email
#   3. Publisher PDF link                 - works for paywalled papers only when
#                                           you are on the RGU campus network/VPN
#                                           (institutional access is by IP address)
#
# Before running:
#   install.packages(c("httr", "jsonlite", "readxl"))
#   The list WheatBase_papers_not_yet_downloaded.xlsx must be in BASE_DIR (below).
#   Run with: source("/Users/neerajvasistha/Downloads/WheatBase_PDFs_other_traits/download_wheatbase_pdfs.R")
#
# The script can be stopped and run again: PDFs already saved are skipped.
# Results are written to download_log.csv (one row per paper).
# ---------------------------------------------------------------------------

library(httr)
library(jsonlite)
library(readxl)

EMAIL     <- "neeraj.vasistha@rgu.ac.in"           # used only for the Unpaywall API
BASE_DIR  <- "/Users/neerajvasistha/Downloads/WheatBase_PDFs_other_traits"
LIST_FILE <- file.path(BASE_DIR, "WheatBase_papers_not_yet_downloaded.xlsx")
SHEET     <- "Not yet downloaded"
OUT_DIR   <- BASE_DIR                                 # PDFs are saved straight into this folder
LOG_FILE  <- file.path(OUT_DIR, "download_log.csv")
PAUSE     <- 2      # seconds between papers, to avoid being blocked by publishers

UA <- user_agent("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36")
dir.create(OUT_DIR, showWarnings = FALSE)

papers <- read_excel(LIST_FILE, sheet = SHEET)
names(papers) <- make.names(names(papers))            # "Free full text (PMC)" -> Free.full.text..PMC.
pmc_col <- grep("PMC", names(papers), value = TRUE)[1]

# ---- helpers ---------------------------------------------------------------

safe_name <- function(i, authors, year, title) {
  first <- sub("[ ,].*$", "", ifelse(is.na(authors), "Unknown", authors))
  t <- gsub("[^A-Za-z0-9]+", "_", substr(ifelse(is.na(title), "", title), 1, 60))
  sprintf("%04d_%s_%s_%s.pdf", i, gsub("[^A-Za-z]", "", first), ifelse(is.na(year), "", year), t)
}

is_pdf <- function(raw) length(raw) > 1000 && rawToChar(raw[1:4]) == "%PDF"

# download url -> file; returns TRUE only if a real PDF arrived
try_get <- function(url, dest) {
  if (is.null(url) || is.na(url) || url == "") return(FALSE)
  r <- tryCatch(GET(url, UA, timeout(60), config(followlocation = TRUE),
                    add_headers(Accept = "application/pdf,*/*")),
                error = function(e) NULL)
  if (is.null(r) || status_code(r) != 200) return(FALSE)
  raw <- content(r, "raw")
  if (!is_pdf(raw)) return(FALSE)
  writeBin(raw, dest)
  TRUE
}

# PMC article -> https link of its PDF in the PMC open-data store (newest version first)
pmc_pdf_url <- function(pmc) {
  for (v in 3:1) {
    r <- tryCatch(GET(sprintf("https://pmc-oa-opendata.s3.amazonaws.com/metadata/%s.%d.json", pmc, v), timeout(30)),
                  error = function(e) NULL)
    if (!is.null(r) && status_code(r) == 200) {
      j <- fromJSON(content(r, "text", encoding = "UTF-8"))
      if (!is.null(j$pdf_url) && !is.na(j$pdf_url))
        return(sub("\\?.*$", "", sub("^s3://pmc-oa-opendata/", "https://pmc-oa-opendata.s3.amazonaws.com/", j$pdf_url)))
    }
  }
  NA
}

unpaywall_urls <- function(doi) {
  u <- sprintf("https://api.unpaywall.org/v2/%s?email=%s", URLencode(doi, reserved = TRUE), EMAIL)
  r <- tryCatch(GET(u, timeout(30)), error = function(e) NULL)
  if (is.null(r) || status_code(r) != 200) return(character(0))
  j <- fromJSON(content(r, "text", encoding = "UTF-8"), simplifyVector = FALSE)
  locs <- j$oa_locations
  if (length(locs) == 0) return(character(0))
  urls <- unlist(lapply(locs, function(l) c(l$url_for_pdf, l$url)))
  unique(urls[!is.na(urls) & urls != ""])
}

# publisher PDF links (paywalled ones need RGU campus network / VPN)
publisher_urls <- function(doi) {
  d <- tolower(doi)
  c(
    if (grepl("^10\\.1007/|^10\\.1186/|^10\\.1038/", d)) sprintf("https://link.springer.com/content/pdf/%s.pdf", doi),
    if (grepl("^10\\.1038/", d)) sprintf("https://www.nature.com/articles/%s.pdf", sub("^10\\.1038/", "", doi)),
    if (grepl("^10\\.1002/|^10\\.1111/", d)) c(sprintf("https://onlinelibrary.wiley.com/doi/pdfdirect/%s", doi),
                                                sprintf("https://onlinelibrary.wiley.com/doi/pdf/%s", doi)),
    if (grepl("^10\\.1016/", d)) sprintf("https://www.sciencedirect.com/science/article/pii/%s/pdfft", doi),  # often needs browser
    if (grepl("^10\\.3389/", d)) sprintf("https://www.frontiersin.org/articles/%s/pdf", doi),
    if (grepl("^10\\.1371/", d)) sprintf("https://journals.plos.org/plosone/article/file?id=%s&type=printable", doi),
    if (grepl("^10\\.1093/", d)) sprintf("https://academic.oup.com/doi/pdf/%s", doi),
    if (grepl("^10\\.1071/", d)) sprintf("https://www.publish.csiro.au/cp/pdf/%s", sub("^10\\.1071/", "", doi)),
    if (grepl("^10\\.1139/", d)) sprintf("https://cdnsciencepub.com/doi/pdf/%s", doi),
    if (grepl("^10\\.2135/", d)) sprintf("https://acsess.onlinelibrary.wiley.com/doi/pdfdirect/%s", doi),
    if (grepl("^10\\.1094/", d)) sprintf("https://apsjournals.apsnet.org/doi/pdf/%s", doi),
    sprintf("https://doi.org/%s", doi)                                       # last resort
  )
}

# ---- main loop -------------------------------------------------------------

log <- if (file.exists(LOG_FILE)) read.csv(LOG_FILE, stringsAsFactors = FALSE) else
  data.frame(No = integer(), DOI = character(), file = character(), status = character(),
             source = character(), stringsAsFactors = FALSE)

for (k in seq_len(nrow(papers))) {
  p    <- papers[k, ]
  doi  <- trimws(as.character(p$DOI)); if (is.na(doi) || doi == "NA") doi <- ""
  pmc  <- if (!is.na(pmc_col)) trimws(as.character(p[[pmc_col]])) else NA
  dest <- file.path(OUT_DIR, safe_name(p$No., p$Authors, p$Year, p$Title))

  if (file.exists(dest)) next                                   # already done
  if (doi != "" && doi %in% log$DOI[log$status == "downloaded"]) next

  src <- NA
  # 1. PubMed Central (PMC open-data store on AWS, then Europe PMC)
  if (!is.na(pmc) && grepl("^PMC", pmc)) {
    u <- pmc_pdf_url(pmc)
    if (!is.na(u) && try_get(u, dest)) src <- "PMC"
    else if (try_get(sprintf("https://europepmc.org/articles/%s?pdf=render", pmc), dest)) src <- "PMC"
  }
  # 2. Unpaywall
  if (is.na(src) && !is.na(doi) && doi != "") {
    for (u in unpaywall_urls(doi)) if (try_get(u, dest)) { src <- "Unpaywall"; break }
  }
  # 3. Publisher (institutional access by IP)
  if (is.na(src) && !is.na(doi) && doi != "") {
    for (u in publisher_urls(doi)) if (try_get(u, dest)) { src <- "Publisher"; break }
  }

  status <- ifelse(is.na(src), "not found", "downloaded")
  log <- rbind(log, data.frame(No = p$No., DOI = doi, file = ifelse(is.na(src), "", basename(dest)),
                               status = status, source = ifelse(is.na(src), "", src)))
  write.csv(log, LOG_FILE, row.names = FALSE)
  cat(sprintf("[%d/%d] %s  %s  %s\n", k, nrow(papers), status, ifelse(is.na(src), "", src), doi))
  Sys.sleep(PAUSE)
}

cat("\nDone:", sum(log$status == "downloaded"), "downloaded,",
    sum(log$status == "not found"), "not found. See", LOG_FILE, "\n")

# Papers still "not found" in download_log.csv are paywalled at publishers that
# block scripts (Elsevier ScienceDirect in particular). Open those DOIs in a
# browser while on the RGU network, or request them through the RGU library.
