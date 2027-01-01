from database import connect


def main():
    db = connect()
    scans = db.execute("SELECT id, run_at, status, error FROM scans ORDER BY id").fetchall()
    if not scans:
        print("No scans saved yet. Run scan.py first.")
        return
    previous = {}
    for scan_id, run_at, status, error in scans:
        print(f"\nScan {scan_id}  {run_at}  {status}")
        if error:
            print(f"  {error}")
        rows = db.execute("SELECT control, result FROM results WHERE scan_id = ?",
                          (scan_id,)).fetchall()
        for control, result in rows:
            before = previous.get(control)
            change = f"   (changed from {before})" if before and before != result else ""
            print(f"  {control}: {result}{change}")
            previous[control] = result
    db.close()


if __name__ == "__main__":
    main()
