import json
import sys
from urllib.request import urlopen

API_URL = "http://127.0.0.1:8000/company"


def check_telnet(company):
    """Return (result, details) for rule 3: Telnet must be disabled."""
    devices = company.get("network_devices", []) + company.get("servers", [])
    if not devices:
        return "NO EVIDENCE", ["No devices or servers were returned"]

    failed = [d.get("name", "unnamed") for d in devices if d.get("telnet_enabled") is True]
    unknown = [d.get("name", "unnamed") for d in devices
               if not isinstance(d.get("telnet_enabled"), bool)]

    if failed:
        details = [f"{name}: Telnet is enabled" for name in failed]
        details += [f"{name}: no Telnet setting found" for name in unknown]
        return "FAIL", details
    if unknown:
        return "NO EVIDENCE", [f"{name}: no Telnet setting found" for name in unknown]
    return "PASS", [f"Telnet is disabled on all {len(devices)} devices and servers"]


def main():
    try:
        with urlopen(API_URL, timeout=10) as response:
            company = json.load(response)
    except (OSError, ValueError) as error:
        print("SCAN FAILED: could not get data from the API.")
        print(f"Reason: {error}")
        sys.exit(1)

    result, details = check_telnet(company)
    print(f"Telnet disabled (PR.DS-02): {result}")
    print(f"Scan date: {company.get('scan_date', 'unknown')}")
    for line in details:
        print(f"  - {line}")


if __name__ == "__main__":
    main()
