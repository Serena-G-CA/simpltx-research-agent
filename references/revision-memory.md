# Working across paper versions

Keep the project in a private directory. The object of memory is the scientific state, not a summary of assistant activity.

At the start, record the exact manuscript version, the central claim, the evidence supporting it, and the highest-priority open objections. Read the actual relevant sections. For a long paper, select ranges by file and line number in a context selection (templates/context-selection.json); build a local JSON pack:

    python -m scripts.writing.context_pack build /path/to/paper selection.json context.json
    python -m scripts.writing.context_pack verify /path/to/paper context.json

Each excerpt retains the full source-file SHA-256, exact line interval and text. A changed hash requires renewed inspection; a matching hash does not prove that all relevant content was read. Only explicitly chosen UTF-8 text files are collected, and no network calls are made. Review the selection for unpublished or sensitive information before sharing. This tool cannot redact arbitrary confidential content. PDFs, images, large raw datasets and dynamic LaTeX macros need separate inspection.

For serious revisions, retain stable issue IDs in a JSON ledger (templates/issues.json). Keep all prior findings, even resolved ones. Record a concrete disposition and current evidence for closure. Compare two ledger versions:

    python -m scripts.writing.revision_check /path/to/paper previous.json current.json

RESOLVED entries require a new or changed evidence reference when an earlier issue was unresolved, plus a precise quote, line locator and hash of each current artifact. Reopening a resolved issue is allowed and necessary when evidence no longer supports closure. An unchanged resolved issue must still have valid current evidence. The checker detects omitted issues, invalid closure metadata and stale evidence; it cannot judge whether a repair is scientifically adequate. Read the actual changed proof or result before accepting closure.

When no local filesystem is available, keep the same information in a compact text handoff. Record what was inspected and what remains unread. Do not carry forward an old acceptance estimate as evidence.
