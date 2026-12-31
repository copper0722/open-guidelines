#!/usr/bin/env python3
"""Clinical questions and the recommendations that answer them. One question has many recommendations; a recommendation has one question.

  python3 tools/questions.py sheet 43035656 ...   recommendations of these guidelines, with ids, ready to be sorted
  python3 tools/questions.py list nephrology      questions that exist already, so that none is written twice
  python3 tools/questions.py status               how much is sorted, by specialty

data/questions/<specialty>.jsonl   one question per line: id, zh, en, topic_zh, topic_en
data/links/<pmid>.json             {"pmid", "by", "checked_by", "complete", "links": {recommendation id: question id},
                                   "context": {recommendation id: {"zh", "en"}}}   optional: what the source says around it
Rules and a worked example: QUESTIONS.md
"""
import collections, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
Q_KEYS = {"id", "zh", "en", "topic_zh", "topic_en"}
LINK_KEYS = {"pmid", "by", "checked_by", "complete", "links"}
ASIDE = {"x:background", "x:fragment", "x:method"}  # not a recommendation: explanation, broken sentence, how the guideline was made


def rec_id(pmid, text):
    return f"{pmid}-{hashlib.sha256(text.encode()).hexdigest()[:8]}"


def load(recs, specialties):
    """recs: the parsed data/recs files. Returns questions, {recommendation id: question id}, {recommendation id: context}, errors."""
    questions, link, context, errors = {}, {}, {}, []
    for f in sorted((DATA / "questions").glob("*.jsonl")):
        if f.stem not in specialties:
            errors.append(f"questions {f.name}: unknown specialty")
        for n, l in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            q = json.loads(l)
            at = f"questions {f.name}:{n}"
            if set(q) != Q_KEYS or not all(isinstance(v, str) and v.strip() for v in q.values()):
                errors.append(f"{at}: needs exactly {sorted(Q_KEYS)}, none empty")
                continue
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)+", q["id"]) or q["id"] in questions:
                errors.append(f"{at}: id must be new, lower case, words joined by hyphens")
            if not q["zh"].endswith("？") or len(q["zh"]) > 50 or not q["en"].endswith("?") or len(q["en"]) > 160:
                errors.append(f"{at}: zh must end in ？ and stay within 50 characters, en in ? within 160")
            if any(q["zh"] == o["zh"] or q["en"].lower() == o["en"].lower() for o in questions.values()):
                errors.append(f"{at}: the same question exists already")
            questions[q["id"]] = {**q, "specialty": f.stem}
    ids = {g["pmid"]: {rec_id(g["pmid"], i["text"]) for i in g["items"]} for g in recs}
    for f in sorted((DATA / "links").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        ctx = d.pop("context", {})
        if set(d) != LINK_KEYS or d["pmid"] != f.stem or f.stem not in ids:
            errors.append(f"links {f.name}: wrong fields, or no recommendations are held for this PMID")
            continue
        if not d["by"] or d["by"] == d["checked_by"]:
            errors.append(f"links {f.name}: by is required, and the checker must be someone else")
        for r, q in d["links"].items():
            if r not in ids[f.stem]:
                errors.append(f"links {f.name}: {r} is not a recommendation of this guideline (the text may have changed)")
            if q not in questions and q not in ASIDE:
                errors.append(f"links {f.name}: no question {q}")
        if d["complete"] and ids[f.stem] - set(d["links"]):
            errors.append(f"links {f.name}: marked complete, but {len(ids[f.stem] - set(d['links']))} recommendations have no question")
        for r, c in ctx.items():
            if r not in d["links"] or set(c) != {"zh", "en"} or not all(isinstance(v, str) and 0 < len(v) <= 160 for v in c.values()):
                errors.append(f"links {f.name}: context of {r} needs a linked recommendation and a zh and en note within 160 characters")
        context.update(ctx)
        link.update(d["links"])
    for q in sorted(set(questions) - set(link.values())):
        errors.append(f"question {q}: no recommendation answers it")
    return questions, link, context, errors


def main():
    recs = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((DATA / "recs").glob("*.json"))]
    specs = [s["id"] for s in json.loads((DATA / "specialties.json").read_text(encoding="utf-8"))]
    questions, link, _, _ = load(recs, specs)
    cmd, args = (sys.argv + ["status"])[1], sys.argv[2:]
    if cmd == "sheet":
        for g in recs:
            if g["pmid"] in args:
                print(f"# {g['pmid']} {g['source']}")
                for i in g["items"]:
                    r = rec_id(g["pmid"], i["text"])
                    print("\t".join([r, link.get(r, "?"), i.get("grade", "-"), i["text"].replace("\n", " / ")]))
    elif cmd == "list":
        n = collections.Counter(link.values())
        for q in questions.values():
            if not args or q["specialty"] in args:
                print("\t".join([q["id"], str(n[q["id"]]), q["topic_zh"], q["zh"], q["en"]]))
    else:
        want = set(args)
        ids = {rec_id(g["pmid"], i["text"]) for g in recs if not want or g["pmid"] in want for i in g["items"]}
        done = ids & set(link)
        print(f"{len(done)} of {len(ids)} recommendations sorted, {sum(link[r] in ASIDE for r in done)} of them set aside; {len(questions)} questions")
        for s, n in collections.Counter(q["specialty"] for q in questions.values()).most_common():
            print(f"  {s}: {n} questions")


if __name__ == "__main__":
    main()
