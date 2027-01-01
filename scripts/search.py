"""Repeat the second search round (OpenAlex and Europe PMC) with the stored strings.

    python -X utf8 scripts/search.py                  hits today beside the hits of the review
    python -X utf8 scripts/search.py --fetch FOLDER   also saves the records there and lists new ones

The strings and dates are read from data/search_strings.csv. The requests carry
no name, address or key. Web of Science, Scopus and IEEE Xplore need a
subscription: paste their strings from the same file into the search page.
"""
import argparse
import csv
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAUSE = 1.4                                   # seconds between requests, as OpenAlex asks for long queries
FIELDS = "id,doi,title,publication_year,language,type,authorships,primary_location,open_access,abstract_inverted_index"


def get(url, **params):
    with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=60) as r:
        data = json.load(r)
    time.sleep(PAUSE)
    return data


def openalex(text, start, end, fetch):
    flt = f"from_publication_date:{start},to_publication_date:{end},title_and_abstract.search:{text}"
    url = "https://api.openalex.org/works"
    if not fetch:
        return get(url, filter=flt, per_page=1, select="id")["meta"]["count"], []
    rows, page = [], 1
    while True:
        j = get(url, filter=flt, per_page=200, page=page, select=FIELDS)
        rows += j["results"]
        if len(rows) >= j["meta"]["count"] or not j["results"]:
            return j["meta"]["count"], rows
        page += 1


def europepmc(text, start, end, fetch):
    j = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", format="json", resultType="core", pageSize=1000 if fetch else 1,
            query=f"TITLE_ABS:({text}) AND FIRST_PDATE:[{start} TO {end}]")
    return j["hitCount"], j["resultList"]["result"] if fetch else []


def plain(text):
    """Title reduced to letters and digits, the form used to find duplicates."""
    text = unescape(unescape(re.sub(r"<[^>]*>", "", text or "")))
    text = unicodedata.normalize("NFKD", text).lower().replace("φ", "phi").replace("ϕ", "phi")
    return re.sub(r"[^a-z0-9]+", "", text)


def bare(doi):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", (doi or "").strip().lower())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", metavar="FOLDER", help="save the records as JSON and list those the review does not hold")
    ap.add_argument("--until", metavar="DATE", help="last publication date (YYYY-MM-DD); default: the date used in the review")
    a = ap.parse_args()
    with open(ROOT / "data" / "search_strings.csv", encoding="utf-8-sig") as f:
        queries = [r for r in csv.DictReader(f) if r["Database"].startswith(("OpenAlex", "Europe PMC"))]
    with open(ROOT / "data" / "1_identification.csv", encoding="utf-8-sig") as f:
        known = list(csv.DictReader(f))
    dois, titles = {bare(r["DOI"]) for r in known} - {""}, {plain(r["Title"]) for r in known}
    out = Path(a.fetch) if a.fetch else None
    if out:
        out.mkdir(parents=True, exist_ok=True)
    services = [("OpenAlex", openalex), ("Europe PMC", europepmc)]

    def ask(service):
        """All queries of one service, one after the other."""
        name, source = service
        done = []
        for q in (q for q in queries if q["Database"].startswith(name)):
            start, end = q["Filters"].split(" to ")
            done.append((q, *source(q["Search String"], start, a.until or end, bool(out))))
        return done

    with ThreadPoolExecutor(len(services)) as pool:      # the services are independent, the pause holds within each
        answers = [x for part in pool.map(ask, services) for x in part]
    fresh = {}
    print(f"{'Query':<18}{'Review':>8}{'Today':>8}" + (f"{'New':>6}" if out else ""))
    for q, hits, rows in answers:
        line = f"{q['Database']:<18}{q['Hits']:>8}{hits:>8}"
        if out:
            tag = re.search(r"\((\w+)\)", q["Database"]).group(1)
            (out / f"{tag}.json").write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            new = {plain(r["title"]): r for r in rows if bare(r.get("doi")) not in dois and plain(r["title"]) not in titles}
            fresh |= new
            line += f"{len(new):>6}"
        print(line)
    if out:
        with open(out / "new_records.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Title", "Year", "DOI"])
            w.writerows([re.sub(r"<[^>]*>", "", r["title"] or ""), r.get("publication_year") or r.get("pubYear"), bare(r.get("doi"))] for r in fresh.values())
        print(f"{len(fresh)} records are not in data/1_identification.csv; see {out / 'new_records.csv'}")


if __name__ == "__main__":
    main()
