from datetime import datetime

def afm_is_valid(afm):
    """Greek ΑΦΜ check: 9 digits, last digit is a checksum of the first 8."""
    if afm is None or len(afm) != 9 or not afm.isdigit():
        return False
    total = 0
    for i in range(8):
        total = total + int(afm[i]) * 2 ** (8 - i)
    return total % 11 % 10 == int(afm[8])


def same(a, b):
    """True if two amounts are equal (allow 2 cents difference)."""
    return abs(a - b) <= 0.02

def check_invoice(invoice):
    """Return a list of problems. Empty list = no problems found."""
    problems = []

    if invoice.issuer_afm is not None and not afm_is_valid(invoice.issuer_afm):
        problems.append("Issuer ΑΦΜ is not valid: " + invoice.issuer_afm)
    if invoice.customer_afm is not None and not afm_is_valid(invoice.customer_afm):
        problems.append("Customer ΑΦΜ is not valid: " + invoice.customer_afm)

    if invoice.issue_date is not None:
        try:
            datetime.strptime(invoice.issue_date, "%d/%m/%Y")
        except ValueError:
            problems.append("Date is not valid: " + invoice.issue_date)

    for item in invoice.items:
        if None not in (item.quantity, item.unit_price, item.net_amount):
            if not same(item.quantity * item.unit_price, item.net_amount):
                problems.append("Line does not add up: " + str(item.description))


    amounts = [item.net_amount for item in invoice.items if item.net_amount is not None]
    if invoice.net_total is not None and amounts:
        if not same(sum(amounts), invoice.net_total):
            problems.append("Lines add up to " + str(sum(amounts)) + " but net total is " + str(invoice.net_total))

    if invoice.vat_total is not None and invoice.items:
        expected_vat = 0
        for item in invoice.items:
            if item.net_amount is not None and item.vat_rate is not None:
                expected_vat = expected_vat + item.net_amount * item.vat_rate / 100
        if not same(expected_vat, invoice.vat_total):
            problems.append("VAT should be " + str(round(expected_vat, 2)) + " but it says " + str(invoice.vat_total))

    if None not in (invoice.net_total, invoice.vat_total, invoice.grand_total):
        if not same(invoice.net_total + invoice.vat_total, invoice.grand_total):
            problems.append("Net + VAT is " + str(round(invoice.net_total + invoice.vat_total, 2)) + " but total says " + str(invoice.grand_total))
    return problems