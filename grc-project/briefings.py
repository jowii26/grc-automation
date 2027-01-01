# One risk briefing for each control. Edit these in your own words.
BRIEFINGS = {
    "Admin MFA": {
        "rating": "High", "owner": "IT Administrator",
        "risk": "A stolen password gives someone full admin access.",
        "fix": "Turn on MFA for the account.",
        "safeguard": "Limit where the admin can sign in from.",
        "prevention": "Require MFA when admin accounts are created.",
        "good": "Quick fix.", "bad": "The highest level of access is exposed."},
    "Inactive accounts": {
        "rating": "Medium", "owner": "IT Administrator",
        "risk": "Someone takes over an account nobody is watching.",
        "fix": "Disable the account.",
        "safeguard": "Reset the password and watch for logins.",
        "prevention": "Disable accounts when people leave and review monthly.",
        "good": "Quick, low-impact fix.", "bad": "Nobody noticed the account."},
    "Telnet disabled": {
        "rating": "High", "owner": "Network Administrator",
        "risk": "An admin password is captured on the network.",
        "fix": "Confirm SSH works, disable Telnet and change passwords.",
        "safeguard": "Allow access only from a management network.",
        "prevention": "Set up new devices with Telnet off.",
        "good": "SSH is available.", "bad": "Passwords may already be exposed."},
    "Storage encryption": {
        "rating": "High", "owner": "Systems Administrator",
        "risk": "Customer data can be read if the storage or a copy of it is taken.",
        "fix": "Turn on encryption for the sensitive storage.",
        "safeguard": "Restrict who can reach the storage.",
        "prevention": "Encrypt new storage by default.",
        "good": "Often a built-in setting.", "bad": "Sensitive data is unprotected."},
    "Logging": {
        "rating": "Medium", "owner": "Systems Administrator",
        "risk": "An attack or mistake cannot be detected or investigated.",
        "fix": "Turn on logging and keep logs for 90 days.",
        "safeguard": "Manually review the device and save copies of its logs.",
        "prevention": "Include logging in the standard device setup.",
        "good": "Usually a simple setting.", "bad": "Past activity may be lost."},
    "Recent backups": {
        "rating": "High", "owner": "Systems Administrator",
        "risk": "A failure loses days of data.",
        "fix": "Run a backup and confirm it finished.",
        "safeguard": "Copy critical data manually.",
        "prevention": "Alert on missed backups and test restores.",
        "good": "Earlier backups exist.", "bad": "Recent work is unprotected."},
}
