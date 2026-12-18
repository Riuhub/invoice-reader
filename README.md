# Invoice Reader

A small web app that reads a Greek invoice (τιμολόγιο) with an AI model, fills in a form, checks the numbers, and shows where on the invoice each value was found.

![Screenshot](docs/screenshot.png)

## What it does

- Upload an invoice (PDF, PNG or JPG).
- Gemini reads it and returns the fields: document type, series/number, date, issuer and customer (name and ΑΦΜ), line items, net total, VAT and grand total.
- The app checks the result:
  - Greek ΑΦΜ checksum (issuer and customer)
  - date is a real date
  - each line: quantity x unit price = net amount
  - lines add up to the net total
  - VAT is correct for each line's rate (24%, 13%, ...)
  - net + VAT = grand total
- Problems are shown in a red box. The AI copies numbers exactly as printed and does not "fix" them, so mistakes on the invoice are caught by the checks.
- The invoice is shown next to the form. Hover over a field to highlight where the value is on the invoice (the model returns the position of each value).
- All fields are editable, so a person can review and correct them.
- Approved invoices are saved in an SQLite database (header fields and line items), and a page lists the saved invoices with a link to each invoice image.
- A duplicate check refuses to save an invoice if the same issuer ΑΦΜ and series/number are already saved.
- The saved invoices can be downloaded as an Excel file (one sheet with the invoices, one with the line items).
- The duplicate check ignores the difference between look-alike Greek and Latin letters in invoice numbers (for example Greek Α and Latin A).

## Tech

Python, FastAPI, Gemini API (google-genai), Pydantic, PyMuPDF, SQLite, openpyxl, pytest, plain HTML and JavaScript.

## Tests

```
python -m pytest
```

The tests cover the ΑΦΜ check, dates, line totals, VAT and the grand total.

## How to run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set GEMINI_API_KEY=your_key_here
uvicorn main:app --reload
```

Then open http://localhost:8000.

The API key is read from an environment variable and is never stored in the code. The model can be changed with the `GEMINI_MODEL` environment variable. The default is `gemini-3.5-flash-lite`.

The `samples` folder contains fake invoices (including one with deliberate errors). Use only fake invoices: on the free Gemini tier, Google may use the data you send.

## Limitations

- Only page 1 of a PDF is read.
- Highlight positions come from the AI and are not always exact.
- Tested on clean, computer-made fake invoices, not on blurry photos or messy scans.
- Free API tiers can be slow or busy at times, so the app has a time limit and retries.
- No user login yet, and saved invoices can't be edited or deleted from the app.