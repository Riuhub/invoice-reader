import os
import sqlite3
from datetime import datetime
import shutil
import time

KEEP = 10


def backup_database():
    if not os.path.exists("invoices.db"):
        return  # first start, nothing to copy yet

    os.makedirs("backups", exist_ok=True)
    name = "invoices_" + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ".db"

    source = sqlite3.connect("invoices.db")
    target = sqlite3.connect(os.path.join("backups", name))
    source.backup(target)
    target.close()
    source.close()

    # the names start with the date, so sorting puts the oldest first
    files = sorted(f for f in os.listdir("backups") if f.startswith("invoices_"))
    for old in files[:-KEEP]:
        os.remove(os.path.join("backups", old))


def backup_images():
    """Copy new invoice images to backups/uploads."""
    if not os.path.exists("uploads"):
        return
    os.makedirs("backups/uploads", exist_ok=True)
    for name in os.listdir("uploads"):
        target = os.path.join("backups", "uploads", name)
        if not os.path.exists(target):
            shutil.copy(os.path.join("uploads", name), target)


def clean_uploads(used_images):
    """Delete files in uploads that nothing uses and are older than one day."""
    if not os.path.exists("uploads"):
        return

    keep = set()
    for image in used_images:
        name = os.path.basename(image)
        keep.add(name)
        keep.add(name.removesuffix(".png"))  # the PDF the picture was made from

    one_day_ago = time.time() - 24 * 60 * 60
    for name in os.listdir("uploads"):
        path = os.path.join("uploads", name)
        if name not in keep and os.path.getmtime(path) < one_day_ago:
            os.remove(path)