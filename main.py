import os
import uuid
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse
from reader import read_invoice, file_to_image, Item
from checks import check_invoice
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import create_tables, save_invoice, list_invoices, find_duplicate

app = FastAPI()
create_tables()
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/list")
def list_page():
    return FileResponse("static/list.html")

@app.post("/read")
def read(file: UploadFile):
    extension = os.path.splitext(file.filename)[1].lower()
    if extension not in (".pdf", ".png", ".jpg", ".jpeg"):
        raise HTTPException(status_code=400, detail = "Please upload a PDF, PNG, JPG or JPEG file")

    path = "uploads/" + uuid.uuid4().hex + extension
    with open(path, "wb") as f:
        f.write(file.file.read())

    try:
        invoice = read_invoice(path)
    except Exception as error:
        print("Reading failed:", error)
        raise HTTPException(status_code = 503, detail = "The AI service is busy. Please try again.")

    image_path = path
    if extension == ".pdf":
        image_bytes, mime = file_to_image(path)
        image_path = path + ".png"
        with open(image_path, "wb") as f:
            f.write(image_bytes)

    return {
        "invoice": invoice.model_dump(),
        "problems": check_invoice(invoice),
        "image": "/" + image_path,
    }


class SavedInvoice(BaseModel):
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
    image: str | None

@app.post("/approve")
def approve(invoice: SavedInvoice):
    existing_id = find_duplicate(invoice.issuer_afm, invoice.series_number)
    if existing_id is not None:
        raise HTTPException(status_code=409, detail="This invoice is already saved as invoice #" + str(existing_id))

    problems = check_invoice(invoice)
    invoice_id = save_invoice(invoice, problems, invoice.image)
    return {"id": invoice_id}

@app.get("/invoices")
def invoices():
    return list_invoices()