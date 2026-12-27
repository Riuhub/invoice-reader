import os
import uuid
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse, Response
from reader import read_invoice, file_to_image, error_message, Item
from checks import check_invoice
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import create_tables, save_invoice, list_invoices, find_duplicate, list_items, delete_invoice, get_invoice, update_invoice, list_inbox, get_inbox, mark_inbox_done, mark_inbox_dismissed, restore_inbox, used_images
import io
from openpyxl import Workbook
import threading
from watcher import watch_inbox
from worker import work_inbox
import json
import shutil
from backup import backup_database, backup_images, clean_uploads
from fastapi.middleware.trustedhost import TrustedHostMiddleware

KEY_FILE = os.path.join(os.path.expanduser("~"), "gemini_key.txt")

def load_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, encoding="utf-8-sig") as f:
            os.environ["GEMINI_API_KEY"] = f.read().strip()

app = FastAPI()
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
load_key()
backup_database()
create_tables()
backup_images()
clean_uploads(used_images())
os.makedirs("inbox/done", exist_ok=True)
threading.Thread(target=watch_inbox, daemon=True).start()
threading.Thread(target=work_inbox, daemon=True).start()
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

@app.get("/lang.js")
def language_file():
    return FileResponse("static/lang.js", media_type="text/javascript")

@app.get("/")
def home():
    return FileResponse("static/inbox.html")


@app.get("/upload")
def upload_page():
    return FileResponse("static/index.html")

@app.get("/list")
def list_page():
    return FileResponse("static/list.html")


class Key(BaseModel):
    key: str

@app.get("/settings")
def settings_page():
    return FileResponse("static/settings.html")

@app.get("/key")
def has_key():
    return {"saved": bool(os.environ.get("GEMINI_API_KEY"))}  # never send the key back

@app.post("/key")
def save_key(data: Key):
    key = data.key.strip()
    if key == "":
        raise HTTPException(status_code=400, detail="Please paste your key.")
    with open(KEY_FILE, "w", encoding="utf-8") as f:
        f.write(key)
    load_key()
    return {"saved": True}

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
        message = error_message(error, "The AI service is busy. Please try again.")
        raise HTTPException(status_code=503, detail=message)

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
    inbox_id: int | None = None

def move_to_done(inbox_id):
    row = get_inbox(inbox_id)
    if row is None:
        return
    new_name = str(inbox_id) + "_" + row["filename"]
    source = os.path.join("inbox", row["filename"])
    if os.path.exists(source):
        shutil.move(source, os.path.join("inbox", "done", new_name))
    mark_inbox_done(inbox_id, new_name)

@app.post("/approve")
def approve(invoice: SavedInvoice):
    existing_id = find_duplicate(invoice.issuer_afm, invoice.issuer_name, invoice.series_number)
    if existing_id is not None:
        raise HTTPException(status_code=409, detail="This invoice is already saved as invoice #" + str(existing_id))

    problems = check_invoice(invoice)
    invoice_id = save_invoice(invoice, problems, invoice.image)
    if invoice.inbox_id is not None:
        move_to_done(invoice.inbox_id)
    return {"id": invoice_id}

@app.get("/invoices")
def invoices():
    return list_invoices()


@app.get("/export")
def export(ids: str | None = None):
    invoices = list_invoices()
    items = list_items()
    if ids is not None:  # only the invoices the page is showing
        wanted = ids.split(",")
        invoices = [inv for inv in invoices if str(inv["id"]) in wanted]
        items = [item for item in items if str(item["invoice_id"]) in wanted]
    workbook = Workbook()

    sheet = workbook.active
    sheet.title = "Invoices"
    sheet.append(["ID", "Status", "Number", "Date", "Issuer", "Issuer ΑΦΜ",
                  "Customer", "Customer ΑΦΜ", "Net", "VAT", "Total", "Problems"])
    for inv in invoices:
        sheet.append([inv["id"], inv["status"], inv["series_number"], inv["issue_date"],
                      inv["issuer_name"], inv["issuer_afm"], inv["customer_name"],
                      inv["customer_afm"], inv["net_total"], inv["vat_total"],
                      inv["grand_total"], inv["problems"]])

    items_sheet = workbook.create_sheet("Items")
    items_sheet.append(["Invoice number", "Description", "Quantity", "Unit price", "VAT %", "Net"])
    for item in items:
        items_sheet.append([item["series_number"], item["description"], item["quantity"],
                            item["unit_price"], item["vat_rate"], item["net_amount"]])

    file = io.BytesIO()
    workbook.save(file)
    return Response(
        content=file.getvalue(),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=invoices.xlsx"},
    )

