import os
import time
from database import add_inbox_file

ALLOWED = (".pdf", ".png", ".jpg", ".jpeg")


def scan_inbox():
    for name in os.listdir("inbox"):
        path = os.path.join("inbox", name)
        if not os.path.isfile(path):
            continue
        if os.path.splitext(name)[1].lower() not in ALLOWED:
            continue

        if time.time() - os.path.getmtime(path) < 2:
            continue
        if add_inbox_file(name):
            print("Inbox: found", name)

def watch_inbox():
    while True:
        try:
            scan_inbox()
        except Exception as error:
            print("Inbox error:", error)
        time.sleep(5)