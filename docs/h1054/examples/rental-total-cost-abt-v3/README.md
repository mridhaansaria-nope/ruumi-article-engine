# H-1054 Example: Rental Total Cost Comparison (ABT v3)

This directory separates **public article copy** from **internal editorial review evidence**:

- [`public-articles.md`](public-articles.md) — exact byte-for-byte copy of the evaluated EN / BM Malaysia / ZH-MY Simplified article bodies (`35,165` bytes, SHA-256: `8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b`). Contains no internal headers or review metadata.
- [`../v3-internal-review-notes.md`](../v3-internal-review-notes.md) — shared internal revision notes, threshold/sensitivity derivations, package metadata, and MAYA AI calibration-pass evidence for both v3 deliverables. **Do not publish.**

## Origin & Review Status

- **Authoring origin:** Drafted directly inside an OpenCode session using `opencode/deepseek-v4.1-flash-free` from local H-1054 Planner output (`h1054-two-briefs-planner-output.json`). It is **not** an automated `DahlProvider` / `ruumi-seo marketing` normal Writer run.
- **Validation package metadata:** `pkg-a976ae439587`, digest `a976ae43958736b4d0b20f57c574f63dda99e38352a632a2a5df87c048f30ef2`, formula `ABT` (validated via `write_marketing_package(brief, article_override=...)`; `provider: article_override`).
- **Ruumi link verified in baseline:** `https://ruumi.com.my/property`.
- **MAYA AI calibration-pass review** (persona `independent_editorial_reviewer`, request `msg_f17133ce0925`, reply `msg_7ff4b595c177`):
  - EN: **4.15/5** — calibration pass
  - BM Malaysia: **4.00/5** — calibration pass
  - ZH-MY Simplified: **4.00/5** — calibration pass
  - Key finding resolved: `HS02` closed after replacing generalizations (`usually`/`biasanya`/`通常`) with conditional conclusions. MAYA verified hypothetical break-even checks: under Rapid Bulanan with Unit B utilities at `RM205`, a `RM80` commute ties; under My50 with Unit B utilities at `RM160`, a `RM25` commute ties.
- **Release status:** **Not release-ready.** `HS07` manual human fact-check, final source and CMS preview verification, native BM/ZH-MY sign-off, evidence ledger bound to the final digest, fixed 2-of-3 independent voting, and Publisher authorization remain open.