@app.delete("/invoices/{invoice_id}")
def remove_invoice(invoice_id: int):
    if not delete_invoice(invoice_id):
        raise HTTPException(status_code=404, detail="Invoice not found")
    return {"deleted": invoice_id}

@app.get("/invoices/{invoice_id}")
def one_invoice(invoice_id: int):
    data = get_invoice(invoice_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    problems = check_invoice(SavedInvoice(**data))
    return {"invoice": data, "problems": problems}


@app.put("/invoices/{invoice_id}")
def change_invoice(invoice_id: int, invoice: SavedInvoice):
    existing_id = find_duplicate(invoice.issuer_afm, invoice.issuer_name, invoice.series_number, invoice_id)
    if existing_id is not None:
        raise HTTPException(status_code=409, detail="This invoice is already saved as invoice #" + str(existing_id))

    problems = check_invoice(invoice)
    if not update_invoice(invoice_id, invoice, problems):
        raise HTTPException(status_code=404, detail="Invoice not found")
    return {"id": invoice_id}


@app.get("/inbox/files")
def inbox_files():
    return list_inbox()


@app.get("/inbox")
def inbox_page():
    return FileResponse("static/inbox.html")

@app.get("/inbox/{inbox_id}")
def inbox_item(inbox_id: int):
    row = get_inbox(inbox_id)
    if row is None or row["status"] not in ("to_review", "dismissed"):
        raise HTTPException(status_code=404, detail="This inbox file is not ready for review")
    result = json.loads(row["result"])
    return {"invoice": result["invoice"], "problems": result["problems"], "image": row["image"]}

@app.post("/inbox/{inbox_id}/dismiss")
def dismiss_inbox_file(inbox_id: int):
    row = get_inbox(inbox_id)
    if row is None:
        raise HTTPException(status_code=404, detail="File not found.")
    if row["status"] not in ("to_review", "failed"):
        raise HTTPException(status_code=409, detail="This file cannot be dismissed now.")

    new_name = str(inbox_id) + "_" + row["filename"]
    os.makedirs("inbox/dismissed", exist_ok=True)
    source = os.path.join("inbox", row["filename"])
    if os.path.exists(source):
        shutil.move(source, os.path.join("inbox", "dismissed", new_name))
    mark_inbox_dismissed(inbox_id, new_name)
    return {"ok": True}

@app.post("/inbox/{inbox_id}/restore")
def restore_inbox_file(inbox_id: int):
    row = get_inbox(inbox_id)
    if row is None:
        raise HTTPException(status_code=404, detail="File not found.")
    if row["status"] != "dismissed":
        raise HTTPException(status_code=409, detail="This file is not dismissed.")

    source = os.path.join("inbox", "dismissed", row["filename"])
    if not os.path.exists(source):
        raise HTTPException(status_code=404, detail="The file is missing from the dismissed folder.")
    shutil.move(source, os.path.join("inbox", row["filename"]))
    restore_inbox(inbox_id)
    return {"ok": True}


@app.post("/inbox/{inbox_id}/retry")
def retry_inbox_file(inbox_id: int):
    row = get_inbox(inbox_id)
    if row is None:
        raise HTTPException(status_code=404, detail="File not found.")
    if row["status"] != "failed":
        raise HTTPException(status_code=409, detail="Only failed files can be retried.")
    if not os.path.exists(os.path.join("inbox", row["filename"])):
        raise HTTPException(status_code=404, detail="The file is no longer in the inbox folder.")

    restore_inbox(inbox_id)
    return {"ok": True}