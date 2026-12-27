import sys
import threading
import time
import uvicorn
import webview
from main import app

# the same server as before, running in the background
server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8000))
thread = threading.Thread(target=server.run, daemon=True)
thread.start()

while not server.started:
    if not thread.is_alive():
        sys.exit("The server could not start. Is the app already open?")
    time.sleep(0.1)

webview.settings["ALLOW_DOWNLOADS"] = True  # for the Excel export
webview.create_window("Ανάγνωση Τιμολογίων", "http://127.0.0.1:8000", width=1300, height=850)
webview.start(private_mode=False)  # False: the chosen language is remembered