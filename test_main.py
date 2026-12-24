import sys
import threading
import database
from test_checks import make_invoice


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