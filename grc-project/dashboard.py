import json
import time
from urllib.request import urlopen

import streamlit as st

from briefings import BRIEFINGS
from check_telnet import API_URL
from database import connect, save_scan
from register import open_register, update_register
from scan import CHECKS

COLORS = {"PASS": "green", "FAIL": "red", "NO EVIDENCE": "gray"}
ORDER = {"FAIL": 0, "NO EVIDENCE": 1, "PASS": 2}


def run_scan():
    bar = st.progress(0, text="Collecting data from the API...")
    try:
        with urlopen(API_URL, timeout=10) as response:
            company = json.load(response)
        records = []
        for number, (title, mapping, check) in enumerate(CHECKS, start=1):
            result, details = check(company)
            records.append((title, mapping, result, details))
            bar.progress(number / len(CHECKS), text=f"Checked: {title}")
            time.sleep(0.3)  # slows the bar so you can see it in a demo
    except (OSError, ValueError) as error:
        save_scan(API_URL, [], error=str(error))
        bar.empty()
        st.error(f"Scan failed. No findings were changed. Reason: {error}")
        return
    save_scan(API_URL, records, data_date=company.get("scan_date"))
    update_register(records, company.get("scan_date"))
    passed = sum(r[2] == "PASS" for r in records)
    failed = sum(r[2] == "FAIL" for r in records)
    st.success(f"Scan complete: {passed} passed, {failed} failed, "
               f"{len(records) - passed - failed} no evidence")


def latest_scan():
    db = connect()
    scan = db.execute("SELECT id, run_at, data_date FROM scans "
                      "WHERE status = 'COMPLETE' ORDER BY id DESC LIMIT 1").fetchone()
    rows = []
    if scan:
        rows = db.execute("SELECT control, mapping, result, evidence FROM results "
                          "WHERE scan_id = ?", (scan[0],)).fetchall()
    db.close()
    return scan, rows


def open_findings():
    db = open_register()
    rows = db.execute("SELECT control, due FROM register WHERE status = 'Open'").fetchall()
    db.close()
    return dict(rows)


st.set_page_config(page_title="GRC Dashboard", layout="wide")
st.title("Prairie Ridge Logistics")
st.caption("Compliance dashboard. The company and data are simulated.")

if st.button("Run scan", type="primary"):
    run_scan()

scan, rows = latest_scan()
if not scan:
    st.info("No completed scan yet. Click Run scan.")
    st.stop()

scan_id, run_at, data_date = scan
findings = open_findings()
counts = {name: sum(r[2] == name for r in rows) for name in COLORS}
open_high = sum(BRIEFINGS[c]["rating"] == "High" for c in findings)

st.write(f"Last completed scan: **{scan_id}**, run {run_at}")
for column, (label, value) in zip(st.columns(4), [
        ("Passed", counts["PASS"]), ("Failed", counts["FAIL"]),
        ("No evidence", counts["NO EVIDENCE"]), ("Open High risks", open_high)]):
    column.metric(label, value)

st.subheader("Controls")
for control, mapping, result, evidence in sorted(rows, key=lambda r: ORDER[r[2]]):
    info = BRIEFINGS[control]
    title = f":{COLORS[result]}[**{result}**]  {control}  ({mapping}, {info['rating']})"
    if control in findings:
        due = findings[control]
        overdue = data_date and due < data_date[:10]
        title += f"  |  Due {due}" + ("  :red[OVERDUE]" if overdue else "")
    with st.expander(title):
        st.write("**Evidence**")
        for line in json.loads(evidence):
            st.write(f"- {line}")
        if control in findings:
            st.write(f"**Owner:** {info['owner']}")
            for label, key in [("What could happen", "risk"), ("Fix", "fix"),
                               ("Temporary safeguard", "safeguard"),
                               ("Prevention", "prevention"),
                               ("Good", "good"), ("Bad", "bad")]:
                st.write(f"**{label}:** {info[key]}")
