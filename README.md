
# Kabbalah Glossary Extraction Engine
[![Python Automated Tests](https://github.com/shalom2012/kabbalah-glossary-extraction-engine/actions/workflows/python-tests.yml/badge.svg)](https://github.com/shalom2012/kabbalah-glossary-extraction-engine/actions/workflows/python-tests.yml)

## Project Overview

Python automation solution designed to transform a large, paginated Hebrew online glossary into a consolidated, structured and readable PDF document.

The project demonstrates end-to-end automation engineering, browser automation, document processing, data integrity validation and evidence-based quality assurance.

## Engineering Objectives

- Automate repetitive document extraction.
- Preserve original textual content.
- Support Hebrew right-to-left (RTL) formatting.
- Generate a consolidated PDF document.
- Detect incomplete or duplicated source pages.
- Validate text integrity during layout transformation.
- Produce structured audit evidence.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core automation and orchestration |
| Playwright | Browser automation |
| Chromium | Browser rendering and PDF generation |
| pypdf | PDF inspection and consolidation |
| SHA-256 | DOM text integrity verification |
| JSON | Structured audit reporting |
| HTML and CSS | Document layout transformation |
| Git and GitHub | Source code version control |

## System Architecture

The automation pipeline consists of eight processing stages:

1. Source URL generation and pagination
2. Automated browser navigation
3. Source content and heading validation
4. HTML and CSS layout transformation
5. SHA-256 text integrity verification
6. Individual PDF generation
7. PDF inspection and consolidation
8. Structured audit reporting

## Recorded Execution Results

| Metric | Result |
|---|---:|
| Source pages processed | 51 |
| Detected glossary entries | 2,547 |
| Distinct glossary headings | 2,133 |
| Final PDF pages | 771 |
| Implementation version | V5 |

These metrics represent a previously recorded project execution.

## Quality Assurance

The implementation incorporates:

- HTTP response and redirect validation
- Source page coverage verification
- Heading count validation
- Duplicate page sequence detection
- First and last entry verification
- SHA-256 comparison before and after layout transformation
- Conservative empty-page detection
- PDF source tag count reconciliation
- Exception handling
- JSON audit trail generation

## Engineering Methodology

The project follows a purpose-driven engineering approach:

1. Define the problem and desired outcome.
2. Establish functional and quality requirements.
3. Design the automation solution.
4. Implement using Python and Playwright.
5. Execute and inspect results.
6. Identify defects and refine the implementation.
7. Validate the final deliverable.



## Current Limitations

- Source-specific extraction logic.
- Dependent on the current website structure.
- DOM integrity verification does not establish complete word-for-word PDF fidelity.
- Independent automated test suite planned.
- Continuous integration pipeline planned.

## Responsible Use

Execute the extraction only when authorised by the content owner or applicable permissions.

The extracted third-party glossary is not included in the public portfolio unless redistribution permission is established.

## Future Development

- Configurable extraction engine
- Automated testing with pytest
- Synthetic test datasets
- GitHub Actions CI/CD
- Enhanced logging and monitoring
- Modular solution architecture
- Support for additional document sources

## Author

Aviad Sar-Shalom

Melbourne, Australia

Professional Portfolio | PROJECT AUTOMATION 2027

Focus areas:

- Test Automation Engineering
- Python Automation
- Data and Document Engineering
- Quality Assurance
- Cyber Security and Governance
