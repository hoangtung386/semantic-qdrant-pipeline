import pytest
from src.core.text_cleaner import clean_ocr_text

def test_clean_ocr_text_removes_multiple_newlines():
    text = "Line 1\n\n\n\nLine 2"
    assert clean_ocr_text(text) == "Line 1\n\nLine 2"

def test_clean_ocr_text_fixes_hyphens():
    text = "Infor-\nmation"
    assert clean_ocr_text(text) == "Information"
