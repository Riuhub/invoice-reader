# Invoice Reader

A small web app where AI reads Greek invoices (τιμολόγια) and fills in a form. The numbers are then checked by normal code, and you can approve, save, edit and export the invoices. It runs on your own PC.

![Screenshot](docs/screenshot.png)

**Use only fake invoices.** The free Gemini tier may use the data it receives.

## What it does

- Upload one or several PDF, PNG or JPG invoices. They are read one after another, and a list shows the status of each file
- Inbox folder: files copied into `inbox/` (for example by a scanner) are found and read automatically in the background, and wait on the Inbox page for review. Approving an invoice moves the file to `inbox/done`
- Review the invoices one by one: the AI fills an editable form, and you correct it and approve it
- Checks the numbers with normal code (not AI):
  - ΑΦΜ checksum for issuer and customer
  - date format
  - quantity × price = line net amount
  - lines add up to the net total
  - VAT per line rate matches the VAT total
  - net + VAT = grand total
- Shows problems in a box above the form
- Hover or click a field to highlight where the value is on the invoice
- Approve and save invoices in a SQLite database
- Duplicate check (same issuer ΑΦΜ and series number), including Greek/Latin look-alike letters such as Α and A
- List of saved invoices with a link to the invoice image
- Edit and delete saved invoices (checks run again after every edit)
- Export all saved invoices to Excel (sheets "Invoices" and "Items")

## Tech

Python, FastAPI, Gemini API (google-genai), Pydantic structured output, PyMuPDF, SQLite, openpyxl, pytest, plain HTML, CSS and JavaScript.

## How to run (Windows cmd)

```
git clone https://github.com/Riuhub/invoice-reader.git
cd invoice-reader
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set GEMINI_API_KEY=your_key_here
set GEMINI_MODEL=gemini-3.5-flash-lite
uvicorn main:app
```

Then open http://localhost:8000

The API key is only read from the environment variable. Never put it in the code.
`GEMINI_MODEL` is optional; the default is `gemini-3.5-flash-lite`.

## Run it on a PC (double-click)

1. Create a text file `gemini_key.txt` in your user folder (for example `C:\Users\User`) with only your Gemini API key on one line. Keep it outside the project so it can never be committed.
2. Double-click `start.bat` in the project folder. It loads the key, starts the server and opens the app in your browser.
3. To stop the app, close the browser tab and then the black window (or press Ctrl+C and answer `Y`).

The app only listens on your own computer (`127.0.0.1`), nothing runs after you close the window, and the key exists only inside that window while the app is running.

## Inbox folder

While the app is running, it watches the `inbox` folder. Any PDF, PNG or JPG that appears there (for example from a scanner set to save into that folder) is read in the background, one file at a time. Open the **Inbox** page to review each file and approve it; approved files move to `inbox/done`.

## Tests

```
pytest
```

There are 15 tests for the checks (ΑΦΜ, totals, VAT, dates, look-alike letters).

## Limitations

- Reads only page 1 of a PDF
- The AI service is sometimes overloaded (503), so the app uses a 20 second time limit and retries up to 4 times
- The AI can make mistakes (for example adding VAT lines wrongly). The checks catch most of them, and a person always approves each invoice
- Highlights for values that are not printed on the invoice (like a VAT total that is the sum of several lines) are a best guess
- The list of files waiting for review on the main page is only kept in the browser tab; invoices are safe once approved and saved
- The inbox watcher only runs while the app is running
- Tested with fake invoices only
- No login and no multiple users; it is a local app for one PC

## Ideas for next steps

- Dismiss button for duplicate or unwanted inbox files
- Login and user accounts
- A packaged installer, so no Python is needed
- Export in the format of accounting software
