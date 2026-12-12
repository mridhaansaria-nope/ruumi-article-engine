# Engineering assessment

Reviewed: 12 December 2026. Scope: current source and local tests, not an independent penetration test or production certification.

## Verdict

**A reasonable small, supervised batch-tool foundation, but not yet a production-hardened article system.** Several good practices are present; important enforcement and reliability gaps remain. Documentation describes an operator workflow, not automatic guarantees.

## What is already good

- Small standard-library implementation with clear CLI, pipeline, config and provider boundaries.
- Explicit approval gate and category allowlist before generation.
- Mock mode by default; live generation requires explicit credentials.
- Strict field/locale validation and placeholder rejection.
- Append-only checkpoint events and resume with revalidation.
- Bounded article count, retry count and key rotation.
- Sanitized provider error messages and checks against returned credential leakage.
- Unit coverage for contracts, approval, resume, provider parsing, key handling and clustering; 28 tests passed in the local run.
- No automatic CMS publishing; credentials and private batch data excluded from Git.

## Priority gaps

| Priority | Finding | Consequence / next improvement |
| --- | --- | --- |
| High | Live prompt includes keyword, audience, location and locale, but omits `editorial_notes` and `topic_candidate` | Approved angles, templates and safety restrictions may never reach the model. Pass the approved brief through generation and humanization, with a regression test. |
| High | Provider cost estimate is fixed at zero | The configured dollar budget does not cap actual spending. Capture usage/cost where reliable, or clearly require an external provider budget. |
| High | Structural validation is not editorial validation | Arithmetic, legal claims, source validity, product claims and translation completeness still need human checks. Add narrowly scoped checks without promising automatic truth detection. |
| Medium | Failed checkpoints retain generic errors without safe response diagnostics | Invalid-slug failures are difficult to diagnose and lead to wasteful retries. Record redacted failure context or an opt-in private diagnostic artifact. Never log credentials. |
| Medium | Retry loop has no backoff/jitter or explicit transient/permanent classification | Immediate retries can amplify rate limits and repeatedly retry non-recoverable validation failures. Respect retry guidance and separate failure classes. |
| Medium | Endpoint is accepted without an HTTPS-only policy | Misconfiguration can send credentials over an insecure endpoint. Validate transport; permit local development exceptions only explicitly. |
| Medium | Network response reads are not size-bounded | A faulty endpoint can consume excessive memory. Bound response size for this JSON workload. |
| Medium | No concurrent-writer protection or atomic final-output replacement | Two processes or interruption can damage output consistency. Enforce one writer and write final files atomically. |
| Medium | No repository CI workflow is included | Local test success is not a continuous gate. Add a minimal Python 3.14 test job when CI is authorized. |
| Medium | Image/ZIP validation is a documented operator procedure, not a reusable engine command | Packaging mistakes remain possible. A small separate delivery validator is more appropriate than claiming the generation validator covers images. |
| Low | Provider adapter name and default User-Agent are provider/curl-specific | Naming and diagnostics are confusing. Prefer an explicit engine User-Agent and clarify adapter versus endpoint configuration. |

## What this review does not claim

No live provider call, full endpoint security assessment, load test, independent plagiarism check, legal review, native-language certification or image-rights verification was performed for this assessment. Passing tests does not remove these limits.

Recommended order: propagate briefs → improve failure diagnostics/retry policy → enforce secure transport and response limits → add CI → add a small delivery validator. Keep changes test-driven and avoid adding frameworks solely for a small CLI.
