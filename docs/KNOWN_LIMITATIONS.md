# Known limitations

- A source audit is not an end-to-end verification. Current tests and build checks must be run for each release.
- Sign-off reports retain local download paths while also uploading remote copies. Make the adapter the source of truth and verify retrieval and retention.
- Jira destination validation is implemented, but DNS-level validation, retries, and reconciliation are not verified.
- The support inquiry route has no rate limiting or retention/deletion workflow. Detailed inquiry access is restricted to superusers.
- Document prompt-injection detection is pattern-based and cannot guarantee that untrusted instructions have no effect on a model.
- Provider-backed AI, SMTP, Jira, Supabase storage/database, and production deployment were not verified by this local source review.
- The Playwright suite contains journeys that rely on prepared app state; it is not a self-contained complete UAT lifecycle test.
- Existing Git `main` history contains a credential-like test literal and identifying artifacts. Do not push it to a public destination; rotate the credential if it was valid.
- No project license has been selected.
