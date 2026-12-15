"""Local, deterministic lexical retrieval over the attributed figure atlas."""
import json
import re
from importlib.resources import files

def load_atlas():
    data = json.loads(files("paperfig").joinpath("atlas.json").read_text(encoding="utf-8"))
    return data["cases"]

def search_atlas(query="", limit=5):
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    tokens = set(re.findall(r"[\w]+",query.casefold()))
    results = []
    for case in load_atlas():
        terms = set(re.findall(r"[\w]+"," ".join(case[k] for k in ("title","domain","venue","topology")).casefold()))
        details = set(re.findall(r"[\w]+"," ".join(case[k] for k in ("lesson","caveat")).casefold()))
        score = 3*len(tokens & terms) + len(tokens & details)
        if score or not tokens:
            results.append(dict(case,score=score))
    return sorted(results,key=lambda x:(-x["score"],x["title"].casefold()))[:limit]
