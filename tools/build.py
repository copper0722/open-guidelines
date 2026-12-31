#!/usr/bin/env python3
"""Validate data/ and build the static site into dist/. Standard library only.

  python3 tools/build.py            build
  python3 tools/build.py --check    validate only
"""
import datetime, html, json, pathlib, re, shutil, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import questions as qs
from update import VET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, DIST = ROOT / "data", ROOT / "dist"
REPO = "https://github.com/copper0722/open-guidelines"
SITE = "https://copper0722.github.io/open-guidelines/"
# Bibliographic fields only. Adding a field that could carry guideline text must be a deliberate change here.
PUBMED_KEYS = {"pmid", "title", "title_orig", "journal", "year", "added", "lang", "groups", "doi", "pmcid", "nbk", "book_title", "specialties",
               "erratum", "retracted_by", "retracted", "updated_by", "updates", "concern", "republished_in"}
REC_KEYS = {"pmid", "licence", "licence_url", "source", "checked", "items"}
CC = r"https://creativecommons\.org/(licenses/by(-nc)?(-nd|-sa)?/[234]\.\d(/igo)?|publicdomain/zero/1\.0)/"
MANUAL_KEYS = {"id", "title", "title_en", "issuers", "year", "url", "specialties", "checked", "added"}
FULL_TEXT = {"open", "translate", "verbatim", "marked", "link", "unknown"}


def lines(path):
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()] if path.exists() else []


def load():
    errors, recs = [], []
    spec = json.loads((DATA / "specialties.json").read_text(encoding="utf-8"))
    issuers = json.loads((DATA / "issuers.json").read_text(encoding="utf-8"))
    sids, iids = [s["id"] for s in spec], [i["id"] for i in issuers]
    if len(set(iids)) != len(iids):
        errors.append("issuers.json: duplicate id")
    for i in issuers:
        if i["full_text"] not in FULL_TEXT:
            errors.append(f"issuer {i['id']}: full_text must be one of {sorted(FULL_TEXT)}")
        if i["full_text"] not in ("unknown", "link") and not i.get("terms"):
            errors.append(f"issuer {i['id']}: reuse is allowed only with a terms URL")
        re.compile(i["match"])
    exclude = {l.split("#")[0].strip() for l in (DATA / "exclude.txt").read_text(encoding="utf-8").splitlines()} - {""}
    rows, seen = [], set()
    for f in sorted((DATA / "pubmed").glob("*.jsonl")):
        for r in lines(f):
            where = f"{f.name} {r.get('pmid')}"
            if set(r) - PUBMED_KEYS:
                errors.append(f"{where}: unknown field {sorted(set(r) - PUBMED_KEYS)}")
            if not r.get("title") and not r.get("title_orig"):
                errors.append(f"{where}: no title")
            if len(r.get("title", "")) > 900:
                errors.append(f"{where}: title too long")
            if r["pmid"] in seen:
                errors.append(f"{where}: duplicate")
            if set(r["specialties"]) - set(sids):
                errors.append(f"{where}: unknown specialty")
            seen.add(r["pmid"])
            if r["pmid"] not in exclude:
                rows.append(r)
    rows = [r for r in rows if not VET.search(r["journal"])]
    manual = lines(DATA / "manual.jsonl")
    for r in manual:
        where = f"manual {r.get('id')}"
        if set(r) - MANUAL_KEYS:
            errors.append(f"{where}: unknown field {sorted(set(r) - MANUAL_KEYS)}")
        if not re.match(r"https://", r.get("url", "")):
            errors.append(f"{where}: https url required")
        if r["id"] in seen:
            errors.append(f"{where}: duplicate")
        if set(r["specialties"]) - set(sids) or set(r["issuers"]) - set(iids):
            errors.append(f"{where}: unknown specialty or issuer")
        seen.add(r["id"])
    for f in sorted((DATA / "recs").glob("*.json")):
        g = json.loads(f.read_text(encoding="utf-8"))
        if set(g) != REC_KEYS or g["pmid"] != f.stem or g["pmid"] not in seen:
            errors.append(f"recs {f.name}: wrong fields, or its PMID is not in the catalogue")
        elif not re.fullmatch(CC, g["licence_url"]):
            errors.append(f"recs {f.name}: text needs a Creative Commons licence on the document itself")
        elif not g["source"].startswith("https://") or not g["items"] or any(set(i) - {"text", "grade"} or not i.get("text") for i in g["items"]):
            errors.append(f"recs {f.name}: bad source or items")
        else:
            recs.append(g)
    questions, link, context, bad = qs.load(recs, set(sids))
    return spec, issuers, rows, manual, recs, questions, link, context, errors + bad


def feed(title, items, path):
    x = html.escape
    body = "".join(
        f"<item><title>{x(t)}</title><link>{x(l)}</link><guid isPermaLink=\"false\">{x(g)}</guid>"
        f"<pubDate>{datetime.datetime.strptime(d, '%Y-%m-%d').strftime('%a, %d %b %Y 00:00:00 +0000')}</pubDate>"
        f"<description>{x(c)}</description></item>" for t, l, g, d, c in items)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
                    f"<title>{x(title)}</title><link>{SITE}</link><description>{x(title)}</description>{body}</channel></rss>",
                    encoding="utf-8")


