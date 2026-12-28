"""LAB MODE 01: authorized glossary export, version 5: text-only full export.
Run only if authorized to copy the glossary.
Preserve the validated V3 layout and exclude only demonstrably empty PDF pages.
No authentication bypass; do not expand scope without permission to copy the material.
"""
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode
import hashlib
import json
import time

from playwright.sync_api import sync_playwright
from pypdf import PdfWriter, PdfReader

SOURCE_PAGES = 51
EXPECTED_SOURCE_PAGES = 51
ENTRIES_PER_PAGE = 50
EXPECTED_FIRST = "א' דמילוי ה' שצורתה יו\"ד"
EXPECTED_LAST = "תרדמה"
PRINT_URL = "https://kab4u.ashlagbaroch.org/mod/glossary/print.php"
PRINT_CSS = """
@page { size: A4; margin: 15mm; }
html, body { margin: 0; padding: 0; width: auto; min-width: 0;
  max-width: 100%; direction: rtl; overflow: visible; }
body { font-family: Arial, 'Noto Sans Hebrew', sans-serif;
  font-size: 11pt; line-height: 1.45; color: #171717; text-align: right; }
* { box-sizing: border-box; min-width: 0; overflow-wrap: anywhere; }
table { width: 100%; max-width: 100%; border-collapse: collapse;
  table-layout: fixed; break-inside: auto; }
tr, td, th, div { max-width: 100%; white-space: normal;
  overflow: visible; break-inside: auto; }
td, th { vertical-align: top; padding: 2px; }
p { margin: 0 0 0.55em; orphans: 2; widows: 2; }
h4 { font-size: 14pt; margin: 0.8em 0 0.25em; break-after: avoid; }
h1, h2, h3 { break-after: avoid; }
img, svg, picture, canvas, video, iframe { display: none !important; }
a { color: #17556a; text-decoration: none; }
@media print { a[href="#maincontent"], a[href="#main-content"], a[onclick*="print"], button[onclick*="print"] { display: none !important; } }
"""


def build_url(index):
    return PRINT_URL + "?" + urlencode({
        "hook": "ALL", "id": 1, "mode": "", "offset": index * ENTRIES_PER_PAGE,
        "pagelimit": ENTRIES_PER_PAGE, "sortkey": "", "sortorder": "",
    })


def text_signature(page):
    # Ignore style and script contents; retain the document's actual text nodes.
    text = page.evaluate("""() => {
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        const parts = [];
        while (walker.nextNode()) {
            const n = walker.currentNode;
            if (!n.parentElement.closest('script, style, noscript')) parts.push(n.nodeValue);
        }
        return parts.join(' ').replace(/\\s+/g, ' ').trim();
    }""")
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def clean_print_layout(page):
    before = text_signature(page)
    # Preserve the DOM, but discard old Moodle layout instructions.
    page.evaluate("""() => {
        document.querySelectorAll('style, link[rel~="stylesheet"]').forEach(e => e.remove());
        for (const e of [document.documentElement, document.body, ...document.body.querySelectorAll('*')]) {
            e.removeAttribute('style');
            if (!e.matches('img, svg, svg *')) {
                for (const attr of ['width', 'height', 'nowrap', 'cellpadding', 'cellspacing', 'border']) {
                    e.removeAttribute(attr);
                }
            }
        }
    }""")
    page.add_style_tag(content=PRINT_CSS)
    page.emulate_media(media='print')
    page.evaluate('document.fonts.ready')
    after = text_signature(page)
    if before != after:
        raise RuntimeError('Text changed during layout transformation')
    return after



def inspect_pdf(reader):
    """Return page diagnostics, retaining anything not demonstrably empty."""
    retained, empty, textless_retained = [], [], []
    tag_count = 0
    for index, pdf_page in enumerate(reader.pages):
        text = pdf_page.extract_text() or ''
        tag_count += text.count('תגים')
        content = pdf_page.get_contents()
        # Conservative: remove only pages with no text, no content operators,
        # and no annotations. A textless image/diagram is not a blank page.
        is_empty = (not text.strip() and
                    (content is None or not content.operations) and
                    not pdf_page.get('/Annots'))
        if is_empty:
            empty.append(index + 1)
        else:
            retained.append(index)
            if not text.strip():
                textless_retained.append(index + 1)
    if not retained:
        raise RuntimeError('PDF has no retained pages')
    return retained, empty, textless_retained, tag_count


