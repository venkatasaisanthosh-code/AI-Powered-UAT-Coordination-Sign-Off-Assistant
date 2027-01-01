# Final quality report

## Classification: NOT READY

This is a verification checkpoint, not a release certification. The working tree is on `public-prep`; no commit or push was made.

## Verified

- Backend suite: 169 passed, 14 warnings.
- Focused tests for the anonymized student-portal fixtures: 23 passed, 1 warning.
- TypeScript check and frontend production build passed; Vite reports a chunk above 500 kB.
- Frontend Biome lint passed with 31 warnings and 9 informational findings. The remaining CSS selector-order and `innerText` findings were reviewed as intentional for the current component rules and rendered-text assertions.
- PostgreSQL 17 disposable migration verification passed: upgrade to head, downgrade to base, re-upgrade to head, and final head check. The temporary database was removed.
- Ruff passes for the modified demo seeder. The full backend Ruff check reports 656 diagnostics.

## Release blockers

- The full Playwright run did not pass: 50 tests were discovered and 17 distinct failure-result contexts were recorded, predominantly because authenticated flows could not log in. The local demo and superuser login probes returned HTTP 401. No aggregate pass count is claimed.
- `npm audit` reports 8 dependency vulnerabilities (1 moderate, 5 high, 2 critical).
- A hardcoded 64-character session-token fallback remains in reachable Git history in a customer-named legacy test. The staged deletion removes the test from the proposed index, but does not remove its historic blob. Revocation or rotation cannot be verified locally.
- Customer-specific identifiers were removed from the current test fixture and defect-register text, but remain in older commits and historical reports.
- Full backend Ruff remains non-clean (656 diagnostics).

## Security and publication status

The current source tree no longer contains the legacy customer name, and the token-bearing Playwright test is deleted in the staged index. The reachable history still contains the token fallback and customer-identifying references in two commits. No history rewrite was performed. Do not publish or commit this release candidate until an authorized owner confirms the credential is revoked/rotated, the release history is sanitized under an approved process, the dependency advisories are resolved, and the authenticated browser suite runs with disposable seeded data.
