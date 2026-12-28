"""Offline demo using original synthetic Hebrew engineering glossary entries."""
import json
import os
from html import escape
from io import BytesIO
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

from kabbalah_glossary_text_v5 import clean_print_layout, inspect_pdf, text_signature

FIXTURES = [
    ("עקרונות הנדסה", [
        ("אוטומציה", "ביצוע תהליך חוזר באמצעות תוכנה כדי לשפר עקביות ולצמצם עבודה ידנית. התוצאה נבדקת מול דרישות מוגדרות מראש."),
        ("אימות", "בדיקה שמוודאת כי תוצר מסוים עומד בתנאי הקבלה שנקבעו עבורו. יש לתעד את התוצאה ואת הראיות."),
        ("בדיקת נסיגה", "הרצה חוזרת של בדיקות לאחר שינוי בתוכנה, כדי לזהות פגיעה בהתנהגות שכבר נבדקה בעבר."),
        ("דרישה", "תיאור של צורך או יכולת שהמערכת אמורה לספק. דרישה ברורה מאפשרת תכנון, מימוש ובדיקה."),
    ]),
    ("עקרונות איכות ומידע", [
        ("גיבוב תוכן", "ערך גיבוב מחושב יכול לסייע בזיהוי שינוי בטקסט. כאן מדובר בגיבוב לצורך השוואה, ולא בחתימה קריפטוגרפית המאמתת זהות."),
        ("יומן ביקורת", "רישום מובנה של שלבי ביצוע, תוצאות וחריגות. הרישום מאפשר מעקב אחר התהליך וחקירת תקלות."),
        ("נתונים סינתטיים", "נתונים שנוצרו במיוחד להדגמה או לבדיקה, ללא צורך בהעתקת תוכן ממקור חיצוני."),
        ("שלמות מידע", "שמירה על עקביות הנתונים במהלך עיבוד והמרה. יש להתאים את מנגנון האימות לסוג השינוי שאותו רוצים לזהות."),
    ]),
]


def fixture_html(number, title, entries):
    body = ''.join(
        f'<h4>{escape(heading)}</h4><p>{escape(description)}</p><p>תגים: הדגמה</p>'
        for heading, description in entries
    )
    return f'''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
    <style>body {{ width: 1200px; }} h4 {{ color: purple; }}</style></head><body>
    <h1>מילון הנדסה לדוגמה</h1>
    <p dir="ltr">PROJECT AUTOMATION 2027 | SYNTHETIC DEMONSTRATION</p>
    <p>דף מקור סינתטי {number} מתוך {len(FIXTURES)}. תוכן מקורי שנוצר לצורך בדיקה בלבד.</p>
    <h2>{escape(title)}</h2>{body}</body></html>'''


def main():
    output = Path(__file__).resolve().parent / 'samples'
    output.mkdir(exist_ok=True)
    records = []
    writer = PdfWriter()
    try:
        with sync_playwright() as p:
            options = {'headless': True}
            if os.environ.get('DEMO_CHROMIUM_PATH'):
                options['executable_path'] = os.environ['DEMO_CHROMIUM_PATH']
            browser = p.chromium.launch(**options)
            try:
                page = browser.new_page(viewport={'width': 680, 'height': 1000})
                page.route('**/*', lambda route: route.abort())
                for number, (title, entries) in enumerate(FIXTURES, 1):
                    page.emulate_media(media='screen')
                    page.set_content(fixture_html(number, title, entries))
                    headings = page.locator('h4').all_inner_texts()
                    assert headings == [heading for heading, _ in entries]
                    before = text_signature(page)
                    after = clean_print_layout(page)
                    assert before == after
                    assert page.locator('h4').all_inner_texts() == headings
                    raw = page.pdf(format='A4', scale=1, print_background=True, prefer_css_page_size=True)
                    reader = PdfReader(BytesIO(raw))
                    kept, empty, textless, tags = inspect_pdf(reader)
                    if tags != len(entries):
                        raise RuntimeError(f'Fixture {number}: expected {len(entries)} tags, found {tags}')
                    writer.append(reader, pages=kept)
                    records.append({'fixture': number, 'entries': len(entries), 'dom_hash_before': before,
                                    'dom_hash_after': after, 'dom_hashes_match': before == after,
                                    'pdf_pages': len(reader.pages), 'retained_pages': len(kept),
                                    'removed_empty_pages': empty, 'retained_textless_pages': textless,
                                    'pdf_source_tags': tags})
            finally:
                browser.close()
        writer.add_metadata({'/Title': 'Synthetic Hebrew Engineering Glossary', '/Subject': 'Offline V5 helper-function demonstration'})
        with (output / 'synthetic-glossary-demo.pdf').open('wb') as file:
            writer.write(file)
        audit = {'scope': 'Offline synthetic fixtures using V5 helper functions; not the live extraction main workflow.',
                 'fixture_count': len(records), 'total_entries': sum(r['entries'] for r in records),
                 'total_pdf_pages': len(writer.pages), 'total_pdf_source_tags': sum(r['pdf_source_tags'] for r in records),
                 'records': records}
        (output / 'demo-audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
        print(f"{audit['fixture_count']} fixtures | {audit['total_entries']} entries | {audit['total_pdf_pages']} PDF pages | {audit['total_pdf_source_tags']} tags")
    finally:
        writer.close()


if __name__ == '__main__':
    main()
