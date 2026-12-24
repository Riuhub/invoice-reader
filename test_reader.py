import pytest
import reader
import pymupdf


class FakeResponse:
    parsed = None


class FakeModels:
    def generate_content(self, **kwargs):
        return FakeResponse()


class FakeClient:
    def __init__(self, **kwargs):
        self.models = FakeModels()


def test_empty_answer_gives_error(monkeypatch):
    monkeypatch.setattr(reader.genai, "Client", FakeClient)
    monkeypatch.setattr(reader.time, "sleep", lambda seconds: None)

    with pytest.raises(ValueError):
        reader.read_invoice("samples/invoice_11_scan.png")


def test_two_page_pdf_becomes_one_tall_image():
    image_bytes, mime = reader.file_to_image("samples/invoice_13_two_pages.pdf")
    image = pymupdf.Pixmap(image_bytes)

    # one A4 page is about 1.4 times taller than wide, two pages about 2.8
    assert image.height / image.width > 2.5