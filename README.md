# Invoice Reader

A small desktop app where AI reads Greek invoices (τιμολόγια) and fills in a form. The numbers are then checked by normal code, and you can approve, save, edit and export the invoices. It runs on your own PC, in its own window.

![Screenshot](docs/screenshot.png)

**Use only fake invoices.** The free Gemini tier may use the data it receives.

## Demo

Demo in Greek with fake invoices. The AI results were pre-loaded for the recording.

https://github.com/user-attachments/assets/14d3a5d5-82fe-4db7-89d8-232d5283acd9

## What it does

- **Inbox:** files copied into the `inbox/` folder (for example by a scanner) are found and read automatically in the background, one at a time. They wait on the Inbox page, which is the home page, until you review them
- **Manual upload:** upload one or several PDF, PNG or JPG invoices from the Upload page. They are read one after another, and a list shows the status of each file
- **Review:** the AI fills an editable form next to the invoice image. You correct it and approve it. Approved inbox files move to `inbox/done`
- **Dismiss, Restore and Retry:** unwanted inbox files can be dismissed (they move to `inbox/dismissed` and can be reviewed and restored later). Failed files can be retried with one click
- **Checks with normal code (not AI):**
  - ΑΦΜ checksum for issuer and customer
  - the date exists (for example 31/02 is refused)
  - quantity × price = line net amount
  - lines add up to the net total
  - VAT per line rate matches the VAT total
  - net + VAT = grand total
- **Problems are shown** in a box above the form, and the fields they belong to get an orange border
- **Highlights:** hover or click a field to highlight where the value is on the invoice (line items are highlighted as a whole row)
- **Saved invoices:** approved invoices are stored in a SQLite database and listed with a link to the invoice image
- **Duplicate check:** same issuer ΑΦΜ (or issuer name, if there is no ΑΦΜ) and series number, including Greek/Latin look-alike letters such as Α and A
- **Search:** find dismissed files by file name, and filter saved invoices by number, issuer or customer and by date range
- **Edit and delete** saved invoices (the checks run again after every edit)
- **Export** saved invoices to Excel (sheets "Invoices" and "Items"): all of them, or only the ones the search and date filter show
- **Settings:** paste your Gemini API key in the app, with no files to edit. A missing or invalid key is explained when an invoice cannot be read
- **Two languages:** the interface is in Greek by default, with a button to switch to English. Invoice data stays as written on the invoice
- **Desktop window:** the app opens in its own window instead of a browser tab
- **Backup:** on every start the database is copied to `backups/` (the last 10 copies are kept) and new invoice images are copied to `backups/uploads/`. To restore, stop the app, copy a database backup over `invoices.db` and copy the images back into `uploads/`
- **Clean-up:** on every start, images that no invoice or inbox file uses, and are older than one day, are removed from `uploads/`

## Pages

| Page | Address | What it is for |
|---|---|---|
| Inbox | `/` | Tabs for waiting files (review, retry, dismiss) and dismissed files (search, restore) |
| Saved invoices | `/list` | List, search, filter by date, edit, delete, Excel export of the filtered invoices |
| Upload | `/upload` | Manual upload of files |
| Settings | `/settings` | Save the Gemini API key |

## Tech

Python, FastAPI, pywebview, Gemini API (google-genai), Pydantic structured output, PyMuPDF, SQLite, openpyxl, pytest, plain HTML, CSS and JavaScript.

## How to run (Windows cmd)

```
git clone https://github.com/Riuhub/invoice-reader.git
cd invoice-reader
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

After this first setup, double-click `start.bat`. It starts the server and opens the app in its own window. Then open **Settings** (Ρυθμίσεις), paste your Gemini API key and save. You only do this once.

To stop the app, close its window.

## Your API key

The key is saved as plain text in `gemini_key.txt` in your user folder (for example `C:\Users\User`), outside the project, so it is not committed. The app never shows it again, and saving a new key replaces the old one. The app only listens on your own computer (`127.0.0.1`) and refuses requests meant for any other address.

## Inbox folder

While the app is running, it watches the `inbox` folder. Any PDF, PNG or JPG that appears there (for example from a scanner set to save into that folder) is read in the background, one file at a time. Open the **Inbox** page to review each file and approve it.

- Approved files move to `inbox/done`
- Dismissed files move to `inbox/dismissed`
- A file with the same name as one already in the inbox list is ignored, so rename it before copying it in again

## Tests

```
pytest
```

There are 24 tests: the checks, an empty AI answer, multi-page PDFs, duplicates without ΑΦΜ, editing a saved invoice, the filtered Excel export, saving the API key, the database backup and the image clean-up.

## Limitations

- Reads up to 5 pages of a PDF
- The AI service is sometimes overloaded (503), so the app uses a 20 second time limit and retries up to 4 times. Files that still fail can be retried from the Inbox
- The API key is not checked when you save it, only when an invoice is read
- The AI can make mistakes (for example adding VAT lines wrongly). The checks catch most of them, and a person always approves each invoice
- Highlights for values that are not printed on the invoice (like a VAT total that is the sum of several lines) are a best guess
- The list of files waiting for review on the Upload page is only kept while the app window is open; invoices are safe once approved and saved
- The inbox watcher only runs while the app is running
- Image backups are never removed, so `backups/uploads/` grows over time
- The app uses port 8000, so only one copy can run at a time
- A black console window stays open behind the app
- The Excel column titles are in English
- Tested with fake invoices only
- No login and no multiple users; it is a local app for one PC

## Ideas for next steps

- Login and user accounts
- A packaged installer, so no Python is needed
- Export in the format of accounting software