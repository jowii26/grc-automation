import json
from datetime import date, datetime, timedelta

from briefings import BRIEFINGS
from database import DB_FILE, connect

DUE_DAYS = {"High": 7, "Medium": 30}


def open_register(path=DB_FILE):
    db = connect(path)
    db.execute("""
        CREATE TABLE IF NOT EXISTS register (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            control TEXT NOT NULL,
            opened TEXT NOT NULL,
            due TEXT NOT NULL,
            result TEXT NOT NULL,
            status TEXT NOT NULL,
            closed TEXT,
            evidence TEXT NOT NULL
        )""")
    return db


def update_register(records, data_date, path=DB_FILE):
    """Open a finding on FAIL and close it only on PASS."""
    day = datetime.fromisoformat(data_date).date() if data_date else date.today()
    db = open_register(path)
    with db:
        for control, _, result, details in records:
            row = db.execute(
                "SELECT id FROM register WHERE control = ? AND status = 'Open'",
                (control,)).fetchone()
            if result == "FAIL" and not row:
                due = day + timedelta(days=DUE_DAYS[BRIEFINGS[control]["rating"]])
                db.execute(
                    "INSERT INTO register (control, opened, due, result, status, evidence) "
                    "VALUES (?, ?, ?, 'FAIL', 'Open', ?)",
                    (control, day.isoformat(), due.isoformat(), json.dumps(details)))
            elif result == "PASS" and row:
                db.execute(
                    "UPDATE register SET result = 'PASS', status = 'Closed', closed = ? "
                    "WHERE id = ?", (day.isoformat(), row[0]))
            elif row:
                # Still failing, or no evidence: stays open with the same due date
                db.execute("UPDATE register SET result = ? WHERE id = ?", (result, row[0]))
    db.close()


def main():
    db = open_register()
    rows = db.execute(
        "SELECT control, opened, due, result, status, closed, evidence "
        "FROM register ORDER BY status DESC, due, id").fetchall()
    db.close()
    if not rows:
        print("The register is empty. Run scan.py first.")
        return
    for control, opened, due, result, status, closed, evidence in rows:
        info = BRIEFINGS[control]
        print(f"\n{control}  [{status}]")
        print(f"  Owner: {info['owner']}   Rating: {info['rating']}   Result: {result}")
        print(f"  Opened: {opened}   Due: {due}" + (f"   Closed: {closed}" if closed else ""))
        if status == "Open":
            print("  Evidence: " + "; ".join(json.loads(evidence)))
            for label, key in [("What could happen", "risk"), ("Fix", "fix"),
                               ("Temporary safeguard", "safeguard"),
                               ("Prevention", "prevention"),
                               ("Good", "good"), ("Bad", "bad")]:
                print(f"  {label}: {info[key]}")


if __name__ == "__main__":
    main()
