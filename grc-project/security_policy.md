# Security Policy: 

**Purpose:** Protect company accounts, systems and data.
**Scope:** All employees, servers, network devices and storage.
**Owner:** IT Security. **Review:** once a year.

## Rules

| # | Rule | NIST CSF 2.0 | ISO 27001:2022 | Automated check |
| --- | --- | --- | --- | --- |
| 1 | All administrator accounts must use MFA | PR.AA-03 | A.8.5 | Yes |
| 2 | Accounts unused for 90 days must be disabled | PR.AA-01 | A.5.16 | Yes |
| 3 | Telnet must be disabled; remote management uses SSH | PR.DS-02 | A.8.20 | Telnet only |
| 4 | Web services must use TLS 1.2 or higher | PR.DS-02 | A.8.24 | Not yet |
| 5 | Sensitive data in storage must be encrypted | PR.DS-01 | A.8.24 | Yes |
| 6 | Security logging must be on, with logs kept 90 days | PR.PS-04 | A.8.15 | Yes |
| 7 | Critical systems must be backed up every 24 hours | PR.DS-11 | A.8.13 | Yes |
| 8 | Critical patches must be installed within 14 days | PR.PS-02 | A.8.8 | Not yet |

## Fixing findings

- High findings are fixed within 7 days, and Medium within 30, counted from the first failed scan.
- A finding is closed only after a re-scan passes.
- Missing evidence never counts as a pass.

## Exceptions

A rule that cannot be met needs a written reason, an approver, a temporary safeguard and an expiration date.

*The time limits are company choices, not framework requirements.*
