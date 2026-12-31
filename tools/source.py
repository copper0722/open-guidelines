#!/usr/bin/env python3
"""Show where each recommendation stands in its source, so that nothing is sorted without its population, its other half or its neighbours.

  python3 tools/source.py 41013409 ...     every recommendation with its heading and the text just before and after it
  python3 tools/source.py --broken         recommendations whose source sentence goes on after the quotation ends (all guidelines)
"""
import functools, json, re, sys, unicodedata

import questions as qs
from update import ROOT, call

TITLE = "\ue001"


def plain(art):
    """Readable text of the article; every heading on a line of its own behind TITLE."""
    out = []

    def walk(e):
        tag = e.tag if isinstance(e.tag, str) else ""
        if tag == "title":
            out.append(f"\n{TITLE}" + re.sub(r"\s+", " ", "".join(e.itertext())).strip() + "\n")
            return
        if tag == "xref" and e.get("ref-type") == "bibr" or tag in ("tex-math", "ref-list"):
            return
        out.append(e.text or "")
        for c in e:
            walk(c)
            out.append(c.tail or "")
        if tag in ("p", "td", "th", "tr", "list-item", "caption"):
            out.append("\n" if tag != "td" else " | ")

    for part in ("front", "body", "floats-group", "back"):
        p = art.find(part)
        if p is not None:
            walk(p)
    return "".join(out)


@functools.lru_cache(maxsize=2)
def letters(text):
    """Letters and digits of text in one string, and where each of them stands."""
    keep = [(c, i) for i, ch in enumerate(text) for c in unicodedata.normalize("NFKC", ch).lower() if c.isalnum()]
    return "".join(c for c, _ in keep), [i for _, i in keep]


def places(text, want):
    """All (start, end) of want in text, looking at letters and digits only."""
    (flat, pos), w = letters(text), "".join(c for c in unicodedata.normalize("NFKC", want).lower() if c.isalnum())
    at, found = flat.find(w), []
    while w and at >= 0:
        found.append((pos[at], pos[at + len(w) - 1] + 1))
        at = flat.find(w, at + 1)
    return found


def goes_on(after):
    """True if the sentence continues once closing marks and a bracketed grade are skipped."""
    a = re.sub(r"^(\s*[)\]”\"]|\s*[(\[][^()\[\]]{1,60}[)\]])+", "", after)
    return bool(re.match(r"[ ,;]*\s*(and|or|but|unless|except|with|if|when|in|for|to)\b", a)) and not re.match(r"\s*[.|\n]", a)


def articles(pmids):
    docs = {}
    for f in sorted((ROOT / "data/recs").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        m = re.search(r"PMC(\d+)", d["source"])
        if m and (not pmids or f.stem in pmids):
            docs[m.group(1)] = d
    ids = list(docs)
    for i in range(0, len(ids), 10):
        for art in call("efetch.fcgi", db="pmc", id=",".join(ids[i:i + 10])).iter("article"):
            aid = {e.get("pub-id-type"): (e.text or "").replace("PMC", "") for e in art.findall("front/article-meta/article-id")}
            d = docs.get(aid.get("pmcid") or aid.get("pmc"))
            if d and art.find("body") is not None:
                yield d, plain(art)


def main():
    broken = "--broken" in sys.argv
    pmids = {a for a in sys.argv[1:] if a.isdigit()}
    if not broken and not pmids:
        sys.exit(__doc__)
    for d, text in articles(pmids):
        if not broken:
            print(f"# {d['pmid']} {d['source']}")
        for i in d["items"]:
            at = places(text, i["text"])
            r = qs.rec_id(d["pmid"], i["text"])
            if broken:
                if at and all(goes_on(text[b:b + 200]) for _, b in at):
                    print("\t".join([r, i["text"][-80:].replace("\n", " / "), re.sub(r"\s+", " ", text[at[0][1]:at[0][1] + 120])]))
                continue
            print(f"\n[{r}] {i.get('grade', '-')} | {i['text']}")
            for a, b in at[:3]:
                heads = re.findall(TITLE + "(.*)", text[:a])[-2:]
                print("  HEADING", " > ".join(heads), "\n  BEFORE ", re.sub(r"\s+", " ", text[max(0, a - 350):a]).replace(TITLE, "## "), "\n  AFTER  ", re.sub(r"\s+", " ", text[b:b + 300]).replace(TITLE, "## "))


if __name__ == "__main__":
    main()
