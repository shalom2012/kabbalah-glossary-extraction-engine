import hashlib
from io import BytesIO
from unittest.mock import Mock
from urllib.parse import parse_qs, urlparse

import pytest
from pypdf import PdfReader, PdfWriter

from kabbalah_glossary_text_v5 import (
    build_url,
    inspect_pdf,
    text_signature,
)


@pytest.mark.parametrize("index, expected_offset", [
    (0, "0"),
    (1, "50"),
    (50, "2500"),
])
def test_build_url_pagination(index, expected_offset):
    query = parse_qs(urlparse(build_url(index)).query)
    assert query["offset"] == [expected_offset]
    assert query["pagelimit"] == ["50"]


def test_text_signature_matches_sha256():
    page = Mock()
    page.evaluate.return_value = "Synthetic glossary entry"

    expected = hashlib.sha256(
        b"Synthetic glossary entry"
    ).hexdigest()

    assert text_signature(page) == expected


def test_text_signature_changes_when_text_changes():
    page = Mock()
    page.evaluate.side_effect = [
        "Original text", "Changed text"
    ]

    assert text_signature(page) != text_signature(page)


def test_inspect_pdf_rejects_blank_only_document():
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)

    buffer = BytesIO()
    writer.write(buffer)
    buffer.seek(0)

    with pytest.raises(
        RuntimeError, match="no retained pages"
    ):
        inspect_pdf(PdfReader(buffer))


def test_inspect_pdf_retains_textless_content():
    page = Mock()
    page.extract_text.return_value = ""
    page.get_contents.return_value.operations = [
        (None, b"q")
    ]

    reader = Mock()
    reader.pages = [page]

    retained, empty, textless, tags = inspect_pdf(reader)

    assert retained == [0]
    assert empty == []
    assert textless == [1]
    assert tags == 0
