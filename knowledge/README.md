# Research knowledge catalog

The five broad orientation cards remain available through `python -m scripts.research.research_knowledge --orientation QUERY`. The method catalog contains 24 focused cards across five domains and 34 directed methodological relationships. Each card separates a method statement, assumptions, decisive checks, failure modes and an original-source pointer. Guidance is authored synthesis, not a quotation or a formally verified theorem.

```sh
python -m scripts.research.knowledge_graph --verify
python -m scripts.research.knowledge_graph "learn then test risk control"
python -m scripts.research.knowledge_graph "控制屏障 安全滤波" --domain control
python -m scripts.research.research_knowledge "optional stopping block bootstrap" --budget 3000
```

The graph expands only outgoing relations from direct lexical matches, prioritizing checks and distinctions over complementary methods. Related cards may cross domains. It returns explicit links and rationales; no transitive theorem inference is performed. The graph budget counts compact serialized direct cards, related cards and relations, excluding metadata and pretty-print whitespace. The earlier search API remains unchanged.

| Relation | Interpretation |
| --- | --- |
| requires_check | Investigate an additional methodological condition, not a universal prerequisite |
| distinguish | Do not conflate two claims or guarantees |
| extends_under_conditions | A related method addresses a specified extension under additional assumptions |
| complements | A useful supporting analysis, not a logical implication |

For new entries provide a stable ID, domain, specific aliases, title, primary reference URL, source locator/status, method statement, assumptions, decisive check and pitfall. For edges provide existing endpoints, typed relation, rationale and status. Verify original sources before quoting or using exact theorem assumptions. References are pointers, not a full-text corpus; no live literature synchronization or semantic embeddings. Keep unpublished research outside this public catalog. Tests exercise retrieval, schema and graph consistency, not scientific truth or model improvement.