def main():
    spec, issuers, rows, manual, recs, questions, link, context, errors = load()
    if errors:
        print("\n".join(errors[:50]), f"\n{len(errors)} error(s)", file=sys.stderr)
        sys.exit(1)
    if "--check" in sys.argv:
        print(f"ok: {len(rows)} from PubMed, {len(manual)} from issuer sites, {len(issuers)} issuers")
        return
    pats = [re.compile(i["match"]) for i in issuers]
    sidx, iidx = {s["id"]: n for n, s in enumerate(spec)}, {i["id"]: n for n, i in enumerate(issuers)}
    out = []
    for r in rows:
        hay = " | ".join([r.get("title", ""), r.get("book_title", ""), r["journal"] if r.get("nbk") else "", *r.get("groups", [])])
        flags = ("R" if r.get("retracted") or r.get("retracted_by") else "") + ("E" if r.get("erratum") else "") + \
                ("U" if r.get("updated_by") else "")
        out.append([r["pmid"], r.get("title") or r["title_orig"], r.get("title_orig", r.get("book_title", "")) if r.get("title") else "", r["journal"], r["year"],
                    r.get("added", ""), r.get("doi", ""), r.get("pmcid", ""), [sidx[s] for s in r["specialties"]],
                    [n for n, p in enumerate(pats) if p.search(hay)], flags, ",".join(r.get("lang", [])),
                    (r.get("updated_by") or [""])[0],
                    f"https://www.ncbi.nlm.nih.gov/books/{r['nbk']}/" if r.get("nbk") else ""])
    for r in manual:
        out.append([r["id"], r["title"], r.get("title_en", ""), "", r["year"], r.get("added", ""), "", "",
                    [sidx[s] for s in r["specialties"]], [iidx[i] for i in r["issuers"]], "", "", "", r["url"]])
    out.sort(key=lambda r: (r[5], r[4], r[0]), reverse=True)
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "site", DIST)
    (DIST / "data").mkdir()
    status = json.loads((DATA / "status.json").read_text(encoding="utf-8"))
    counts = [0] * len(issuers)
    for r in out:
        for n in r[9]:
            counts[n] += 1
    pub = [{k: v for k, v in i.items() if k != "match"} | {"count": counts[n]} for n, i in enumerate(issuers)]
    dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    this = max(r[4] for r in out)
    cut = datetime.date.today().year - 2
    recent = [r for r in out if (r[5] or str(r[4])) >= str(cut) or not r[5]]
    keep = {id(r) for r in recent}
    older = [r for r in out if id(r) not in keep]
    (DIST / "data/recent.json").write_text(dump({"repo": REPO, "status": status, "total": len(out), "older": len(older),
        "years": [min(r[4] for r in out), this], "specialties": [[s["id"], s["zh"], s["id"]] for s in spec], "issuers": pub, "rows": recent}), encoding="utf-8")
    (DIST / "data/older.json").write_text(dump(older), encoding="utf-8")
    byid = {r[0]: r for r in out}
    recs = sorted((g for g in recs if g["pmid"] in byid), key=lambda g: (byid[g["pmid"]][4], g["pmid"]), reverse=True)
    (DIST / "data/recs.json").write_text(dump({"sources": [[byid[g["pmid"]], g["licence"], g["licence_url"], g["source"]] for g in recs],
        "rows": [[n, i["text"], i.get("grade", "")] for n, g in enumerate(recs) for i in g["items"]]}), encoding="utf-8")
    under, notes, n = {q: [] for q in questions}, {}, 0
    for g in recs:
        for i in g["items"]:
            r = qs.rec_id(g["pmid"], i["text"])
            q = link.get(r)
            if r in context:
                notes[n] = [context[r]["zh"], context[r]["en"]]
            if q in under and all(n - k > len(g["items"]) or i["text"] != t for k, t in under[q]):
                under[q].append((n, i["text"]))
            n += 1
    (DIST / "data/questions.json").write_text(dump({"sorted": len(link), "context": notes, "questions": [
        [q["id"], q["zh"], q["en"], q["topic_zh"], q["topic_en"], sidx[q["specialty"]], [k for k, _ in under[i]]] for i, q in questions.items() if under[i]]}), encoding="utf-8")
    with (DIST / "data/recommendations.jsonl").open("w", encoding="utf-8") as f:
        for g in recs:
            for i in g["items"]:
                r = qs.rec_id(g["pmid"], i["text"])
                f.write(json.dumps({"id": r, "question": questions[link[r]]["en"] if link.get(r) in questions else None, "context": context.get(r, {}).get("en"), "pmid": g["pmid"], "title": byid[g["pmid"]][1], "licence": g["licence"], "source": g["source"], **i}, ensure_ascii=False) + "\n")
    with (DIST / "data/guidelines.jsonl").open("w", encoding="utf-8") as f:
        for r in rows + manual:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    items = lambda sel: [(r[1], f"https://pubmed.ncbi.nlm.nih.gov/{r[0]}/" if r[0].isdigit() else r[13], ("pmid:" if r[0].isdigit() else "") + r[0], r[5], f"{r[3]} {r[4]}") for r in sel if r[5]][:60]
    feed("臨床指引公開目錄：最近更新", items(out), DIST / "feed.xml")
    for n, s in enumerate(spec):
        feed(f"臨床指引公開目錄：{s['zh']}", items([r for r in out if n in r[8]]), DIST / "feeds" / f"{s['id']}.xml")
    print(f"built {sum(len(g['items']) for g in recs)} recommendations from {len(recs)} guidelines; {len(out)} guidelines ({len(recent)} recent, {len(older)} older)")


if __name__ == "__main__":
    main()
