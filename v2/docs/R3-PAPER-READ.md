# R3.1 read-only paper candidate

26 December 2026 · Local base 3ceae40 · No release or activation authority

## Boundary

A dedicated one-shot process (qs_v2.operating.paper_sync) reads account, positions and open orders over HTTPS. It uses the paper hostname only, refuses redirects, rejects incomplete results at the 500-order limit and does not retry or submit. The Labs worker and public routes cannot trigger the process. Future providers implement PaperReader with a separate binding, credentials, provider-specific validation and mapping. Only Alpaca USD is implemented.

The additive SQLite paper_views table is separate from generic records, exports and the order ledger. A refresh invalidates the prior view before network I/O. Queries require workspace, provider and expected account ID plus current operate permission. The dashboard expires data after 30 seconds. Refresh reads saved data only. The database still holds private financial information after expiry. Protect database access, retention and backups before connecting any account.

A successful read alone leaves reconciliation pending. The comparator accepts an independent projection for cash, positions and open orders. The one-shot entry point has no independent ledger projection yet. Never use research balances as that projection. Sequential provider reads are not an atomic broker statement.

## Before any separate connection approval

- Keep all gates off. Do not put credentials in code, the browser, Next environment, shell arguments or logs. Only the isolated reader process may receive QS_PAPER_KEY and QS_PAPER_SECRET through secret management.
- The trusted installation must bind QS_PAPER_WORKSPACE and QS_PAPER_ACCOUNT_ID consistently. Only one binding per installation is supported. The web server must receive QS_SESSION_ACTOR, QS_SESSION_EXPIRES_UNIX and QS_SESSION_SHA256 from trusted session provisioning. No cookie issuer is implemented here. An upstream authenticated issuer must issue a high-entropy opaque __Host-qs-session cookie using HTTPS, Secure, HttpOnly, SameSite=Strict and Path=/, with no Domain. Use a 32-byte random token encoded as unpadded base64url. Provision only the SHA-256 hex digest on the web server. Rotate and revoke on logout. This single-operator bridge is unsuitable for customer access.
- Requests cannot override workspace or actor. The legacy disconnected owner view remains available only without session or account configuration and with brokerage disabled. Keep the existing private access boundary. Do not expose this mode to customers.
- Run hosted qa-01 checks with isolated fixtures for missing or revoked sessions, stale views, wrong account, refresh failure, route isolation and unchanged Labs. Verify host separation and safe secret injection. Require separate owner approval before any account read. No order authority is included.
- Rollback by stopping the isolated reader, disabling the connection gate and restoring the prior application revision. The additive table can remain in place. Do not switch traffic or delete records as part of testing.
