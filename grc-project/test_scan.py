import json
from pathlib import Path

from scan import CHECKS

ORIGINAL = Path(__file__).parent / "company_original.json"


def load_company():
    # Tests use the untouched copy, so your demo edits never affect them
    return json.loads(ORIGINAL.read_text(encoding="utf-8"))


def results(company):
    return {title: check(company)[0] for title, _, check in CHECKS}


def fix_everything(company):
    accounts = {a["username"]: a for a in company["accounts"]}
    accounts["admin.mlopez"]["mfa_enabled"] = True
    accounts["ebrooks"]["enabled"] = False
    for device in company["network_devices"]:
        device["telnet_enabled"] = False
    for server in company["servers"]:
        server["last_backup"] = "2026-12-31T02:00:00-06:00"
    return company


def test_planted_problems_are_found():
    assert results(load_company()) == {
        "Admin MFA": "FAIL",
        "Inactive accounts": "FAIL",
        "Telnet disabled": "FAIL",
        "Storage encryption": "PASS",
        "Logging": "PASS",
        "Recent backups": "FAIL",
    }


def test_everything_passes_after_fixes():
    assert set(results(fix_everything(load_company())).values()) == {"PASS"}


def test_missing_data_never_passes():
    assert set(results({}).values()) == {"NO EVIDENCE"}


def test_unencrypted_sensitive_storage_fails():
    company = load_company()
    company["storage"][0]["encrypted"] = False
    assert results(company)["Storage encryption"] == "FAIL"


def test_logging_off_fails():
    company = load_company()
    company["servers"][0]["logging_enabled"] = False
    assert results(company)["Logging"] == "FAIL"


def test_one_missing_setting_is_no_evidence():
    company = fix_everything(load_company())
    del company["network_devices"][0]["telnet_enabled"]
    assert results(company)["Telnet disabled"] == "NO EVIDENCE"
