"""Stable IDs are part of the case history; never recycle them for other topics."""

ARTICLES = (
    (1, 'Password Reset', 'Reset a forgotten password', 'Open the company password reset portal on a trusted device. Verify your identity there and choose a new unique password. Never email a password or verification code.', 'password|forgotten|forgot|expired password|password reset|credentials expired'),
    (2, 'Password Reset', 'Unlock a locked account', 'Stop repeated sign-in attempts. Use the company self-service account unlock option; if it is unavailable, contact the service desk for identity verification.', 'locked out|locked|lockout|account lock|account blocked|too many attempts|unlock'),
    (3, 'Password Reset', 'Recover multi-factor authentication', 'Use an enrolled backup verification method on the company sign-in page. If no method is available, ask the identity desk to verify you and re-enroll your device.', 'mfa|2fa|authenticator|multi factor|two factor|verification code|new phone'),
    (4, 'Password Reset', 'Troubleshoot sign-in credentials', 'Check the username and keyboard layout on the company sign-in page. If sign-in still fails, use account recovery rather than repeating attempts.', 'sign in|login|log in|invalid credentials|cannot access my account|authentication failed'),
    (5, 'VPN Support', 'Restore VPN connectivity', 'Verify internet access, then reconnect using the managed VPN client and your company profile. If it still fails, send the error code and time to the network desk.', 'vpn|virtual private network|remote access|tunnel|globalprotect|anyconnect'),
    (6, 'VPN Support', 'Diagnose intermittent VPN disconnects', 'Test on a stable network, reconnect the managed VPN client, and record the time of any disconnects for the network desk.', 'vpn drops|disconnects|disconnecting|drops|intermittent|keeps dropping|unstable tunnel'),
    (7, 'VPN Support', 'Renew a VPN certificate', 'Check the device clock and sync the device in the company management portal. Ask the network desk to renew the managed VPN certificate if it remains expired.', 'certificate|cert expired|vpn certificate|expired cert'),
    (8, 'VPN Support', 'Reach internal resources over VPN', 'Confirm the VPN shows connected and try the internal hostname again. Report the affected internal site to the network desk; do not change managed DNS settings.', 'intranet|internal site|internal resources|internal hostname|dns|network drive'),
    (9, 'Outlook Support', 'Restore Outlook startup', 'Try Outlook on the web to check mailbox access. Restart the desktop client and report any startup error if it still will not open.', 'outlook|mail client|mailbox|email client|outlook crashes|outlook startup'),
    (10, 'Outlook Support', 'Resume mail synchronization', 'Check that Outlook is online and compare the inbox with Outlook on the web. Run Send/Receive and report any synchronization error.', 'sync|synchronization|not receiving|not updating|missing emails|inbox|not getting emails|receive mail'),
    (11, 'Outlook Support', 'Release messages stuck in the outbox', 'Check that Outlook is online. Review the unsent message for oversized attachments, then retry Send/Receive. Use Outlook on the web if sending still fails.', 'outbox|stuck sending|cannot send|not sending|unsent|send email|send emails|send mail'),
    (12, 'Outlook Support', 'Manage mailbox storage', 'Check mailbox storage usage, archive eligible items per company policy, and request a quota review if storage remains full.', 'quota|mailbox full|mailbox storage|mailbox is full|storage limit'),
    (13, 'Outlook Support', 'Resolve calendar or meeting issues', 'Compare the meeting in Outlook on the web and the desktop calendar. Ask the organizer to resend the invitation if it is missing in both.', 'calendar|meeting invite|invitation|shared calendar'),
    (14, 'Hardware Request', 'Request a laptop replacement', 'Open a hardware request with the asset tag and symptoms. Back up work using approved storage and await instructions before returning the laptop.', 'laptop|computer|notebook|replacement|workstation|broken screen'),
    (15, 'Hardware Request', 'Troubleshoot printer problems', 'Check the printer status and selected queue, then try a test page. If printing still fails, include the printer asset tag in a hardware ticket.', 'printer|print queue|printing|paper jam|toner'),
    (16, 'Hardware Request', 'Request a peripheral or monitor', 'Submit a hardware catalog request specifying the accessory and device model. For a faulty item, include its asset tag and symptoms.', 'dock|docking|monitor|keyboard|mouse|headset|webcam|peripheral|external display'),
    (17, 'Hardware Request', 'Report battery or power failure', 'Save work if possible and check the approved power adapter. For a damaged or swollen battery, stop using the device and contact the hardware desk.', 'battery|charger|charging|power adapter|not powering|power failure'),
    (18, 'Software Installation', 'Install approved software', 'Search the company software catalog for the application and start the approved installation. If it is not listed, submit a request with the application name and business need.', 'install|installation|software|application request|app store|setup|deploy application'),
    (19, 'Software Installation', 'Request Teams access', 'Check for Microsoft Teams in the company app portal. If access is denied, request Teams entitlement from your workspace administrator.', 'teams|microsoft teams|teams access'),
    (20, 'Software Installation', 'Request a software license', 'Submit a license request with the product, edition, and business justification. Wait for approval before attempting activation.', 'license|licence|activation|entitlement|subscription'),
    (21, 'Software Installation', 'Repair a failed application update', 'Restart the device after saving work and retry the update from the managed software catalog. Report the application version and error code if it fails again.', 'update|upgrade|patch|installer failed'),
    (22, 'Escalation', 'Escalate an unresolved service issue', 'Route the case to a service desk specialist. Include the impact, approximate start time, and any existing ticket number; do not include credentials.', 'escalate|escalation|supervisor|manager|unresolved|urgent escalation|second level'),
    (23, 'Escalation', 'Coordinate a major service outage', 'Notify the incident desk using the approved urgent channel. Provide the affected service, scope, and start time so the incident lead can coordinate recovery.', 'outage|company wide|everyone affected|production down|major incident|all users'),
    (24, 'Escalation', 'Report a suspected security incident', 'Contact the security response team through the approved reporting channel. Avoid interacting with suspicious links and do not send passwords or authentication codes.', 'phishing|compromised|breach|malware|ransomware|security incident|suspicious link'),
)


def main():
    import argparse
    from app.database.db import Store

    parser = argparse.ArgumentParser(description='Initialize a service desk SQLite database.')
    parser.add_argument('path')
    Store(parser.parse_args().path).initialize()


if __name__ == '__main__':
    main()
