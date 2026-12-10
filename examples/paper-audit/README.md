# Worked example

Synthetic values, not real experiment results. The manuscript reports five percentage points, and the CSV contains 0.52 and 0.57.

    python -m scripts.writing.paper_audit examples/paper-audit/audit.json

For a private project, copy the mapping structure and use relative paths within its directory. Freeze each artifact by SHA-256 (macOS: shasum -a 256 filename). Set the exact line range and quote, keyed CSV rows, operation and rounding tolerance. Inputs are ordered new value then baseline. Operations: identity, difference, percentage_points (proportions), relative_percent (positive baseline). Use decimal strings. Update hashes only after inspecting revised files. This checks selected arithmetic and quote presence, not semantic attachment of each number, scientific validity or complete claim coverage. Keep private mappings out of public repositories.
