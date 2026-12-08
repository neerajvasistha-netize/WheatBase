#!/usr/bin/env python3
"""Download the remaining WheatBase papers from Terminal (no extra installs).

Run ON THE RGU CAMPUS NETWORK or RGU VPN (publishers give subscribed PDFs by network):
    python3 ~/Downloads/WheatBase_PDFs_other_traits/download_remaining.py

Optional free keys (register with your RGU email) - paste below:
    Elsevier API key : https://dev.elsevier.com
    Wiley TDM token  : https://onlinelibrary.wiley.com/library-info/resources/text-and-datamining

Reads _still_without_pdf_DOIs.txt, saves PDFs (named by DOI) and download_log_remaining.csv
in the same folder. Goes slowly on purpose (about one paper every 20 s). Ctrl+C to stop;
run again to continue (finished papers are skipped).
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request

BASE_DIR     = os.path.expanduser("~/Downloads/WheatBase_PDFs_other_traits")
EMAIL        = "neeraj.vasistha@rgu.ac.in"   # Unpaywall only
ELSEVIER_KEY = ""                            # optional
WILEY_TOKEN  = ""                            # optional
PAUSE        = 20                            # seconds between papers
MAX_PER_PUB  = 150                           # per run, per publisher

LIST = os.path.join(BASE_DIR, "_still_without_pdf_DOIs.txt")
LOG  = os.path.join(BASE_DIR, "download_log_remaining.csv")
UA   = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"

PUB = {"10.1016": "Elsevier", "10.1007": "Springer", "10.1023": "Springer", "10.1556": "Springer", "10.1186": "Springer",
       "10.1038": "Nature", "10.1002": "Wiley", "10.1111": "Wiley", "10.1046": "Wiley", "10.2135": "Wiley",
       "10.1071": "CSIRO", "10.1139": "CSP", "10.1093": "Oxford", "10.1104": "Oxford", "10.1534": "Oxford",
       "10.1073": "PNAS", "10.1126": "Science", "10.1080": "TandF", "10.3724": "ActaAgronSin"}

def fetch(url, headers=None, timeout=90):
    h = {"User-Agent": UA, "Accept": "application/pdf,*/*"}
    h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
            return r.status, r.read()
    except Exception:
        return None, b""

def urls_for(d, pub):
    e = urllib.parse.quote(d, safe="")
    u = {
        "Elsevier": ([f"https://api.elsevier.com/content/article/doi/{e}?httpAccept=application/pdf&apiKey={ELSEVIER_KEY}"] if ELSEVIER_KEY else [])
                    + [f"https://www.sciencedirect.com/science/article/pii/{d}/pdfft"],
        "Springer": [f"https://link.springer.com/content/pdf/{d}.pdf"],
        "Nature":   [f"https://www.nature.com/articles/{d.split('/', 1)[1]}.pdf", f"https://link.springer.com/content/pdf/{d}.pdf"],
        "Wiley":    ([f"https://api.wiley.com/onlinelibrary/tdm/v1/articles/{e}"] if WILEY_TOKEN else [])
                    + [f"https://onlinelibrary.wiley.com/doi/pdfdirect/{d}", f"https://acsess.onlinelibrary.wiley.com/doi/pdfdirect/{d}"],
        "CSIRO":    [f"https://www.publish.csiro.au/cp/pdf/{d.split('/', 1)[1]}"],
        "CSP":      [f"https://cdnsciencepub.com/doi/pdf/{d}"],
        "Oxford":   [f"https://academic.oup.com/doi/pdf/{d}"],
        "PNAS":     [f"https://www.pnas.org/doi/pdf/{d}"],
        "Science":  [f"https://www.science.org/doi/pdf/{d}"],
        "TandF":    [f"https://www.tandfonline.com/doi/pdf/{d}"],
    }.get(pub, [])
    st, body = fetch(f"https://api.unpaywall.org/v2/{e}?email={EMAIL}", {"Accept": "application/json"}, 30)
    if st == 200:
        try:
            for l in json.loads(body).get("oa_locations") or []:
                u += [x for x in (l.get("url_for_pdf"), l.get("url")) if x]
        except Exception:
            pass
    u.append(f"https://doi.org/{d}")
    return list(dict.fromkeys(u))

def main():
    dois = [l.strip() for l in open(LIST) if l.strip().startswith("10.")]
    done = set()
    if os.path.exists(LOG):
        done = {r["DOI"] for r in csv.DictReader(open(LOG)) if r["status"] == "downloaded"}
    new_log = not os.path.exists(LOG)
    logf = open(LOG, "a", newline=""); w = csv.writer(logf)
    if new_log: w.writerow(["DOI", "publisher", "status", "file"])
    count = {}; got = miss = 0
    for k, d in enumerate(dois, 1):
        pub = PUB.get(d.split("/")[0], "other")
        dest = os.path.join(BASE_DIR, re.sub(r"[^A-Za-z0-9.]+", "_", d) + ".pdf")
        if d in done or os.path.exists(dest) or count.get(pub, 0) >= MAX_PER_PUB: continue
        ok = False
        for u in urls_for(d, pub):
            hdr = {"Wiley-TDM-Client-Token": WILEY_TOKEN} if "api.wiley.com" in u else {}
            st, body = fetch(u, hdr)
            if st == 200 and len(body) > 1000 and body[:4] == b"%PDF":
                open(dest, "wb").write(body); ok = True; break
        count[pub] = count.get(pub, 0) + 1
        w.writerow([d, pub, "downloaded" if ok else "not found", os.path.basename(dest) if ok else ""]); logf.flush()
        got += ok; miss += (not ok)
        print(f"[{k}/{len(dois)}] {pub:<12} {'downloaded' if ok else 'not found':<11} {d}", flush=True)
        time.sleep(PAUSE)
    print(f"\nThis run: {got} downloaded, {miss} not found. Log: {LOG}")

if __name__ == "__main__":
    try: main()
    except KeyboardInterrupt: print("\nStopped. Run again to continue.")
