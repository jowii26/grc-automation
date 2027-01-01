# Automated Compliance Assessment

A small GRC engineering project that checks a fictional company, Prairie Ridge Logistics, against a security policy mapped to NIST CSF 2.0. The company and all data are simulated.

## Why I built it

To show that I can turn a policy into automated checks, explain the risk of a failure and verify the fix.

## How it works

```
company.json --> API (api.py) --> checks (scan.py) --> history.db
                                        |                  |
                                  briefings.py       register, history
                                        \                  /
                                       dashboard (dashboard.py)
```

## Controls

| Control | Rule | NIST CSF 2.0 | Rating |
| --- | --- | --- | --- |
| Admin MFA | Every admin account uses MFA | PR.AA-03 | High |
| Inactive accounts | Accounts unused for 90 days are disabled | PR.AA-01 | Medium |
| Telnet disabled | No device or server allows Telnet | PR.DS-02 | High |
| Storage encryption | Sensitive data is encrypted | PR.DS-01 | High |
| Logging | Logging is on and logs are kept 90 days | PR.PS-04 | Medium |
| Recent backups | Critical servers were backed up within 24 hours | PR.DS-11 | High |

High findings are due in 7 days and Medium in 30. The time limits and ratings are company choices, not NIST requirements.

## How to run it (Windows)

```
python -m venv .venv
.venv\Scripts\python -m pip install fastapi uvicorn streamlit pytest
.venv\Scripts\python -m uvicorn api:app --reload
```

In a second terminal:

```
.venv\Scripts\python -m streamlit run dashboard.py
```

Tests: `.venv\Scripts\python -m pytest -v`

On a Mac, create the environment with `python3` and use `.venv/bin/python` in place of `.venv\Scripts\python`.

## Demo

1. Copy `company_original.json` over `company.json`.
2. Run a scan and open a failed control.
3. Fix it in `company.json` and save.
4. Scan again to show it pass and the finding close.

## Limits

- A PASS means one rule was met by the data at the time of the scan. It does not mean the company is secure or NIST compliant.
- Editing the company file stands in for the real fix.
- The tool can only check assets that appear in its data.
- It does not protect evidence from being altered, which a real system would need to do.
