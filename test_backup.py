import os
import sqlite3
from backup import backup_database


def test_backup_keeps_only_10(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    conn = sqlite3.connect("invoices.db")
    conn.execute("CREATE TABLE t (x)")
    conn.execute("INSERT INTO t VALUES (5)")
    conn.commit()
    conn.close()

    os.makedirs("backups")
    for day in range(1, 13):
        open(f"backups/invoices_2000-01-{day:02}_10-00-00.db", "w").close()

    backup_database()

    files = sorted(os.listdir("backups"))
    assert len(files) == 10
    assert "invoices_2000-01-03_10-00-00.db" not in files  # the oldest are gone

    copy = sqlite3.connect("backups/" + files[-1])
    assert copy.execute("SELECT x FROM t").fetchone()[0] == 5
    copy.close()


def test_no_database_no_backup(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    backup_database()
    assert not os.path.exists("backups")