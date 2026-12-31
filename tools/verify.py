#!/usr/bin/env python3
"""Compare every published recommendation, character by character, with a fresh copy of its source in PubMed Central.

  python3 tools/verify.py                 compare all, list what differs, change nothing
  python3 tools/verify.py --fix           also remove what differs (the item, or only its grade)
  python3 tools/verify.py --pmid 1 2      only these

Shares no text handling with recs.py. Letters, digits, signs and punctuation must all be there, in order and without gaps.
The only things a quotation may leave out are citation and footnote markers, and the punctuation that joins them.
"""
import argparse, collections, json, pathlib, re, sys, unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from update import ROOT, call

JOIN = set(",;–-‐‑—()[].")
UNIT = re.compile(r"(?:\b(?:m|cm|mm|km|kg|s|10)|\d)$")
FORMULA = "\ue000"
RAISED = str.maketrans("0123456789+-–−", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻")  # 10⁹ must never pass as 109


def norm(s):
    """Same letters under any Unicode spelling; raised digits stay raised."""
    s = (s or "").replace("\u200b", "")
    return "".join(x if x[:1] in "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻" else unicodedata.normalize("NFKC", x) for x in re.split("([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻])", s) if x)


def stream(art):
    """Text of the article as [character, may be left out]; whitespace is ignored."""
    out, tail = [], ""

    def put(s, free):
        nonlocal tail
        s = norm(s)
        tail = (tail + s)[-12:]
        out.extend((c, free) for c in s if not c.isspace())

    def walk(e, free):
        tag = e.tag if isinstance(e.tag, str) else ""
        if tag == "xref" and e.get("ref-type") in ("bibr", "fn", "table-fn"):
            words = "".join(e.itertext())
            # author-year citations count as markers only inside brackets
            free = free or not re.search(r"[^\W\d_]{2}", words) or tail.rstrip()[-1:] in ("(", "[", ";", ",")
        elif tag == "sup" and not free:
            words = "".join(e.itertext()).strip()
            # a raised list such as 3–5 or 2,7 is a citation; a single raised number may be a power or an isotope and must stay
            free = bool(re.fullmatch(r"\d+(\s*[,–-]\s*\d+)+", words)) and not UNIT.search(tail)
            if not free and re.fullmatch(r"[\d+–−-]+", words):
                put(words.translate(RAISED), False)
                return
        elif tag in ("tex-math", "inline-graphic", "graphic") or tag.endswith("}math"):
            put(FORMULA, False)
            return
        put(e.text, free)
        for c in e:
            walk(c, free)
            put(c.tail, free)

    for part in ("front", "body", "floats-group", "back"):
        p = art.find(part)
        if p is not None:
            walk(p, False)
            put(FORMULA, False)
    # punctuation that touches a marker, or an emptied pair of brackets, may go with it
    n = len(out)
    loose = [f for _, f in out]
    for order in (range(n), range(n - 1, -1, -1)):
        step = -1 if order.step == 1 else 1
        for i in order:
            j = i + step
            if not loose[i] and out[i][0] in JOIN and 0 <= j < n and loose[j]:
                loose[i] = True
    return "".join(c for c, _ in out), loose


def squash(s):
    return re.sub(r"\s", "", norm(s))


def cut(text):
    """True if the text stops before its sentence does: an open bracket, a dangling word, or a choice with one option."""
    t = text.strip()
    if re.search(r"(?i)(\b(or|and|with|of|the|to|in|for|by|than|either|a|as)|[:,;(\[–])$", t) and not re.search(r"(?i)(vitamin|type|group|class|grade|hepatitis|influenza|toxin) a$", t):
        return True
    if max(t.rfind("("), t.rfind("[")) > max(t.rfind(")"), t.rfind("]")):
        return True
    m = re.search(r"(?i)\beither\b[^\n]{0,3}\n(.*)", t, re.S)
    return bool(m) and "\n" not in m.group(1) and not re.search(r"(?i)\bor\b", m.group(1))


def find(src, loose, want):
    """(start, end) of want in src with nothing but loose characters left out, or None."""
    n, m = len(src), len(want)
    at = src.find(want[0])
    while at >= 0:
        todo, seen = [(at, 0)], set()
        while todo:
            i, k = todo.pop()
            if k == m:
                return at, i
            if i >= n or (i, k) in seen:
                continue
            seen.add((i, k))
            if loose[i] and k:
                todo.append((i + 1, k))
            if src[i] == want[k]:
                todo.append((i + 1, k + 1))
        at = src.find(want[0], at + 1)
    return None


def check(art):
    """A function that compares one item with this article: "same", "grade" (only the grade differs), "cut" (it stops mid-sentence) or "text"."""
    src, loose = stream(art)

    def verdict(item):
        text, grade = squash(item["text"]), squash(item.get("grade", ""))
        if not text or not find(src, loose, text):
            return "text"
        if cut(item["text"]):
            return "cut"
        if not grade or any(find(src, loose, text + a + grade + b) for a, b in (("(", ")"), ("[", "]"))):
            return "same"
        # a grade set in a table cell or label beside the text; every part of it must be there
        near = [(src[max(0, a - 45):a] + "|" + src[b:b + 110]).lower() for a, b in [find(src, loose, text)]][0]
        return "same" if all(squash(g).lower() in near for g in item["grade"].split(" / ")) else "grade"
    return verdict


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pmid", nargs="+")
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--report")
    o = ap.parse_args()
    docs = {}
    for f in sorted((ROOT / "data/recs").glob("*.json")):
        if not o.pmid or f.stem in o.pmid:
            d = json.loads(f.read_text(encoding="utf-8"))
            m = re.search(r"PMC\d+", d["source"])
            docs[m.group() if m else "none:" + f.stem] = (f, d)
    ids, n, bad = [k for k in docs if k.startswith("PMC")], collections.Counter(), []
    left = set(docs)
    for i in range(0, len(ids), 10):
        for art in call("efetch.fcgi", db="pmc", id=",".join(p[3:] for p in ids[i:i + 10])).iter("article"):
            aid = {e.get("pub-id-type"): e.text for e in art.findall("front/article-meta/article-id")}
            p = aid.get("pmcid") or "PMC" + str(aid.get("pmc") or "")
            if p not in left or art.find("body") is None:
                continue
            left.discard(p)
            f, d = docs[p]
            verdict, keep = check(art), []
            for x in d["items"]:
                v = verdict(x)
                n[v] += 1
                if v != "same":
                    bad.append({"pmid": d["pmid"], "differs": v, **x})
                if v in ("same", "grade"):
                    keep.append(x if v == "same" else {"text": x["text"]})
            n["guidelines"] += 1
            if o.fix and keep != d["items"]:
                if keep:
                    d["items"] = keep
                    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
                else:
                    f.unlink()
    print(json.dumps({**n, "no source text": sorted(left)}))
    if o.report:
        pathlib.Path(o.report).write_text("".join(json.dumps(b, ensure_ascii=False) + "\n" for b in bad), encoding="utf-8")
    return 1 if (bad or left) and not o.fix else 0


if __name__ == "__main__":
    sys.exit(main())
