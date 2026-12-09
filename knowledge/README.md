# Research knowledge catalog

The five broad orientation cards remain available through scripts/knowledge.py. The method catalog adds twelve focused, bilingual-searchable cards. Each separates a method statement, assumptions, decisive checks, failure modes and an original-source pointer. Guidance is authored synthesis, not a quotation or a formally verified theorem.

```sh
python scripts/research_knowledge.py "learn then test risk control"
python scripts/research_knowledge.py "控制屏障 安全滤波" --domain control
python scripts/research_knowledge.py "optional stopping block bootstrap" --budget 3000
```

Matching uses normalized phrase tags, deterministic ranking, optional domain filtering and a serialized-card character budget. No match returns no cards. This is lexical retrieval, not semantic embeddings or a live literature index. Budget applies to individual compact JSON card lengths, not total formatted output or model tokens.

For each new entry provide a stable ID, domain, specific aliases, title, primary reference URL, source locator/status, method statement, assumptions, decisive check and pitfall. Verify the original source before quoting or using exact theorem assumptions. Keep unpublished papers and private evidence outside this public catalog. Tests exercise retrieval, schema and scope, not scientific correctness or model improvement.
