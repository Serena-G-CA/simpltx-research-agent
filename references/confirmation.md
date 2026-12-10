# Frozen confirmation designs

Before accessing confirmation outcomes, prepare a JSON object with candidate_sha256, dataset_sha256, alpha and comparisons. Each named comparison specifies units (unique independent unit IDs), direction (min or max) and a nonnegative margin.

Run:

    python scripts/research_cli.py confirmation freeze design.json > frozen.json

Record design_sha256 in an independently timestamped private record before accessing outcomes. Prepare observed.json with candidate_sha256, dataset_sha256 and comparisons mapping each name to rows with unit, baseline and candidate.

    python scripts/research_cli.py confirmation confirm frozen.json observed.json --expected-sha RECORDED_HASH

The command rejects changed designs, artifact identifiers, omitted or duplicate units and changes to the comparison family. It reports exact one-sided sign tests with Holm adjustment. It does not validate that claimed hashes correspond to actual files, prove preregistration chronology, enforce single use, establish independent sampling, or estimate mean effects. Verify artifact hashes independently and retain all failed or missing runs; do not silently drop units. A failed design check blocks the confirmatory claim.
