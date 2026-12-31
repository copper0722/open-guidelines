#!/usr/bin/env python3
"""Quote recommendations from guidelines that carry a Creative Commons licence in PubMed Central.

  python3 tools/recs.py --days 120        guidelines added to PubMed in the last 120 days
  python3 tools/recs.py --pmid 40813633   one guideline

Reads the JATS full text, keeps sentences, list items and table cells that are worded or graded as recommendations,
and writes data/recs/<pmid>.json. Text is quoted as published; only reference numbers are dropped.
Skips a document unless its own licence element names exactly one Creative Commons licence.
"""
import argparse, datetime, json, pathlib, re, sys, time, unicodedata
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from update import ROOT, VET, call
from verify import check

SKIPSEC=re.compile(r'(?i)method|search strateg|grading|grade system|strength of|level of evidence|disclos|conflict|acknowledg|abbreviat|fund|author|future|research|limitation|dissemin|introduction|background|copyright|supplement|scope|implementation|how to use')
ACT=r'(?:(?:strongly|conditionally|therefore|also|weakly)\s+)*(?:recommends?|suggests?|advises?)'
START0=re.compile(r"^(?:we "+ACT+r"\b|it is (?:strongly |conditionally )?(?:recommended|suggested)\b|(?:the|this|our) (?:[\w-]+ ){0,4}?(?:panel|group|committee|society|association|task force|college|academy|uspstf|acip|gdg|who|eular|esmo|asco) "+ACT+r"\b|who recommends\b)",re.I)
LAB=re.compile(r"^(?:(?:key |consensus |clinical |good )?(?:recommendations?|statement|guideline|practice (?:point|statement)|r|s|cq|q)\s*[\d.]{1,8}[a-z]?|[\d.]{1,8}[a-z]?|\(?[a-z0-9]\)|[•●▪–-])\s*[:.)–-]?\s+",re.I)
class _S:
    def search(self,t):
        for _ in range(3):
            m=LAB.match(t)
            if not m: break
            t=t[m.end():]
        return START0.match(t[:300])

GR=re.compile(r"[\(\[](?=[^()\[\]]{1,140}[\)\]]\.?$)([^()\[\]]*?(?:\b[12]\s?[A-D]\b|\b(?:grade|class|level|loe|gor|cor|soe)\b\s*:?\s*(?:of [\w ]+:?\s*)?[IVX1-5A-E+]+|(?:strong|weak|conditional|moderate)(?: \w+)? recommendation|(?:strong|weak|conditional)\b|(?:high|low|moderate)(?:-| )(?:quality|certainty)|\bungraded|not graded|expert opinion|good practice|\b[IV]+,\s*[A-E]\b)[^()\[\]]*)[\)\]]\.?$",re.I)
MOD=re.compile(r'(?i)\b(recommend|suggest|should|is indicated|are indicated|consider|must|advis|may be|can be|offer|avoid|is preferred|use )')
BAD=re.compile(r'(?i)(further|future|more|additional) (research|stud|trial|data)|research (question|priorit)|guidelines? (recommend|suggest)s?|(systematic )?review(ed)? |literature|evidence (suggests|to recommend)|^we suggest that (the|this|these) (result|finding|data)|this (recommendation|guideline|document|article|paper|statement)|et al')
NOTG=re.compile(r'(?i)\b(CI|risk|ratio|RR|OR|HR|table|fig|section|see)\b|%.*%')
INL=re.compile(r'(?i)[(\[][^()\[\]]*(\b[IV]+,\s?[A-E]\b|\b[12][A-D]\b|recommendation|evidence|certainty|\b(grade|class|level|loe)\b)[^()\[\]]*[)\]]')
DEI=re.compile(r'(?i)\b(this|these|such|those|it|they|above|below|following)\b')
def flat(e):
    if e.tag=='xref' and e.get('ref-type') in('bibr','table-fn','fn'): return ''
    if e.tag in('table-wrap','fig'): return ''
    if e.tag in('inline-formula','tex-math','inline-graphic','graphic','math') or e.tag.endswith('}math'): return '\ue000'
    if e.tag=='sup':
        x=''.join(flat(c)+(c.tail or '') for c in e); x=(e.text or '')+x
        if e.find('.//xref') is not None and not re.search(r'\w',x): return ''  # the dash of a range of reference numbers
        return x.translate(str.maketrans('0123456789+-−–','⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻')) if re.fullmatch(r'[\d+\-−–,\s]+',x) and not re.search(r'\d\s*[,–]',x) else x if not re.fullmatch(r'[\d,–\-\s]*',x) else ''
    return (e.text or '')+''.join(('\ue001' if c.tag in('break','p','list-item','title','label') else '')+flat(c)+('\ue001' if c.tag in('p','list-item','title') else '')+(c.tail or '') for c in e)
def clean(s):
    s=unicodedata.normalize('NFC',s).replace('\u00a0',' ').replace('\u2009',' ').replace('\u202f',' ').replace('\u200b','')
    s=re.sub(r'\s+',' ',s); s=re.sub(r'\s*[\[(](?:[\s,;–-]|refs?\.?)*[\])]','',s); s=re.sub(r'\s+([.,;:)])',r'\1',s); s=re.sub(r'(?:[,–-]\s*)+([.;])',r'\1',s)
    return re.sub(r'(?<=[.\w)\]])[,;–\s]+$','',s.strip())
