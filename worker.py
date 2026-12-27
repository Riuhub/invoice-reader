import os
import json
import time
import uuid
import shutil
from reader import read_invoice, file_to_image, error_message
from checks import check_invoice
from database import next_waiting, finish_inbox, fail_inbox, reset_reading


def process(row):
    name = row["filename"]
    source = os.path.join("inbox", name)
    extension = os.path.splitext(name)[1].lower()
    path = "uploads/" + uuid.uuid4().hex + extension

    try:
        shutil.copy(source, path)
        invoice = read_invoice(path)
    except Exception as error:
        print("Inbox: reading failed for", name, ":", error)
        fail_inbox(row["id"], error_message(error, "The AI service is busy or the file could not be read."))
        return

    image_path = path
    if extension == ".pdf":
        image_bytes, mime = file_to_image(path)
        image_path = path + ".png"
        with open(image_path, "wb") as f:
            f.write(image_bytes)

    result = {"invoice": invoice.model_dump(), "problems": check_invoice(invoice)}
    finish_inbox(row["id"], json.dumps(result), "/" + image_path)
    print("Inbox: read", name)


def work_inbox():
    os.makedirs("uploads", exist_ok=True)
    reset_reading()
    while True:
        try:
            row = next_waiting()
            if row is None:
                time.sleep(3)
                continue
            process(row)
        except Exception as error:
            print("Worker error:", error)
            time.sleep(3)