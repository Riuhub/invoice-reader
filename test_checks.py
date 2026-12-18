from reader import Invoice, Item
from checks import afm_is_valid, same, check_invoice
from database import clean_series


def make_invoice():
    """A correct invoice. Each test changes one thing in it."""
    return Invoice(
        document_type="ΤΙΜΟΛΟΓΙΟ ΠΑΡΟΧΗΣ ΥΠΗΡΕΣΙΩΝ",
        series_number="A-1",
        issue_date="10/12/2026",
        issuer_name="ΔΕΙΓΜΑ Ι.Κ.Ε.",
        issuer_afm="000000000",
        customer_name="ΠΑΡΑΔΕΙΓΜΑ Α.Ε.",
        customer_afm="000000000",
        items=[Item(description="Test", quantity=2, unit_price=50, vat_rate=24, net_amount=100)],
        net_total=100,
        vat_total=24,
        grand_total=124,
        boxes=[],
    )


def has(problems, text):
    """True if one of the problems contains this text."""
    return any(text in problem for problem in problems)


def test_afm_wrong_checksum():
    assert afm_is_valid("111111111") == False


def test_afm_too_short():
    assert afm_is_valid("12345") == False


def test_afm_empty():
    assert afm_is_valid(None) == False


def test_afm_has_letters():
    assert afm_is_valid("12345678a") == False


def test_afm_valid():
    assert afm_is_valid("000000000") == True


def test_same_allows_two_cents():
    assert same(100.0, 100.01) == True


def test_same_rejects_ten_euro_difference():
    assert same(789.80, 799.80) == False


def test_good_invoice_has_no_problems():
    assert check_invoice(make_invoice()) == []


def test_wrong_customer_afm():
    invoice = make_invoice()
    invoice.customer_afm = "111111111"
    assert has(check_invoice(invoice), "Customer ΑΦΜ")


def test_bad_date():
    invoice = make_invoice()
    invoice.issue_date = "32/13/2026"
    assert has(check_invoice(invoice), "Date is not valid")


def test_wrong_grand_total():
    invoice = make_invoice()
    invoice.grand_total = 150
    assert has(check_invoice(invoice), "Net + VAT")


def test_wrong_vat_total():
    invoice = make_invoice()
    invoice.vat_total = 30
    invoice.grand_total = 130
    assert has(check_invoice(invoice), "VAT should be")


def test_line_does_not_add_up():
    invoice = make_invoice()
    invoice.items[0].net_amount = 90
    assert has(check_invoice(invoice), "Line does not add up")


def test_mixed_vat_rates_are_fine():
    invoice = make_invoice()
    invoice.items = [
        Item(description="A", quantity=1, unit_price=120, vat_rate=24, net_amount=120),
        Item(description="B", quantity=2, unit_price=75, vat_rate=24, net_amount=150),
        Item(description="C", quantity=4, unit_price=12.5, vat_rate=13, net_amount=50),
    ]
    invoice.net_total = 320
    invoice.vat_total = 71.3
    invoice.grand_total = 391.3
    assert check_invoice(invoice) == []

def test_greek_and_latin_letters_match():
    assert clean_series("Α-125") == clean_series("A-125")