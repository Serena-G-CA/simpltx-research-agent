"""Explicit opt-in public literature metadata search. No full-text or novelty claims."""
import argparse
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

PROVIDERS=("arxiv","openalex","crossref")
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"SIMPLTX Research Agent/0.10 (public research metadata)"})
    with urllib.request.urlopen(req,timeout=20) as response:
        data=response.read(4_000_001)
    if len(data)>4_000_000:
        raise ValueError("response exceeds size limit")
    return data

def clean(s):
    return " ".join(str(s or "").split())

def doi(s):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)","",clean(s),flags=re.I).lower()

def record(provider,id,title,year,url,identifier="",abstract=""):
    return {"provider":provider,"id":clean(id),"title":clean(title),"year":year,
            "url":clean(url),"doi":doi(identifier),"abstract":clean(abstract),
            "evidence_level":"metadata_only"}

def query_provider(provider,q,limit,transport=fetch):
    enc=urllib.parse.urlencode
    if provider=="arxiv":
        url="https://export.arxiv.org/api/query?"+enc({"search_query":"all:"+q,"start":0,"max_results":limit})
        root=ET.fromstring(transport(url))
        ns={"a":"http://www.w3.org/2005/Atom","x":"http://arxiv.org/schemas/atom"}
        out=[]
        for e in root.findall("a:entry",ns):
            val=lambda k:e.findtext(k,default="",namespaces=ns)
            out.append(record(provider,val("a:id"),val("a:title"),val("a:published")[:4],val("a:id"),val("x:doi"),val("a:summary")))
        return out
    if provider=="openalex":
        url="https://api.openalex.org/works?"+enc({"search":q,"per_page":limit})
        out=[]
        for e in json.loads(transport(url))["results"]:
            inv=e.get("abstract_inverted_index") or {}
            words=sorted((pos,word) for word,positions in inv.items() for pos in positions)
            out.append(record(provider,e["id"],e.get("display_name"),e.get("publication_year"),e["id"],e.get("doi")," ".join(w for _,w in words)))
        return out
    if provider=="crossref":
        url="https://api.crossref.org/works?"+enc({"query.bibliographic":q,"rows":limit})
        out=[]
        for e in json.loads(transport(url))["message"]["items"]:
            year=(e.get("issued",{}).get("date-parts") or [[None]])[0][0]
            out.append(record(provider,e.get("DOI"),(e.get("title") or [""])[0],year,e.get("URL"),e.get("DOI")))
        return out
    raise ValueError("unknown provider")

def discover(query,providers=PROVIDERS,limit=8,transport=fetch):
    if not isinstance(query,str) or not query.strip() or len(query)>500 or type(limit) is not int or not 1<=limit<=25:
        raise ValueError("public query 1..500 chars, limit 1..25")
    if not providers or len(set(providers))!=len(providers) or any(p not in PROVIDERS for p in providers):
        raise ValueError("invalid providers")
    records,errors=[],{}
    for p in providers:
        try:
            records.extend(x for x in query_provider(p,query,limit,transport) if x["title"])
        except (OSError,ValueError,KeyError,TypeError,IndexError,ET.ParseError) as exc:
            errors[p]=type(exc).__name__
    # Merge only exact normalized DOI; title similarity is not identity.
    groups={}
    for x in records:
        key="doi:"+x["doi"] if x["doi"] else x["provider"]+":"+x["id"]
        groups.setdefault(key,[]).append(x)
    return {"query":query,"groups":list(groups.values()),"errors":errors,
            "status":"partial" if errors and records else "failed" if errors else "complete",
            "retrieved_unix":int(time.time()),"scope":"metadata search only; not exhaustive or full-text verified"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query");p.add_argument("--limit",type=int,default=8)
    p.add_argument("--provider",action="append",choices=PROVIDERS)
    p.add_argument("--allow-network",action="store_true")
    a=p.parse_args()
    if not a.allow_network:
        p.error("explicit --allow-network required; use public search terms only")
    result=discover(a.query,tuple(a.provider or PROVIDERS),a.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(result["status"]=="failed")
if __name__=="__main__":
    raise SystemExit(main())
