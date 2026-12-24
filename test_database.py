import database
from test_checks import make_invoice


def test_duplicate_without_afm(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # use an empty temporary database
    database.create_tables()

    invoice = make_invoice()
    invoice.issuer_afm = None
    invoice_id = database.save_invoice(invoice, [], None)

    assert database.find_duplicate(None, invoice.issuer_name, "A-1") == invoice_id
    assert database.find_duplicate(None, "Another company", "A-1") is None