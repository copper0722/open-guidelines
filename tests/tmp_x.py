import sys,json,re,glob
sys.path.insert(0,'tools'); import verify as v
k,n=int(sys.argv[1]),3
first=set(open('/data/scratch/og-lic/first.txt').read().split())
import recs
rows={}
for f in glob.glob('data/pubmed/*.jsonl'):
    for l in open(f): r=json.loads(l); rows[r['pmid']]=r
docs={}
for f in sorted(glob.glob('data/recs/*.json'))[k::n]:
    d=json.load(open(f)); docs[re.search(r'PMC\d+',d['source']).group()]=(f,d)
ids=list(docs); o=open(f'/data/scratch/og-lic/x{k}.txt','w'); a=b=0
for i in range(0,len(ids),15):
    for art in v.call("efetch.fcgi",db="pmc",id=",".join(x[3:] for x in ids[i:i+15])).iter("article"):
        aid={e.get("pub-id-type"):e.text for e in art.findall("front/article-meta/article-id")}
        q=docs.get(aid.get("pmcid") or "PMC"+str(aid.get("pmc")))
        if not q: continue
        f,d=q; pm=d['pmid']; a+=len(d['items'])
        if pm in first:
            src,loose=v.stream(art); ver=v.check(art); keep=[]
            for x in d['items']:
                r=ver(x); e=v.find(src,loose,v.squash(x['text']))
                if r!='same' or '\n' in x['text']: o.write(f"F {pm} {r} {x['text'][-90:]!r} >> {src[e[1]:e[1]+70] if e else None}\n")
                if r=='same': keep.append(x)
            d['items']=keep
        else:
            nd=recs.document(art,rows[pm])
            if not nd: o.write(f"NONE {pm} {len(d['items'])}\n"); __import__('os').remove(f); continue
            nd['checked']=d['checked']; 
            if len(nd['items'])!=len(d['items']): o.write(f"N {pm} {len(d['items'])} -> {len(nd['items'])}\n")
            d=nd
        b+=len(d['items']); open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1))
o.write(f'TOTAL {a} -> {b}\n')