def main():
    if SOURCE_PAGES not in range(1, EXPECTED_SOURCE_PAGES + 1):
        raise ValueError('Invalid SOURCE_PAGES')
    output = Path(__file__).resolve().parent / 'glossary_output' / datetime.now().strftime('%Y%m%d_%H%M%S')
    output.mkdir(parents=True, exist_ok=False)
    records, signatures = [], set()
    writer = PdfWriter()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            # A4 minus 15 mm on each side is approximately 680 CSS pixels.
            page = browser.new_page(viewport={'width': 680, 'height': 1000})
            # Do not request images; preserve text and original source labels.
            page.route('**/*', lambda route: route.abort() if route.request.resource_type == 'image' else route.continue_())
            try:
                for index in range(SOURCE_PAGES):
                    number = index + 1
                    url = build_url(index)
                    print(f'Opening source page {number}/{SOURCE_PAGES}', flush=True)
                    page.emulate_media(media='screen')
                    response = page.goto(url, wait_until='load', timeout=90000)
                    if response is None or not response.ok or '/mod/glossary/print.php' not in page.url:
                        raise RuntimeError(f'Unexpected HTTP response or redirect on page {number}')
                    headings = [s.strip() for s in page.locator('h4').all_inner_texts()]
                    if not headings or not all(headings) or len(headings) > ENTRIES_PER_PAGE:
                        raise RuntimeError(f'Invalid heading count/content on page {number}')
                    if number != EXPECTED_SOURCE_PAGES and len(headings) != ENTRIES_PER_PAGE:
                        raise RuntimeError(f'Expected {ENTRIES_PER_PAGE} headings, got {len(headings)}')
                    signature = hashlib.sha256(json.dumps(headings, ensure_ascii=False).encode('utf-8')).hexdigest()
                    if signature in signatures:
                        raise RuntimeError('Repeated page heading sequence')
                    signatures.add(signature)
                    if number == 1 and headings[0] != EXPECTED_FIRST:
                        raise RuntimeError(f'Unexpected first heading: {headings[0]!r}')
                    if number == EXPECTED_SOURCE_PAGES and headings[-1] != EXPECTED_LAST:
                        raise RuntimeError(f'Unexpected final heading: {headings[-1]!r}')
                    text_hash = clean_print_layout(page)
                    if [s.strip() for s in page.locator('h4').all_inner_texts()] != headings:
                        raise RuntimeError('Heading sequence changed during layout transformation')
                    layout = page.evaluate("""() => ({viewport_width: innerWidth,
                        document_width: document.documentElement.scrollWidth,
                        body_width: document.body.scrollWidth,
                        leftmost_element: Math.min(0, ...Array.from(document.body.querySelectorAll('h4,p,td')).map(e => e.getBoundingClientRect().left))})""")
                    part = output / f'source_{number:02d}.pdf'
                    page.pdf(path=part, format='A4', scale=1, print_background=True, prefer_css_page_size=True)
                    reader = PdfReader(str(part))
                    kept, empty_pages, textless_retained, tag_count = inspect_pdf(reader)
                    writer.append(str(part), pages=kept)
                    if tag_count != len(headings):
                        print(f'WARNING: {tag_count} PDF source tags vs {len(headings)} headings; inspect source structure.', flush=True)
                    record = {'source_page': number, 'url': url, 'entry_count': len(headings),
                              'headings': headings, 'images_excluded_by_design': True, 'layout': layout,
                              'dom_text_sha256': text_hash, 'dom_text_unchanged': True,
                              'pdf_pages': len(reader.pages), 'retained_pdf_pages': len(kept),
                              'removed_empty_pages': empty_pages, 'retained_textless_pages': textless_retained,
                              'pdf_source_tag_count': tag_count}
                    records.append(record)
                    (output / 'audit.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
                    print(f'Page {number}: {len(headings)} entries | PDF pages: {len(reader.pages)}', flush=True)
                    print(f'Layout: {layout} | empty pages removed: {empty_pages} | textless pages retained: {textless_retained}', flush=True)
                    print(f'PDF source tags: {tag_count} | retained PDF pages: {len(kept)}', flush=True)
                    if number == 1:
                        page.screenshot(path=output / 'first_page.png', full_page=False)
                    if number != SOURCE_PAGES:
                        time.sleep(2)
            finally:
                browser.close()
        if len(records) != SOURCE_PAGES:
            raise RuntimeError('Incomplete source page coverage')
        if any(r['pdf_source_tag_count'] != r['entry_count'] for r in records):
            raise RuntimeError('PDF source tag counts differ from DOM counts; inspect partial output')
        name = 'glossary_text_full_v5.pdf' if SOURCE_PAGES == EXPECTED_SOURCE_PAGES else 'glossary_text_pilot_v5.pdf'
        destination = output / name
        with destination.open('wb') as stream:
            writer.write(stream)
        print(f'Source pages processed: {len(records)}')
        print(f'Total detected glossary headings: {sum(r["entry_count"] for r in records)}')
        print(f'PDF pages: {len(writer.pages)}')
        print(f'Total empty pages removed: {sum(len(r["removed_empty_pages"]) for r in records)}')
        print(f'Total PDF source tags: {sum(r["pdf_source_tag_count"] for r in records)}')
        print('Images excluded by design')
        print(f'First entry: {records[0]["headings"][0]}')
        print(f'Last entry: {records[-1]["headings"][-1]}')
        print(f'PDF: {destination}')
        print('Inspect PDF margins, text completeness and final entry before acceptance.')
    except Exception as error:
        print(f'STOPPED: {error}\nPartial output: {output}')
        raise
    finally:
        writer.close()


if __name__ == '__main__':
    main()
