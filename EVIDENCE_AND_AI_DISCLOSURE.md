# Evidence and AI disclosure

## Evidence levels

AcceptIQ distinguishes tester self-report, reviewed artifact evidence, consented browser-session evidence, and authenticated backend outcome events. A higher technical assurance level does not prove the physical identity or intent of a person, and an artifact hash proves integrity after capture rather than authenticity. Readiness uses persisted assignments, evidence, issue, and release records; browser screenshots and AI output do not independently authorize approval.

## Human decisions

Business analysts review requirement and checklist drafts. Authorized business owners approve or reject releases. AI does not make release decisions, change test outcomes, trigger retests, or grant sign-off.

## AI modes

Requirement extraction supports explicitly selected fixture, heuristic, and live-provider modes. Fixture output is deterministic demonstration data. Heuristic output is rule-based. Live mode may transmit document text to a configured external provider after authorization; provider configuration and tenant policy must be reviewed before use. A fixture is not evidence that a live provider integration works.

Documents are untrusted input. Pattern-based injection warnings are not a complete prompt-injection defense. Review generated criteria and their source excerpts before use.
