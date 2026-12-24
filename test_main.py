import sys
import threading
import database
from test_checks import make_invoice
import io
from openpyxl import load_workbook


def test_edit_saved_invoice(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # use an empty temporary folder
    monkeypatch.setattr(threading.Thread, "start", lambda self: None)  # no inbox reader
    sys.modules.pop("main", None)
    import main

    invoice_id = database.save_invoice(make_invoice(), [], None)

    data = make_invoice().model_dump(exclude={"boxes"})
    data["customer_name"] = "New name"
    edited = main.SavedInvoice(**data, image=None)
    main.change_invoice(invoice_id, edited)

    assert database.get_invoice(invoice_id)["customer_name"] == "New name"

def test_export_only_chosen_invoices(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(threading.Thread, "start", lambda self: None)
    sys.modules.pop("main", None)
    import main

    database.save_invoice(make_invoice(), [], None)
    second_id = database.save_invoice(make_invoice(), [], None)

    response = main.export(ids=str(second_id))
    workbook = load_workbook(io.BytesIO(response.body))

    rows = list(workbook["Invoices"].values)
    assert len(rows) == 2  # the titles and one invoice
    assert rows[1][0] == second_id
    item_rows = list(workbook["Items"].values)
    assert len(item_rows) == 1 + len(make_invoice().items)