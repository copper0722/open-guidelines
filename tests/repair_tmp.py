import sys,json,re,collections
sys.path.insert(0,'tools')
import verify as v
P=set('-‐‑–—−"“”\'’‘•·●▪.,;:()[]*†‡')
def align(src,loose,rec):
    """rec keeps spaces; returns source-true text, or None if anything but punctuation differs"""
    want=[(c,sp) for c,sp in units(rec)]
    n=len(src); first=next(i for i,(c,_) in enumerate(want) if c not in P)
    best=None; at=src.find(want[first][0])
    while at>=0:
        heap=[(0,at,first,None)]; seen=set(); import heapq
        cnt=0
        while heap:
            cost,i,k,path=heapq.heappop(heap)
            if (i,k) in seen: continue
            seen.add((i,k)); cnt+=1
            if k==len(want):
                if best is None or cost<best[0]: best=(cost,path)
                break
            if cost>24 or cnt>9000 or (best and cost>=best[0]): break
            c,sp=want[k]
            if i<n and src[i]==c: heapq.heappush(heap,(cost,i+1,k+1,(path,sp+c)))
            elif i<n and src[i] in '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻' and __import__('unicodedata').normalize('NFKC',src[i])==c.replace('-','−'): heapq.heappush(heap,(cost+1,i+1,k+1,(path,sp+src[i])))
            elif i<n and c=='²' and src[i]=='2' and src[i-1]=='m': heapq.heappush(heap,(cost+1,i+1,k+1,(path,sp+'2')))
            elif i<n and src[i] in P and c in P: heapq.heappush(heap,(cost+1,i+1,k+1,(path,sp+src[i])))
            if c in P: heapq.heappush(heap,(cost+1,i,k+1,(path,sp if '\n' in sp else '')))
            if i<n and loose[i]: heapq.heappush(heap,(cost,i+1,k,path))
            elif i<n and src[i] in P and k>first: heapq.heappush(heap,(cost+1,i+1,k,(path,src[i])))
        at=src.find(want[first][0],at+1)
    if not best: return None
    out=[]; p=best[1]
    while p: out.append(p[1]); p=p[0]
    return re.sub(r'\n +','\n',''.join(reversed(out))).strip()
def units(t):
    import unicodedata
    out=[];sp=''
    for c in t:
        if c.isspace(): sp+=c; continue
        for j,x in enumerate(v.norm(c)): out.append((x,sp if j==0 else '')); sp=''
    return out
first=open('tests/first.txt').read().split(); docs={}
for p in first:
    d=json.load(open(f'data/recs/{p}.json')); docs[re.search(r'PMC\d+',d['source']).group()]=d
ids=list(docs); n=collections.Counter(); log=open('../repair.txt','w')
for i in range(0,len(ids),11):
    for art in v.call("efetch.fcgi",db="pmc",id=",".join(x[3:] for x in ids[i:i+11])).iter("article"):
        aid={e.get("pub-id-type"):e.text for e in art.findall("front/article-meta/article-id")}
        d=docs.get(aid.get("pmcid") or "PMC"+str(aid.get("pmc")))
        if not d: continue
        src,loose=v.stream(art); f=v.check(art); pm=d['pmid']; keep=[]; m=collections.Counter()
        for x in d['items']:
            r=f(x)
            if r=='text':
                g=align(src,loose,x['text'])
                y={**x,'text':g} if g else None
                if y and v.find(src,loose,v.squash(g)):
                    log.write(f"R {pm} {x['text']!r}\n    -> {g!r}\n"); x=y; m['repaired']+=1; r=f(x)
                else: log.write(f"X {pm} {x['text']!r}\n"); m['removed']+=1; continue
            if x.get('grade') and not any(v.find(src,loose,v.squash(x['text'])+o+v.squash(x['grade'])+c) for o,c in ('()','[]')):
                a,b=v.find(src,loose,v.squash(x['text'])); G=[v.squash(q).lower() for q in x['grade'].split(' / ')]
                aft=src[b:b+110].lower(); bef=src[max(0,a-45):a].lower()
                k=('after' if all(q in aft for q in G) else '')+('before' if all(q in bef for q in G) else '') or 'none'
                m['g-'+k]+=1; log.write(f"G {pm} {k} [{x['grade']}] {src[max(0,a-45):a]} <<{x['text'][:30]}..{x['text'][-20:]}>> {src[b:b+110]}\n")
            if x['text'].startswith('Based on initial assessment') and pm=='40240983': x={'text':x['text']}
            x['text']=x['text'].replace('as:•\n%','as:\n• %')
            keep.append(x)
        d['items']=keep; json.dump(d,open(f'data/recs/{pm}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
        n.update(m); print(pm,len(keep),dict(m),flush=True)
print(n)
