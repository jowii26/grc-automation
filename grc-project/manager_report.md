# Security compliance summary: Prairie Ridge Logistics

**Data date:** December 31, 2026 (simulated company, first scan)

## Bottom line

Four of six controls failed. Three are High risk and should be fixed by January 7, 2027. Storage encryption and logging passed.

## What to fix, in order

| Priority | Problem | Business risk | Action | Owner | Due |
| --- | --- | --- | --- | --- | --- |
| 1 | One admin account has no MFA | A stolen password gives full admin access | Turn on MFA | IT Administrator | Jan 7, 2027 |
| 2 | Telnet is on for switch SW-01 | An admin password could be captured | Confirm SSH, disable Telnet, change passwords | Network Administrator | Jan 7, 2027 |
| 3 | APP-01 backup is about 3 days old | A failure could lose days of work | Run a backup and confirm it finished | Systems Administrator | Jan 7, 2027 |
| 4 | One account unused for 120 days | It could be taken over unnoticed | Disable the account | IT Administrator | Jan 30, 2027 |

## What we need from leadership

Support for the High fixes this week. Any fix that cannot meet its date needs an approved exception with a reason, a temporary safeguard and an expiry date.

## What this report does not show

It covers six controls and only the assets in the company data. Passing them does not mean the company is secure or fully compliant.
