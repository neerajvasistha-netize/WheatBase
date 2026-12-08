# ---------------------------------------------------------------------------
# Download the remaining (mostly paywalled) WheatBase papers with RGU access
#
# IMPORTANT: run this ON THE RGU CAMPUS NETWORK (or RGU VPN). Publishers give
# subscribed PDFs by network address; the email ID alone does not unlock them.
#
# Optional but recommended (free, register with your RGU email):
#   Elsevier API key : https://dev.elsevier.com  -> "I want an API key"
#   Wiley TDM token  : https://onlinelibrary.wiley.com/library-info/resources/text-and-datamining
# Paste them below. Without them the script still tries the normal PDF links.
#
# The script goes slowly on purpose (one paper every ~20 s). Fast bulk
# downloading can make a publisher block the whole RGU network.
#
# Input : _still_without_pdf_DOIs.txt (one DOI per line) in BASE_DIR
# Output: PDFs named by DOI, and download_log_remaining.csv, in BASE_DIR
# Stop and re-run any time; finished papers are skipped.
#
#   install.packages(c("httr", "jsonlite"))     # once
#   source("/Users/neerajvasistha/Downloads/WheatBase_PDFs_other_traits/download_remaining_paywalled.R")
# ---------------------------------------------------------------------------

library(httr)
library(jsonlite)

BASE_DIR      <- "/Users/neerajvasistha/Downloads/WheatBase_PDFs_other_traits"
EMAIL         <- "neeraj.vasistha@rgu.ac.in"   # for Unpaywall only
ELSEVIER_KEY  <- ""                            # paste your Elsevier API key here (optional)
WILEY_TOKEN   <- ""                            # paste your Wiley TDM token here (optional)
PAUSE         <- 20                            # seconds between papers
MAX_PER_PUB   <- 150                           # stop a publisher after this many per run (be gentle)

LIST_FILE <- file.path(BASE_DIR, "_still_without_pdf_DOIs.txt")
LOG_FILE  <- file.path(BASE_DIR, "download_log_remaining.csv")
UA <- user_agent("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36")

dois <- unique(trimws(readLines(LIST_FILE, warn = FALSE)))
dois <- dois[grepl("^10\\.", dois)]

is_pdf <- function(raw) length(raw) > 1000 && rawToChar(raw[1:4]) == "%PDF"

get_pdf <- function(url, dest, headers = character(0)) {
  r <- tryCatch(GET(url, UA, timeout(90), config(followlocation = TRUE),
                    add_headers(.headers = c(Accept = "application/pdf,*/*", headers))),
                error = function(e) NULL)
  if (is.null(r) || status_code(r) != 200) return(FALSE)
  raw <- content(r, "raw")
  if (!is_pdf(raw)) return(FALSE)
  writeBin(raw, dest); TRUE
}

publisher <- function(d) {
  p <- sub("/.*$", "", d)
  switch(p,
    "10.1016" = "Elsevier", "10.1007" = "Springer", "10.1023" = "Springer", "10.1556" = "Springer",
    "10.1038" = "Nature", "10.1186" = "Springer",
    "10.1002" = "Wiley", "10.1111" = "Wiley", "10.1046" = "Wiley", "10.2135" = "Wiley",
    "10.1071" = "CSIRO", "10.1139" = "CSP", "10.1093" = "Oxford", "10.1104" = "Oxford",
    "10.1073" = "PNAS", "10.1126" = "Science", "10.1080" = "TandF", "10.1534" = "Genetics",
    "10.3724" = "ActaAgronSin", "other")
}

candidate_urls <- function(d, pub) {
  e <- URLencode(d, reserved = TRUE)
  u <- switch(pub,
    "Elsevier" = c(if (ELSEVIER_KEY != "") sprintf("https://api.elsevier.com/content/article/doi/%s?httpAccept=application/pdf&apiKey=%s", e, ELSEVIER_KEY),
                   sprintf("https://www.sciencedirect.com/science/article/pii/%s/pdfft", d)),
    "Springer" = sprintf("https://link.springer.com/content/pdf/%s.pdf", d),
    "Nature"   = c(sprintf("https://www.nature.com/articles/%s.pdf", sub("^10\\.1038/", "", d)),
                   sprintf("https://link.springer.com/content/pdf/%s.pdf", d)),
    "Wiley"    = c(if (WILEY_TOKEN != "") sprintf("https://api.wiley.com/onlinelibrary/tdm/v1/articles/%s", e),
                   sprintf("https://onlinelibrary.wiley.com/doi/pdfdirect/%s", d),
                   sprintf("https://acsess.onlinelibrary.wiley.com/doi/pdfdirect/%s", d)),
    "CSIRO"    = sprintf("https://www.publish.csiro.au/cp/pdf/%s", sub("^10\\.1071/", "", d)),
    "CSP"      = sprintf("https://cdnsciencepub.com/doi/pdf/%s", d),
    "Oxford"   = sprintf("https://academic.oup.com/doi/pdf/%s", d),
    "PNAS"     = sprintf("https://www.pnas.org/doi/pdf/%s", d),
    "Science"  = sprintf("https://www.science.org/doi/pdf/%s", d),
    "TandF"    = sprintf("https://www.tandfonline.com/doi/pdf/%s", d),
    "Genetics" = sprintf("https://academic.oup.com/doi/pdf/%s", d),
    character(0))
  # free legal copies (Unpaywall) as a fallback for every publisher
  r <- tryCatch(GET(sprintf("https://api.unpaywall.org/v2/%s?email=%s", e, EMAIL), timeout(30)), error = function(x) NULL)
  if (!is.null(r) && status_code(r) == 200) {
    j <- fromJSON(content(r, "text", encoding = "UTF-8"), simplifyVector = FALSE)
    for (l in j$oa_locations) u <- c(u, l$url_for_pdf, l$url)
  }
  unique(c(u[!is.na(u) & u != ""], sprintf("https://doi.org/%s", d)))
}

log <- if (file.exists(LOG_FILE)) read.csv(LOG_FILE, stringsAsFactors = FALSE) else
  data.frame(DOI = character(), publisher = character(), status = character(), file = character(), stringsAsFactors = FALSE)
count <- table(character(0))

for (k in seq_along(dois)) {
  d <- dois[k]; pub <- publisher(d)
  dest <- file.path(BASE_DIR, paste0(gsub("[^A-Za-z0-9.]+", "_", d), ".pdf"))
  if (file.exists(dest) || d %in% log$DOI[log$status == "downloaded"]) next
  if (!is.na(count[pub]) && count[pub] >= MAX_PER_PUB) next
  hdr <- if (pub == "Wiley" && WILEY_TOKEN != "") c("Wiley-TDM-Client-Token" = WILEY_TOKEN) else character(0)
  ok <- FALSE
  for (u in candidate_urls(d, pub)) if (get_pdf(u, dest, if (grepl("api.wiley.com", u)) hdr else character(0))) { ok <- TRUE; break }
  count[pub] <- ifelse(is.na(count[pub]), 1, count[pub] + 1)
  log <- rbind(log, data.frame(DOI = d, publisher = pub, status = ifelse(ok, "downloaded", "not found"),
                               file = ifelse(ok, basename(dest), "")))
  write.csv(log, LOG_FILE, row.names = FALSE)
  cat(sprintf("[%d/%d] %-10s %-11s %s\n", k, length(dois), pub, ifelse(ok, "downloaded", "not found"), d))
  Sys.sleep(PAUSE)
}

cat("\nDownloaded:", sum(log$status == "downloaded"), " Not found:", sum(log$status == "not found"), "\n")
print(table(log$publisher, log$status))
