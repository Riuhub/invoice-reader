import sqlite3

def connect():
    conn = sqlite3.connect("invoices.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            status TEXT,
            document_type TEXT,
            series_number TEXT,
            issue_date TEXT,
            issuer_name TEXT,
            issuer_afm TEXT,
            customer_name TEXT,
            customer_afm TEXT,
            net_total REAL,
            vat_total REAL,
            grand_total REAL,
            problems TEXT,
            image TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER,
            description TEXT,
            quantity REAL,
            unit_price REAL,
            vat_rate REAL,
            net_amount REAL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS inbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE,
            status TEXT,
            error TEXT,
            result TEXT,
            image TEXT
        )
    """)

    conn.commit()
    conn.close()



def save_invoice(invoice, problems, image):
    conn = connect()
    cursor = conn.execute(
        """INSERT INTO invoices (status, document_type, series_number, issue_date,
            issuer_name, issuer_afm, customer_name, customer_afm,
            net_total, vat_total, grand_total, problems, image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        ("approved", invoice.document_type, invoice.series_number, invoice.issue_date,
        invoice.issuer_name, invoice.issuer_afm, invoice.customer_name, invoice.customer_afm,
        invoice.net_total, invoice.vat_total, invoice.grand_total,
        " | ".join(problems), image),
    )
    invoice_id = cursor.lastrowid

    for item in invoice.items:
        conn.execute(
            """INSERT INTO items (invoice_id, description, quantity, unit_price, vat_rate, net_amount)
                VALUES (?, ?, ?, ?, ?, ?)""",
            (invoice_id, item.description, item.quantity, item.unit_price,
             item.vat_rate, item.net_amount),
        )

    conn.commit()
    conn.close()
    return invoice_id

