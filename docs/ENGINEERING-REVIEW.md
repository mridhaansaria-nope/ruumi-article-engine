# Engineering assessment

Reviewed: 12 December 2026. Scope: current source and local tests, not an independent penetration test or production certification.

## Verdict

**A reasonable small, supervised batch-tool foundation, but not yet a production-hardened article system.** Several good practices are present; important enforcement and reliability gaps remain. Documentation describes an operator workflow, not automatic guarantees.

## What is already good

- Standard-library core with clear CLI, pipeline, config and provider boundaries; Pillow is optional for delivery image decoding.
- Explicit approval gate and category allowlist before generation.
- Mock mode by default; live generation requires explicit credentials.
- Strict field/locale validation and placeholder rejection.
- Append-only checkpoint events and resume with revalidation.
- Bounded article count, retry count and key rotation.
- Sanitized provider error messages and checks against returned credential leakage.
- Unit coverage includes contracts, approval, resume, provider parsing, key handling, clustering and delivery validation; 34 tests pass locally.
- No automatic CMS publishing; credentials and private batch data excluded from Git.

## Priority gaps

| Priority | Finding | Consequence / next improvement |
| --- | --- | --- |
| Resolved (Stage A) | Live prompt previously omitted `editorial_notes` and `topic_candidate` | Both are now passed as editorial data through generation and the optional humanizer pass. They remain model input, not a security boundary or guarantee of compliance. |
| Resolved (Stage B) | Dahl pricing is unknown | Dahl cost is now reported as `null`, not `$0`; the batch dollar cap cannot enforce actual Dahl spend. Use provider billing controls and bound batch size/retries. |
| High | Structural validation is not editorial validation | Arithmetic, legal claims, source validity, product claims and translation completeness still need human checks. Add narrowly scoped checks without promising automatic truth detection. |
| Resolved (Stage B) | Provider errors and retry behavior | Checkpoints retain sanitized error messages/status only. Network and selected HTTP transient failures retry with capped exponential delay; validation and other client failures stop retrying. No raw response or credentials are recorded. |
| Resolved (Stage B) | Endpoint transport and response size | Dahl requires HTTPS except loopback HTTP for local development; response bodies are capped at 10 MB. |
| Resolved (Stage C) | Batch output concurrency and final-file interruption | An exclusive output-directory lock rejects concurrent runs; final JSON/NDJSON/report replacements are atomic. A crash can leave a stale lock, which requires verified manual cleanup; checkpoints remain append-only. |
| Resolved (Stage D) | Delivery package/ZIP consistency was manual | A separate validator now checks manifest declarations, exact file allowlists, JSON consistency/contracts/locales, decoded WebP dimensions, ZIP integrity and unsafe entries. It does not independently verify sources, provenance truth, copyright or visual quality. |
| Resolved (Stage E) | No repository CI workflow was included | GitHub Actions now runs the Python 3.14 test suite and offline example on pushes and pull requests. |
| Low | Provider adapter name and default User-Agent are provider/curl-specific | Naming and diagnostics are confusing. Prefer an explicit engine User-Agent and clarify adapter versus endpoint configuration. |

## What this review does not claim

No live provider call, full endpoint security assessment, load test, independent plagiarism check, legal review, native-language certification or image-rights verification was performed for this assessment. Passing tests does not remove these limits.

Completed approved stages: editorial brief propagation; safe provider diagnostics, bounded retries and transport limits; exclusive output locking and atomic final outputs; delivery package validation; and Python 3.14 CI with an offline smoke run. Keep future changes test-driven and avoid adding frameworks solely for a small CLI.
