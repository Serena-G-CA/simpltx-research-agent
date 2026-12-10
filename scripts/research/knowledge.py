"""Deterministic keyword retrieval of curated local knowledge cards."""
import argparse
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def retrieve(query, limit=3, root=ROOT):
    if not isinstance(query, str) or not query.strip() or type(limit) is not int or not 1 <= limit <= 5:
        raise ValueError("nonempty query and limit 1..5 required")
    root = root.resolve()
    index = json.loads((root / "knowledge/index.json").read_text(encoding="utf-8"))
    q = query.casefold()
    ranked = []
    import re
    for row in index:
        score = sum(bool(re.search(r"(?<!\w)" + re.escape(tag.casefold()) + r"(?!\w)", q)) if tag.isascii() else tag in q for tag in row["tags"])
        if score:
            path = (root / row["path"]).resolve()
            if not path.is_relative_to(root / "knowledge"):
                raise ValueError("knowledge path escape")
            ranked.append((score, row["id"], path))
    return [{"id": key, "score": score, "content": path.read_text(encoding="utf-8")}
            for score, key, path in sorted(ranked, key=lambda x: (-x[0], x[1]))[:limit]]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query")
    p.add_argument("--limit", type=int, default=3)
    a = p.parse_args()
    print(json.dumps(retrieve(a.query, a.limit), ensure_ascii=False, indent=2))
if __name__ == "__main__":
    main()
