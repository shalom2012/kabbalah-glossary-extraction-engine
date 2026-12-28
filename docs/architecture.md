
# System Architecture

## Kabbalah Glossary Extraction Engine V5

## 1. Architectural Overview

The system implements a sequential document extraction
and transformation pipeline using Python, Playwright,
Chromium and pypdf.

Its primary purpose is to transform a paginated Hebrew
online glossary into a consolidated PDF while preserving
text integrity and generating structured audit evidence.

## 2. Logical Architecture

    Online Hebrew Glossary
              ↓
    URL Generation and Pagination
              ↓
    Playwright Browser Automation
              ↓
    Source Content Validation
              ↓
    DOM and CSS Transformation
              ↓
    SHA-256 Integrity Verification
              ↓
    Individual PDF Generation
              ↓
    PDF Inspection and Consolidation
              ↓
    Final PDF and JSON Audit Evidence

## 3. System Components

### 3.1 Python Orchestration Engine

Responsibilities:

- Manage the automation lifecycle.
- Generate paginated source URLs.
- Control sequential processing.
- Manage output directories.
- Coordinate validation and document generation.
- Handle execution exceptions.

### 3.2 Browser Automation Engine

Technology: Playwright and Chromium.

Responsibilities:

- Navigate to source pages.
- Validate HTTP responses and redirects.
- Retrieve document content.
- Inspect HTML elements.
- Exclude image requests.
- Render PDF documents.

### 3.3 Content Validation Engine

Responsibilities:

- Validate source page coverage.
- Validate glossary heading counts.
- Detect repeated heading sequences.
- Verify expected first and last glossary entries.
- Identify unexpected source responses.

### 3.4 Document Transformation Engine

Responsibilities:

- Remove conflicting source layout instructions.
- Apply custom CSS formatting.
- Support Hebrew right-to-left text.
- Establish A4 page dimensions and margins.
- Improve text wrapping and document readability.
- Exclude images by design.

### 3.5 Data Integrity Engine

Technology: SHA-256 cryptographic hashing.

Responsibilities:

- Calculate a normalized DOM text signature.
- Apply document layout transformations.
- Recalculate the text signature.
- Compare the original and transformed signatures.
- Stop execution if a text mismatch is detected.

This mechanism validates DOM text consistency during
layout transformation. It does not independently prove
complete textual fidelity in the resulting PDF.

### 3.6 PDF Processing Engine

Technology: Chromium and pypdf.

Responsibilities:

- Generate individual source-page PDF documents.
- Inspect generated PDF pages.
- Identify demonstrably empty pages.
- Preserve textless pages containing other content.
- Reconcile PDF source-tag counts with heading counts.
- Consolidate retained pages into a final PDF.

### 3.7 Audit and Evidence Engine

Technology: JSON.

Responsibilities:

- Record source page URLs.
- Record detected glossary headings.
- Store DOM text signatures.
- Record layout diagnostics.
- Record generated and retained PDF page counts.
- Record removed empty pages.
- Record source-tag counts.
- Preserve processing evidence for investigation.

## 4. Source Code Mapping

The current implementation is contained in:

    kabbalah_glossary_text_v5.py

### build_url()

Generates source URLs using pagination parameters.

### text_signature()

Calculates a SHA-256 hash of normalized DOM text.

### clean_print_layout()

Transforms document styling and verifies that the
normalized DOM text signature remains unchanged.

### inspect_pdf()

Inspects PDF content, identifies demonstrably empty
pages and counts source tags.

### main()

Coordinates browser automation, validation, PDF
generation, consolidation and audit reporting.

## 5. Execution and Data Flow

1. Initialize configuration and output directories.
2. Launch the Chromium browser.
3. Generate the next source URL.
4. Retrieve the source document.
5. Validate HTTP responses and source headings.
6. Calculate the original DOM text signature.
7. Apply document layout transformations.
8. Verify the transformed DOM text signature.
9. Generate an individual PDF.
10. Inspect and retain qualifying PDF pages.
11. Update the JSON audit trail.
12. Repeat until source processing is complete.
13. Validate overall coverage and source-tag counts.
14. Write the consolidated PDF.
15. Perform final manual acceptance checks.

## 6. Recorded Execution Results

- Source pages processed: 51
- Detected glossary entries: 2,547
- Distinct glossary headings: 2,133
- Consolidated PDF pages: 771
- Implementation version: V5

These figures represent a previously recorded execution.

## 7. Quality Assurance Architecture

The system incorporates runtime validation checkpoints
throughout its execution pipeline.

Critical validation failures stop execution rather than
silently accepting potentially incorrect results.

A dedicated automated regression test suite remains
a future development objective.

## 8. Security and Responsible Use

- Execute only with appropriate copying authorization.
- Do not bypass authentication or access restrictions.
- Maintain the authorized extraction scope.
- Avoid publishing unauthorized third-party content.
- Review audit files and screenshots before publication.

## 9. Current Architectural Limitations

- Source-specific extraction logic.
- Single-script implementation.
- Sequential source processing.
- Dependence on external website structure.
- No dedicated automated regression test suite.
- No independent word-for-word PDF validation.
- No continuous integration pipeline yet.

## 10. Future Architecture Roadmap

- Modular Python package structure.
- Configurable extraction parameters.
- Synthetic test datasets.
- Pytest automated testing framework.
- GitHub Actions continuous integration.
- Enhanced structured logging.
- Reusable document processing components.
- Independent content verification mechanisms.

## 11. Engineering Classification

This project demonstrates capabilities across:

- Browser Automation Engineering
- Document Automation Engineering
- Data Integrity Engineering
- Quality Assurance Engineering
- Evidence-Based Solution Engineering
- Python Software Development

PROJECT AUTOMATION 2027