def list_invoices():
    conn = connect()
    rows = conn.execute("SELECT * FROM invoices ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]

LOOKALIKES = str.maketrans("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧ", "ABEZHIKMNOPTYX")

def clean_series(text):
    return (text or "").translate(LOOKALIKES).upper().strip()

def find_duplicate(issuer_afm, issuer_name, series_number, ignore_id=None):
    if not series_number:
        return None
    conn = connect()
    if issuer_afm:
        rows = conn.execute(
            "SELECT id, series_number FROM invoices WHERE issuer_afm = ?",
            (issuer_afm,),
        ).fetchall()
    else:
        # no ΑΦΜ: compare the issuer name instead
        rows = conn.execute(
            "SELECT id, series_number FROM invoices WHERE (issuer_afm IS NULL OR issuer_afm = '') AND issuer_name IS ?",
            (issuer_name,),
        ).fetchall()
    conn.close()
    for row in rows:
        if row["id"] == ignore_id:
            continue
        if clean_series(row["series_number"]) == clean_series(series_number):
            return row["id"]
    return None

def list_items():
    conn = connect()
    rows = conn.execute(
        """SELECT invoices.id AS invoice_id, invoices.series_number, items.description, items.quantity,
        items.unit_price, items.vat_rate, items.net_amount
        FROM items JOIN invoices ON items.invoice_id = invoices.id
        ORDER BY invoices.id DESC, items.id"""
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_invoice(invoice_id):
    conn = connect()
    conn.execute("DELETE FROM items WHERE invoice_id = ?", (invoice_id,))
    cursor = conn.execute("DELETE FROM invoices WHERE id = ?", (invoice_id,))
    conn.commit()
    deleted = cursor.rowcount
    conn.close()
    return deleted > 0


def get_invoice(invoice_id):
    conn = connect()
    row = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    if row is None:
        conn.close()
        return None
    invoice = dict(row)
    items = conn.execute(
        """SELECT description, quantity, unit_price, vat_rate, net_amount
           FROM items WHERE invoice_id = ? ORDER BY id""",
        (invoice_id,),
    ).fetchall()
    invoice["items"] = [dict(item) for item in items]
    conn.close()
    return invoice


def update_invoice(invoice_id, invoice, problems):
    conn = connect()
    cursor = conn.execute(
        """UPDATE invoices SET document_type = ?, series_number = ?, issue_date = ?,
           issuer_name = ?, issuer_afm = ?, customer_name = ?, customer_afm = ?,
           net_total = ?, vat_total = ?, grand_total = ?, problems = ?
           WHERE id = ?""",
        (invoice.document_type, invoice.series_number, invoice.issue_date,
         invoice.issuer_name, invoice.issuer_afm, invoice.customer_name, invoice.customer_afm,
         invoice.net_total, invoice.vat_total, invoice.grand_total,
         " | ".join(problems), invoice_id),
    )
    if cursor.rowcount == 0:
        conn.close()
        return False

    conn.execute("DELETE FROM items WHERE invoice_id = ?", (invoice_id,))
    for item in invoice.items:
        conn.execute(
            """INSERT INTO items (invoice_id, description, quantity, unit_price, vat_rate, net_amount)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (invoice_id, item.description, item.quantity, item.unit_price,
             item.vat_rate, item.net_amount),
        )
    conn.commit()
    conn.close()
    return True

def add_inbox_file(filename):
    conn = connect()
    row = conn.execute("SELECT id FROM inbox WHERE filename = ?", (filename,)).fetchone()
    if row is not None:
        conn.close()
        return False
    conn.execute(
        "INSERT INTO inbox (filename, status) VALUES (?, 'waiting')",
        (filename,),
    )
    conn.commit()
    conn.close()
    return True


def list_inbox():
    conn = connect()
    rows = conn.execute(
        "SELECT id, filename, status, error FROM inbox WHERE status != 'done' ORDER BY id"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def next_waiting():
    conn = connect()
    row = conn.execute(
        "SELECT id, filename FROM inbox WHERE status = 'waiting' ORDER BY id LIMIT 1"
    ).fetchone()
    if row is None:
        conn.close()
        return None
    conn.execute("UPDATE inbox SET status = 'reading' WHERE id = ?", (row["id"],))
    conn.commit()
    conn.close()
    return dict(row)


def finish_inbox(inbox_id, result, image):
    conn = connect()
    conn.execute(
        "UPDATE inbox SET status = 'to_review', result = ?, image = ? WHERE id = ?",
        (result, image, inbox_id),
    )
    conn.commit()
    conn.close()


def fail_inbox(inbox_id, error):
    conn = connect()
    conn.execute(
        "UPDATE inbox SET status = 'failed', error = ? WHERE id = ?",
        (error, inbox_id),
    )
    conn.commit()
    conn.close()


def reset_reading():
    conn = connect()
    conn.execute("UPDATE inbox SET status = 'waiting' WHERE status = 'reading'")
    conn.commit()
    conn.close()


def get_inbox(inbox_id):
    conn = connect()
    row = conn.execute("SELECT * FROM inbox WHERE id = ?", (inbox_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def mark_inbox_done(inbox_id, new_name):
    conn = connect()
    conn.execute(
        "UPDATE inbox SET status = 'done', filename = ? WHERE id = ?",
        (new_name, inbox_id),
    )
    conn.commit()
    conn.close()


def mark_inbox_dismissed(inbox_id, new_name):
    conn = connect()
    conn.execute("UPDATE inbox SET filename = ?, status = 'dismissed' WHERE id = ?", (new_name, inbox_id))
    conn.commit()
    conn.close()


def restore_inbox(inbox_id):
    conn = connect()
    conn.execute("UPDATE inbox SET status = 'waiting', error = NULL, result = NULL, image = NULL WHERE id = ?", (inbox_id,))
    conn.commit()
    conn.close()


def used_images():
    """The images of saved invoices and of inbox files that are not finished."""
    conn = connect()
    rows = conn.execute(
        "SELECT image FROM invoices UNION SELECT image FROM inbox WHERE status != 'done'"
    ).fetchall()
    conn.close()
    return [row["image"] for row in rows if row["image"]]



