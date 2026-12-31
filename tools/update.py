#!/usr/bin/env python3
"""Fetch guideline bibliography from PubMed (NCBI E-utilities). Standard library only.

  python3 tools/update.py --years 2015-2026      full build
  python3 tools/update.py --days 35              weekly run: entries added in the last 35 days

Writes data/pubmed/<year>.jsonl, sorted by PMID. Existing rows are replaced, never dropped.
Bibliography only: no abstracts and no guideline text are stored.
Exits non-zero, and writes nothing, if any query fails or returns fewer rows than PubMed announced.
"""
import argparse, collections, datetime, http.client, json, pathlib, re, sys, time
import urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

VET = re.compile(r"(?i)\bvet\b|feline|\banim (hosp|pract)|tierarztl|poult sci")  # veterinary journals: animal doses must not turn up here

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pubmed"
API = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
BASE = "(practice guideline[pt] OR guideline[pt])"
SPECIALTIES = json.loads((ROOT / "data" / "specialties.json").read_text(encoding="utf-8"))


def call(endpoint, **params):
    params.setdefault("db", "pubmed")
    params["tool"] = "open-guidelines"
    body = urllib.parse.urlencode(params).encode()
    for attempt in range(5):
        time.sleep(1)  # three threads: stays under the 3 requests a second NCBI allows
        try:
            with urllib.request.urlopen(API + endpoint, body, timeout=120) as r:
                data = r.read()
            if endpoint.startswith("esearch"):
                res = json.loads(data, strict=False)["esearchresult"]
                if "count" not in res or res.get("ERROR"):
                    raise ValueError(str(res)[:200])
                return res
            return ET.fromstring(data)
        except (OSError, http.client.HTTPException, ValueError, KeyError, ET.ParseError) as e:
            err = e
            time.sleep(2 ** attempt * 2)
    raise SystemExit(f"PubMed request failed: {endpoint} {err}")


def ids(term):
    res = call("esearch.fcgi", retmode="json", retmax=9999, term=term)
    n = int(res["count"])
    if n != len(res["idlist"]):
        raise SystemExit(f"incomplete result ({len(res['idlist'])} of {n}) for: {term}")
    return res["idlist"]


def text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def ymd(el):
    if el is None:
        return ""
    y, m, d = el.findtext("Year"), el.findtext("Month"), el.findtext("Day")
    return f"{int(y):04d}-{int(m or 1):02d}-{int(d or 1):02d}" if y else ""


def parse_book(art):
    """NCBI Bookshelf documents: many NICE and WHO guidelines are only here."""
    d, book = art.find("BookDocument"), art.find("BookDocument/Book")
    own, whole = text(d.find("ArticleTitle")).rstrip("."), text(book.find("BookTitle")).rstrip(".")
    row = {"pmid": d.findtext("PMID"), "title": own or whole, "journal": text(book.find("Publisher/PublisherName"))}
    if own and whole and whole.lower() not in own.lower():
        row["book_title"] = whole
    for h in art.findall("PubmedBookData/History/PubMedPubDate"):
        if h.get("PubStatus") in ("entrez", "pubmed") and "added" not in row:
            row["added"] = ymd(h)
    y = book.findtext("PubDate/Year") or d.findtext("ContributionDate/Year") or row.get("added", "0")[:4]
    row["year"] = int(y)
    langs = [l.text for l in d.findall("Language")]
    if langs and langs != ["eng"]:
        row["lang"] = langs
    groups = [text(c) for c in art.iter("CollectiveName")]
    if groups:
        row["groups"] = groups[:6]
    for i in art.iter("ArticleId"):
        if i.get("IdType") == "bookaccession":
            row["nbk"] = i.text
        elif i.get("IdType") == "doi":
            row["doi"] = i.text
    return row


