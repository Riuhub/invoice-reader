import os
import time
import pymupdf
from google import genai
from google.genai import types
from pydantic import BaseModel


class Item(BaseModel):
    description: str | None
    quantity: float | None
    unit_price: float | None
    vat_rate: float | None
    net_amount: float | None


class Box(BaseModel):
    field: str
    box: list[int]


class Invoice(BaseModel):
    document_type: str | None
    series_number: str | None
    issue_date: str | None
    issuer_name: str | None
    issuer_afm: str | None
    customer_name: str | None
    customer_afm: str | None
    items: list[Item]
    net_total: float | None
    vat_total: float | None
    grand_total: float | None
    boxes: list[Box]


PROMPT = """You read Greek invoices (τιμολόγια).
Extract the fields from the document.

Rules:
   -The image can show several pages of ONE invoice, one under the other. Read all of them and include every line item.
   -Copy the numbers exactly as printed. Do NOT recalculate or fix them.
   -Write amounts as plain numbers with a dot, for example 1234.56.
   -Write the date as DD/MM/YYYY.
   -Write the AFM (ΑΦΜ) as digits only.
   -vat_rate is a number like 24 or 13.
   -If the VAT is shown on several lines (one per VAT rate), vat_total is their sum, and its box must cover all of those VAT lines. Add the VAT lines carefully and check the sum before answering.
   -document_type is the title of the document, for example "ΤΙΜΟΛΟΓΙΟ ΠΑΡΟΧΗΣ ΥΠΗΡΕΣΙΩΝ"
   -if something is not on the document, use null. Never guess.
   -Also fill "boxes". For every field you filled in, add one entry.
   "field" is the field name. "box" is [ymin, xmin, ymax, xmax],
   a rectangle around the printed value, as whole numbers from 0 to 1000.
   (0,0) is the top-left corner of the image, (1000,1000) the bottom-right.
   -For line items add ONE box per line, around the whole row, with field
   items.0, items.1 and so on. Do this for EVERY line, up to the last one.
"""


MAX_PAGES = 5


def pdf_to_png(path):
    """Put the pages of a PDF one under the other and return one PNG."""
    doc = pymupdf.open(path)
    pages = [doc[i] for i in range(min(len(doc), MAX_PAGES))]
    width = max(page.rect.width for page in pages)
    height = sum(page.rect.height for page in pages)

    tall = pymupdf.open()
    sheet = tall.new_page(width=width, height=height)
    top = 0
    for page in pages:
        area = pymupdf.Rect(0, top, page.rect.width, top + page.rect.height)
        sheet.insert_image(area, pixmap=page.get_pixmap(dpi=150))
        top = top + page.rect.height

    return sheet.get_pixmap(dpi=150).tobytes("png")

def file_to_image(path):
    """Return (image bytes, mime type). PDF pages are joined into one tall PNG."""
    if path.lower().endswith(".pdf"):
        return pdf_to_png(path), "image/png"
    if path.lower().endswith((".jpg", ".jpeg")):
        return open(path, "rb").read(), "image/jpeg"
    if path.lower().endswith(".png"):
        return open(path, "rb").read(), "image/png"
    raise ValueError("Unsupported file type: " + path)


def error_message(error, other_message):
    """Choose the message the user sees when reading fails."""
    if not os.environ.get("GEMINI_API_KEY"):
        return "Add your Gemini key in Settings."
    if "API key" in str(error):
        return "The Gemini key is not valid. Check it in Settings."
    return other_message


def read_invoice(path):
    image_bytes, mime = file_to_image(path)

    client = genai.Client(http_options=types.HttpOptions(timeout=20000))
    model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model = model,
                contents = [types.Part.from_bytes(data=image_bytes, mime_type=mime), PROMPT],
                config = types.GenerateContentConfig(
                    response_mime_type = "application/json",
                    response_schema = Invoice,
                    thinking_config = types.ThinkingConfig(thinking_level="low"),
                ),
            )
            if response.parsed is None:
                raise ValueError("The AI returned no data")
            return response.parsed
        except Exception as error:
            print("Try", attempt + 1, "failed:", error)
            if attempt == 3:
                raise
            time.sleep(2)