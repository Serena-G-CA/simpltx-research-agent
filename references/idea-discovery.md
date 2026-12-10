# Literature-first idea discovery

For open-ended topic selection, before locking a question, apply [mechanism-first reasoning](idea-reasoning.md). Learn from [idea reconstruction](idea-reconstruction.md) on separate development cases, not from held-out references:

1. Search relevant top venues live, current year first and preceding two years, using `python -m scripts.research.fresh_literature "public terms" --allow-network` and official proceedings/publishers. Include synonyms, competing methods, negative findings, follow-ups and necessary foundational work. Record all queries, date, scope and failures. Distinguish main track, journal, workshop and preprint.
2. Read closest papers' methods, assumptions, theorem conditions, experiments, limitations and appendices, not only abstracts. Freeze lawfully obtained UTF-8 text, record official publication identity and exact passages with SHA-256. Look for restrictive assumptions, contradictory results, evaluation gaps, theoretical gaps, mechanism failures and cost tradeoffs. Distinguish author-stated limitations from inferred gaps. Future work does not prove novelty.
3. Generate specific mechanisms or theoretical breakthroughs, closest-work differences, falsifiable hypotheses, decisive cheap tests, data/compute needs and failure conditions. Reject trivial combinations; prefer no candidate over a weak one.
4. Challenge every idea in a separate model call. Then execute targeted countersearch with approved public queries, including the proposed mechanism and synonyms, to identify already-solved problems. Narrow or reject defeated ideas. Do not claim exhaustive novelty.
5. Independently inspect entailment and run a small falsification pilot before committing. Keep rejected ideas and negative results.

## Executable tool

Prepare a private packet JSON with topic, target_venue, budget, searched_on (ISO date), queries (public query strings), papers. Each paper contains id, title, venue, year, url (official record), identity (DOI or canonical publication ID), status (main_track/journal/workshop/preprint), top_venue (boolean), checked_on (ISO date), verification_note, path (relative UTF-8 source), sha256 and passages (list of {kind, quote}). Older papers require foundational_reason. Passage kinds: limitation, assumption, negative_result, method, result, evaluation. At least two distinct recent main-track or top-journal papers are required, plus strongest competing sources. The host/operator verifies identity and venue; the tool checks dates and literal source evidence, not authenticity or entailment.

```sh
python scripts/research_cli.py ideas packet.json /private/sources /private/ideas \
  --commands /private/commands.json --allow-model
```

Commands JSON contains author and challenger argv arrays for trusted commands that read a JSON system/user request on stdin and return JSON on stdout. Explicitly authorize transmission; keep private data and outputs outside the repository. Distinct commands do not guarantee independent reviewers. Save requests, responses and ideas.json with exact evidence locations and review verdicts. Targeted countersearch remains a separate authorized task; model-generated queries are not automatically transmitted. The method graph is supplemental, not a novelty detector.

## Evaluation

Freeze literature at a declared cutoff; separate development and held-out paper families. Independently annotate open versus already-solved gaps; avoid future-paper leakage and near duplicates. Compare identical model, tool and compute budgets with/without the workflow. Measure evidence entailment, solved-gap rejection, feasibility, falsifier quality and pilot outcomes. No improved novelty or acceptance claim without real evaluation.
