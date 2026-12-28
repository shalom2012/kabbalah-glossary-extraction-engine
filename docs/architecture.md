# System Architecture

Kabbalah Glossary Extraction Engine V5 | PROJECT AUTOMATION 2027

## 1. Architectural Overview

The system is a sequential Python document extraction and transformation pipeline. It uses Playwright and Chromium to retrieve and render authorized Hebrew glossary pages, pypdf to inspect and consolidate PDF documents, and JSON to record audit evidence. The architectural components below are logical responsibilities within a single Python script, not separate deployed services.

## 2. System Architecture Diagram

```mermaid
flowchart TD
    A[Python orchestration - main] --> B[URL generation and pagination]
    B --> C[Playwright and Chromium]
    S[Authorized online glossary] --> C
    C --> D[HTTP and heading validation]
    D --> E[Calculate normalized DOM text hash]
    E --> F[Apply Hebrew RTL print layout]
    F --> G{DOM hash and heading sequence unchanged?}
    G -->|No| X[Stop and report error]
    G -->|Yes| H[Render individual PDF]
    H --> I[Inspect pages using pypdf]
    I --> J[Append retained pages to PDF writer]
    I --> K[Write per-source audit records]
    J --> L{All configured source pages processed?}
    K --> L
    L -->|No| B
    L -->|Yes| M{Coverage and tag counts valid?}
    M -->|No| X
    M -->|Yes| N[Write consolidated PDF]
    N --> O[Manual acceptance review]
    K --> P[(audit.json)]
    H --> Q[Individual PDF files]
    N --> R[Final PDF document]
```

Other critical validation errors, including unexpected HTTP responses, invalid headings and repeated heading sequences, also stop execution. Partial output may remain available for diagnosis. The diagram shows logical control and data flow; the source code is the authoritative implementation.

## 3. Component Responsibilities and Source Code Mapping

| Component | Implementation | Responsibility |
|---|---|---|
| Orchestration | `main()` | Initialize timestamped output directory, launch browser, coordinate sequential processing, validate overall coverage and write final PDF |
| Pagination | `build_url(index)` | Construct source URLs using page offsets and page limits |
| Browser automation | Playwright and Chromium in `main()` | Navigate to pages, reject unexpected responses, block image requests and render PDFs |
| Content validation | `main()` | Validate heading counts, reject repeated page sequences and check expected first and last entries |
| Text integrity | `text_signature(page)` | Normalize DOM text and calculate its SHA-256 hash |
| Layout transformation | `clean_print_layout(page)` and `PRINT_CSS` | Remove conflicting styles, apply A4 and Hebrew RTL formatting and reject changes to normalized DOM text |
| PDF inspection | `inspect_pdf(reader)` | Retain pages unless demonstrably empty, record textless retained pages and count source tags |
| Consolidation | `PdfWriter` in `main()` | Append retained pages and write final document after aggregate validation |
| Audit and evidence | JSON records in `main()` | Record headings, URLs, hashes, layout diagnostics, page counts and source-tag counts; update audit.json after each processed source page |

## 4. Data and Output Architecture

The configured full extraction covers 51 source pages, with a page limit of 50 glossary headings per source page. Each run creates a timestamped directory under `glossary_output/`.

```text
glossary_output/
    YYYYMMDD_HHMMSS/
        source_01.pdf
        source_02.pdf
        ...
        audit.json
        first_page.png
        glossary_text_full_v5.pdf
```

The first-page screenshot is saved after the first source page is processed. Layout diagnostics are fields inside the audit records rather than a separate diagnostics file. Images are excluded by design. A pilot run uses a different final PDF filename. Generated documents, screenshots and raw audit records may contain third-party material and must be reviewed before sharing.

## 5. Quality Assurance Architecture

| Control | Expected behavior |
|---|---|
| HTTP and redirect validation | Reject unexpected responses or redirects |
| Heading count validation | Reject empty, invalid or unexpected heading counts |
| Heading sequence signatures | Detect repeated source-page heading sequences |
| Boundary validation | Check the expected first and final glossary headings where applicable |
| DOM text integrity | Stop if the normalized text hash changes during layout transformation |
| Heading sequence comparison | Stop if headings change during layout transformation |
| Empty-page detection | Remove only pages with no text, no content operations and no annotations |
| Source-tag reconciliation | Compare PDF source-tag counts with DOM heading counts and stop before writing the final PDF if mismatched |
| Overall coverage | Require the configured number of source pages to be processed |

DOM hashes establish normalized DOM text consistency across layout transformation, not independent word-for-word fidelity of the rendered PDF. Layout measurements are recorded for inspection; the code does not automatically reject all layout defects. Manual acceptance checks remain necessary.

## 6. Automated Testing and Continuous Integration

```mermaid
flowchart TD
    A[Push to main or pull request targeting main or manual trigger] --> B[GitHub Actions]
    B --> C[Checkout repository on Linux runner]
    C --> D[Set up Python 3.13]
    D --> E[Install runtime and development dependencies]
    E --> F[Execute pytest]
    F --> G{Tests pass?}
    G -->|Yes| H[Successful CI status]
    G -->|No| I[Failed CI status and diagnostic logs]
```

The initial pytest suite uses controlled data and mocks to check pagination, SHA-256 hashing, changed text signatures, rejection of blank PDFs and retention of textless content. It does not require the live glossary website or a running Chromium browser.

The first GitHub Actions execution on 28 December 2026 recorded seven passing tests in 0.68 seconds. The 100% pass rate applies only to those seven test cases and is not a measure of code coverage or full application correctness.

- [Automated test suite](../tests/test_glossary.py)
- [Test execution report](test-execution.md)
- [CI workflow](../.github/workflows/python-tests.yml)

## 7. Recorded Extraction Results

| Metric | Previously recorded result |
|---|---:|
| Source pages processed | 51 |
| Detected glossary headings | 2,547 |
| Distinct headings | 2,133 |
| Consolidated PDF pages | 771 |
| Implementation | V5 |

These extraction figures are historical project results, not measurements from the CI test run. The current CI pipeline does not reproduce or independently validate the full extraction.

## 8. Security and Responsible Use

- Execute full extraction only with appropriate copying authorization.
- Do not bypass authentication or access restrictions.
- Maintain authorized extraction scope.
- Do not publish third-party glossary text or raw outputs without appropriate redistribution permission.
- Review repository contents, history, audit files, screenshots and logs before public publication.
- Prefer synthetic data for public demonstration and automated testing.

## 9. Current Limitations and Future Architecture

The current V5 implementation is source-specific, sequential and contained in a single script. Its dependencies are currently listed without exact version pins. Initial automated tests and GitHub Actions CI are implemented, but broader regression coverage, actual browser integration tests and independent PDF content validation remain planned.

Future improvements include a modular Python package, configurable extraction parameters, synthetic HTML fixtures, expanded pytest coverage, enhanced structured logging, dependency version pinning, release automation and reusable document processing components.

## 10. Engineering Methodology

This project follows an iterative, AI-assisted engineering workflow: purpose definition, requirements, architecture, implementation, practical execution, defect investigation, refinement and evidence-based verification. The diagrams document the current implementation and CI design rather than claiming that proposed future features have already been delivered.

[Return to project README](../README.md)