def parse(art):
    if art.tag == "PubmedBookArticle":
        return parse_book(art)
    if art.tag != "PubmedArticle":
        return None
    cit = art.find("MedlineCitation")
    a = cit.find("Article")
    pub = art.find("PubmedData")
    row = {"pmid": cit.findtext("PMID"), "title": text(a.find("ArticleTitle")).strip("[]").rstrip(".").rstrip("]")}
    vt = text(a.find("VernacularTitle")).rstrip(".")
    if vt:
        row["title_orig"] = vt
    row["journal"] = text(a.find("Journal/ISOAbbreviation")) or cit.findtext("MedlineJournalInfo/MedlineTA") or ""
    pd = a.find("Journal/JournalIssue/PubDate")
    y = (pd.findtext("Year") or (pd.findtext("MedlineDate") or "")[:4]) if pd is not None else ""
    for h in pub.findall("History/PubMedPubDate"):
        if h.get("PubStatus") == "entrez":
            row["added"] = ymd(h)
    row["year"] = int(y) if re.fullmatch(r"\d{4}", y or "") else int(row.get("added", "0")[:4])
    langs = [l.text for l in a.findall("Language")]
    if langs != ["eng"]:
        row["lang"] = langs
    groups = [text(c) for c in a.findall("AuthorList/Author/CollectiveName")]
    if groups:
        row["groups"] = groups[:6]
    for i in pub.findall("ArticleIdList/ArticleId"):
        if i.get("IdType") in ("doi", "pmc") and i.text:
            row[{"doi": "doi", "pmc": "pmcid"}[i.get("IdType")]] = i.text.strip()
    rel = collections.defaultdict(list)
    names = {"ErratumIn": "erratum", "RetractionIn": "retracted_by", "UpdateIn": "updated_by", "UpdateOf": "updates",
             "ExpressionOfConcernIn": "concern", "RepublishedIn": "republished_in"}
    for c in cit.findall("CommentsCorrectionsList/CommentsCorrections"):
        k = names.get(c.get("RefType"))
        if k:
            rel[k].append(c.findtext("PMID") or text(c.find("RefSource")))
    row.update(rel)
    if "Retracted Publication" in [text(t) for t in a.findall("PublicationTypeList/PublicationType")]:
        row["retracted"] = True
    return row


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--years")
    g.add_argument("--days", type=int)
    o = ap.parse_args()
    now = datetime.datetime.now(datetime.timezone.utc)
    if o.years:
        lo, hi = map(int, o.years.split("-"))
        windows = [f"{y}[dp]" for y in range(lo, hi + 1)]
    else:
        start = (now - datetime.timedelta(days=o.days)).strftime("%Y/%m/%d")
        windows = [f"{start}:{now:%Y/%m/%d}[edat]"]
    spec = collections.defaultdict(list)
    want = {}
    for w in windows:
        got = ids(f"{BASE} AND {w}")
        want.update(dict.fromkeys(got))
        if got:
            with ThreadPoolExecutor(3) as pool:
                hits = pool.map(lambda s: ids(f"{BASE} AND {w} AND ({s['query']})"), SPECIALTIES)
                for s, found in zip(SPECIALTIES, hits):
                    for p in found:
                        spec[p].append(s["id"])
        print(w, len(got), file=sys.stderr)
    include = [l.split("#")[0].strip() for l in (ROOT / "data/include.txt").read_text(encoding="utf-8").splitlines()]
    include = [p for p in include if p]
    old = {}
    for f in OUT.glob("*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            old[r["pmid"]] = r
    if not o.years:  # weekly run: only the hand-picked PMIDs that are not in the catalogue yet
        include = [p for p in include if p not in old]
    for i in range(0, len(include), 200):
        part = " OR ".join(f"{p}[uid]" for p in include[i:i + 200])
        for s in SPECIALTIES:
            for p in ids(f"({part}) AND ({s['query']})"):
                if s["id"] not in spec[p]:
                    spec[p].append(s["id"])
    want.update(dict.fromkeys(include))
    todo, rows = list(want), {}
    for _ in range(3):  # ask again for records that did not come back
        rest = [p for p in todo if p not in rows]
        for i in range(0, len(rest), 200):
            for art in call("efetch.fcgi", retmode="xml", id=",".join(rest[i:i + 200])):
                r = parse(art)
                if r:
                    r["specialties"] = spec.get(r["pmid"], [])
                    rows[r["pmid"]] = r
    missing = [p for p in todo if p not in rows]
    if missing:
        raise SystemExit(f"{len(missing)} of {len(todo)} records did not come back, nothing written: {', '.join(missing[:20])}")
    OUT.mkdir(parents=True, exist_ok=True)
    new = [p for p in rows if p not in old]
    old.update(rows)
    years = collections.defaultdict(list)
    for r in old.values():
        years[r["year"]].append(r)
    for f in OUT.glob("*.jsonl"):
        if int(f.stem) not in years:
            f.unlink()
    for y, rs in years.items():
        rs.sort(key=lambda r: int(r["pmid"]))
        (OUT / f"{y}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rs), encoding="utf-8")
    (ROOT / "data/status.json").write_text(json.dumps(
        {"last_success": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "window": o.years or f"{o.days} days",
         "checked": len(todo), "new": len(new), "total": len(old)}, indent=1) + "\n", encoding="utf-8")
    print(f"checked {len(todo)}, new {len(new)}, total {len(old)}")


if __name__ == "__main__":
    main()
