import os
import uuid
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import FileResponse
from reader import read_invoice
from checks import check_invoice

app = FastAPI()
os.makedirs("uploads", exist_ok=True)

@app.get("/")
def home():
    return FileResponse("static/index.html")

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
    except Exception:
        raise HTTPException(status_code = 503, detail = "The AI service is busy. Please try again.")

    return {"invoice": invoice.model_dump(), "problems": check_invoice(invoice)}