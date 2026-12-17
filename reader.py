import os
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

PROMPT = """You read Greek invoices (τιμολόγια).
Extract the fields from the document.

Rules:
   -Copy the numbers exactly as printed. Do NOT recalculate or fix them.
   -Write amounts as plain numbers with a dot, for example 1234.56.
   -Write the date as DD/MM/YYYY.
   -Write the AFM (ΑΦΜ) as digits only.
   -vat_rate is a number like 24 or 13.
   -document_type is the title of the document, for example "ΤΙΜΟΛΟΓΙΟ ΠΑΡΟΧΗΣ ΥΠΗΡΕΣΙΩΝ"
   -if something is not on the document, use null. Never guess.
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

    client = genai.Client()
    model = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")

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