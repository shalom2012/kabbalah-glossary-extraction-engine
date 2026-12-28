# Demonstration Outputs

This directory contains an offline demonstration of
the V5 document processing engine using original
synthetic Hebrew engineering glossary content.

## Demonstration Files

- [Generated PDF](synthetic-glossary-demo.pdf)
- [JSON Audit Evidence](demo-audit.json)

## Execution Results

- Synthetic source pages: 2
- Glossary entries: 8
- Generated PDF pages: 2
- Matching DOM text hashes: 2 of 2
- PDF source tags: 8
- Empty pages removed: 0

## Reproduce the Demonstration

From the repository root, install the project
dependencies and Chromium as documented in the
main README.

Execute:

    python generate_demo.py

The demonstration runs without accessing the
original glossary website.

## Scope

The demonstration exercises the V5 layout
transformation, text integrity verification,
PDF inspection and consolidation functions.

It does not represent a full end-to-end test
of the original website extraction workflow.

No third-party glossary entries are included.
