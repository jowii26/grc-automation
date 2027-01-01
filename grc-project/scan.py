import json
import sys
from datetime import date, datetime
from urllib.request import urlopen

from check_telnet import API_URL, check_telnet
from database import save_scan
from register import update_register

INACTIVE_DAYS = 90
LOG_RETENTION_DAYS = 90
BACKUP_HOURS = 24


def decide(total, failed, unknown, pass_message):
    """A failure wins, then missing data. Only complete, clean data passes."""
    if failed:
        return "FAIL", failed + unknown
    if unknown:
        return "NO EVIDENCE", unknown
    if total == 0:
        return "NO EVIDENCE", ["Nothing was returned to check"]
    return "PASS", [pass_message]


def check_mfa(company):
    accounts = company.get("accounts", [])
    unknown = [f"{a.get('username', 'unnamed')}: no role found"
               for a in accounts if a.get("role") not in ("admin", "user")]
    admins = [a for a in accounts if a.get("role") == "admin"]
    failed = []
    for a in admins:
        name = a.get("username", "unnamed")
        if a.get("mfa_enabled") is False:
            failed.append(f"{name}: MFA is off")
        elif a.get("mfa_enabled") is not True:
            unknown.append(f"{name}: no MFA setting found")
    return decide(len(admins), failed, unknown, "All admin accounts use MFA")


def check_inactive(company):
    accounts = company.get("accounts", [])
    failed, unknown = [], []
    for a in accounts:
        name = a.get("username", "unnamed")
        if a.get("enabled") is False:
            continue
        try:
            if a.get("enabled") is not True:
                raise ValueError
            scan_day = datetime.fromisoformat(company["scan_date"]).date()
            idle = (scan_day - date.fromisoformat(a["last_login"])).days
        except (KeyError, TypeError, ValueError):
            unknown.append(f"{name}: missing or unreadable account data")
            continue
        if idle >= INACTIVE_DAYS:
            failed.append(f"{name}: unused for {idle} days")
    return decide(len(accounts), failed, unknown, "No enabled account is inactive")


def check_encryption(company):
    storage = company.get("storage", [])
    failed, unknown = [], []
    for s in storage:
        name = s.get("name", "unnamed")
        if s.get("sensitive") is False:
            continue
        if s.get("sensitive") is not True:
            unknown.append(f"{name}: not labeled sensitive or not")
        elif s.get("encrypted") is False:
            failed.append(f"{name}: sensitive data is not encrypted")
        elif s.get("encrypted") is not True:
            unknown.append(f"{name}: no encryption setting found")
    return decide(len(storage), failed, unknown, "All sensitive storage is encrypted")


def check_logging(company):
    devices = company.get("network_devices", []) + company.get("servers", [])
    failed, unknown = [], []
    for d in devices:
        name = d.get("name", "unnamed")
        enabled = d.get("logging_enabled")
        days = d.get("log_retention_days")
        if enabled is False:
            failed.append(f"{name}: logging is off")
        elif enabled is not True or not isinstance(days, int):
            unknown.append(f"{name}: missing logging data")
        elif days < LOG_RETENTION_DAYS:
            failed.append(f"{name}: logs kept only {days} days")
    return decide(len(devices), failed, unknown, "Logging is on and logs are kept long enough")


def check_backups(company):
    servers = company.get("servers", [])
    failed, unknown = [], []
    for s in servers:
        name = s.get("name", "unnamed")
        if s.get("critical") is False:
            continue
        try:
            if s.get("critical") is not True:
                raise ValueError
            age = (datetime.fromisoformat(company["scan_date"])
                   - datetime.fromisoformat(s["last_backup"])).total_seconds() / 3600
        except (KeyError, TypeError, ValueError):
            unknown.append(f"{name}: missing or unreadable backup data")
            continue
        if age > BACKUP_HOURS:
            failed.append(f"{name}: last backup was {age:.0f} hours before the scan")
    return decide(len(servers), failed, unknown, "All critical servers have a recent backup")


CHECKS = [
    ("Admin MFA", "PR.AA-03", check_mfa),
    ("Inactive accounts", "PR.AA-01", check_inactive),
    ("Telnet disabled", "PR.DS-02", check_telnet),
    ("Storage encryption", "PR.DS-01", check_encryption),
    ("Logging", "PR.PS-04", check_logging),
    ("Recent backups", "PR.DS-11", check_backups),
]


def main():
    try:
        with urlopen(API_URL, timeout=10) as response:
            company = json.load(response)
    except (OSError, ValueError) as error:
        print("SCAN FAILED: could not get data from the API.")
        print(f"Reason: {error}")
        save_scan(API_URL, [], error=str(error))
        sys.exit(1)

    print(f"{company.get('company', 'Unknown company')}")
    print(f"Scan date: {company.get('scan_date', 'unknown')}\n")
    results, records = [], []
    for title, mapping, check in CHECKS:
        result, details = check(company)
        results.append(result)
        records.append((title, mapping, result, details))
        print(f"{title} ({mapping}): {result}")
        for line in details:
            print(f"  - {line}")
    print(f"\nScan complete: {results.count('PASS')} passed, "
          f"{results.count('FAIL')} failed, {results.count('NO EVIDENCE')} no evidence")
    scan_id = save_scan(API_URL, records, data_date=company.get("scan_date"))
    print(f"Saved to history as scan {scan_id}")
    update_register(records, company.get("scan_date"))
    print("Risk register updated. Run register.py to see it.")


if __name__ == "__main__":
    main()
