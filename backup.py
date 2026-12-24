import os
import sqlite3
from datetime import datetime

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