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
   -Copy the numbers exactly as printed. Do NOT recalculate or fix them.
   -Write amounts as plain numbers with a dot, for example 1234.56.
   -Write the date as DD/MM/YYYY.
   -Write the AFM (ΑΦΜ) as digits only.
   -vat_rate is a number like 24 or 13.
   -If the VAT is shown on several lines (one per VAT rate), vat_total is their sum, and its box must cover all of those VAT lines. Add the VAT lines carefully and check the sum before answering.
   -document_type is the title of the document, for example "ΤΙΜΟΛΟΓΙΟ ΠΑΡΟΧΗΣ ΥΠΗΡΕΣΙΩΝ"
   -if something is not on the document, use null. Never guess.
   -Also fill "boxes". For every field you filled in, add one entry.
   "field" is the field name, and for line items it is items.0.description,
   items.0.quantity, items.0.unit_price, items.0.vat_rate, items.0.net_amount,
   then items.1.description and so on. "box" is [ymin, xmin, ymax, xmax],
   a rectangle around the printed value, as whole numbers from 0 to 1000.
   (0,0) is the top-left corner of the image, (1000,1000) the bottom-right.
"""


def file_to_image(path):
    """Return (image bytes, mime type). PDFs are turned into a PNG of page 1."""
    if path.lower().endswith(".pdf"):
        doc = pymupdf.open(path)
        pix = doc[0].get_pixmap(dpi=150)
        return pix.tobytes("png"), "image/png"
    if path.lower().endswith((".jpg", ".jpeg")):
        return open(path, "rb").read(), "image/jpeg"
    if path.lower().endswith(".png"):
        return open(path, "rb").read(), "image/png"
    raise ValueError("Unsupported file type: " + path)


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
            return response.parsed
        except Exception as error:
            print("Try", attempt + 1, "failed:", error)
            if attempt == 3:
                raise
            time.sleep(2)