START=_S()
SP=re.compile(r'(?<=[.?!])\s+(?=[A-Z(])')
def sents(p):
    out=[]
    for s in SP.split(p):
        if out and (re.search(r'\b(vs|e\.g|i\.e|Fig|al|no|Dr|approx|etc|cf|St)\.$',out[-1]) or s.startswith('(') or re.match(r'\((grade|class|level|strong|weak|cond|1|2)',s,re.I)): out[-1]+=' '+s
        else: out.append(s)
    return out
def extract(root):
    got=[];seen=set()
    def add(t,where):
        if '\ue000' in t or re.search(r'[)\].][A-Z][a-z]+ ',t): return
        t=re.sub(r"^[•●▪–-]\s*","",t)
        if len(t)<45 or t.count(' ')<6 or len(t)>1400: return
        m=GR.search(t); core=t[:m.start()].strip() if m else t; st=START.search(core)
        if not(st or (m and MOD.search(core))): return
        if not 45<=len(core)<=1200 or BAD.search(core) or core.endswith((':','?')) or core.count(' ')<6: return
        if where=='p' and not m and DEI.search(core[:90]): return
        k=re.sub(r'\W','',core.lower())
        k=re.sub(r'^(recommendation|statement)?[\d]*','',k)
        if k in seen: return
        seen.add(k); g=m.group(1).strip() if m else ''
        if g and (NOTG.search(g) or INL.search(core)): core,g=t,''  # leave the grade inside the text when it may not cover all of it
        got.append([core,g,where])
    def walk(e,skip):
        if e.tag=='sec':
            t=e.find('title'); skip=skip or bool(t is not None and SKIPSEC.search(flat(t)))
        if e.tag in('fig','ref-list','table-wrap-foot','fn-group','ack','caption','disp-formula'): return
        if e.tag in('td','th'):
            if not skip:
                for t in flat(e).split('\ue001'): add(clean(t),'td')
            return
        if e.tag=='list-item' and not e.findall('.//list'):
            if not skip:
              for t in '\ue001'.join(flat(c) for c in e if c.tag!='label').split('\ue001'):
                t=clean(t)
                if START.search(t) or GR.search(t): add(t if GR.search(t) else sents(t)[0],'li')
            return
        if e.tag=='p' and not e.findall('.//list'):
            if not skip:
                for z in flat(e).split('\ue001'):
                    for s in sents(clean(z)): add(s,'p')
            return
        for c in e: walk(c,skip)
    b=root.find('body')
    if b is not None: walk(b,False)
    fl=root.find('floats-group')
    if fl is not None: walk(fl,False)
    return got


def document(art, row):
    found = set()
    for l in art.findall("front/article-meta/permissions/license"):
        found |= set(re.findall(r"creativecommons\.org/(licenses/[a-z-]+/[\d.]+|publicdomain/zero/1\.0)", ET.tostring(l, encoding="unicode")))
    if len(found) != 1:
        return None
    lic = found.pop()
    items = [{"text": t, "grade": g} if g else {"text": t} for t, g, _ in extract(art)]
    verdict = check(art)
    items = [x for x in items if verdict(x) == "same"]  # only what matches the source word for word is published
    if len(items) < 3:
        return None
    name = "CC0 1.0" if "zero" in lic else "CC " + lic.split("/")[1].upper() + " " + lic.split("/")[2]
    return {"pmid": row["pmid"], "licence": name, "licence_url": f"https://creativecommons.org/{lic}/",
            "source": f"https://pmc.ncbi.nlm.nih.gov/articles/{row['pmcid']}/", "checked": datetime.date.today().isoformat(), "items": items}


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--days", type=int)
    g.add_argument("--pmid", nargs="+")
    o = ap.parse_args()
    since = str(datetime.date.today() - datetime.timedelta(days=o.days)) if o.days else ""
    out = ROOT / "data/recs"
    want = {}
    for f in (ROOT / "data/pubmed").glob("*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if r.get("pmcid") and not VET.search(r["journal"]) and not (r.get("retracted") or r.get("retracted_by")) and not (out / f"{r['pmid']}.json").exists() \
                    and (r["pmid"] in o.pmid if o.pmid else r.get("added", "") >= since):
                want[r["pmcid"]] = r
    ids, n = sorted(want), 0
    for i in range(0, len(ids), 10):
        for art in call("efetch.fcgi", db="pmc", id=",".join(p[3:] for p in ids[i:i + 10])).iter("article"):
            aid = {e.get("pub-id-type"): e.text for e in art.findall("front/article-meta/article-id")}
            p = aid.get("pmcid") or "PMC" + str(aid.get("pmc") or "")
            d = document(art, want[p]) if p in want else None
            if d:
                (out / f"{d['pmid']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
                n += 1
    print(f"checked {len(ids)}, added recommendations from {n}")


if __name__ == "__main__":
    main()
