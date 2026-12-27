# H-1054 Example: Move-In Inventory Checklist (PAS v3)

This directory separates **public article copy** from **internal editorial review evidence**:

- [`public-articles.md`](public-articles.md) — exact byte-for-byte copy of the evaluated EN / BM Malaysia / ZH-MY Simplified article bodies (`23,677` bytes, SHA-256: `d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec`). Contains no internal headers or review metadata.
- [`../v3-internal-review-notes.md`](../v3-internal-review-notes.md) — shared internal revision notes, editorial checks, package metadata, and MAYA AI calibration-pass evidence for both v3 deliverables. **Do not publish.**

## Origin & Review Status

- **Authoring origin:** Drafted directly inside an OpenCode session using `opencode/deepseek-v4.1-flash-free` from local H-1054 Planner output (`h1054-two-briefs-planner-output.json`). It is **not** an automated `DahlProvider` / `ruumi-seo marketing` normal Writer run.
- **Validation package metadata:** `pkg-251b2a225432`, digest `251b2a2254320c1831a39ff8787a3c2bc0760f89a384a87a484f2321bcb29582`, formula `PAS` (validated via `write_marketing_package(brief, article_override=...)`; `provider: article_override`).
- **Ruumi links verified in baseline:** `https://ruumi.com.my/user-guide`, `https://ruumi.com.my/property`.
- **MAYA AI calibration-pass review** (persona `independent_editorial_reviewer`, request `msg_f17133ce0925`, reply `msg_7ff4b595c177`):
  - EN: **4.00/5** — calibration pass
  - BM Malaysia: **3.85/5** — calibration pass
  - ZH-MY Simplified: **4.00/5** — calibration pass
  - Key finding resolved: `HS03` closed after aligning toilet flush check instructions, `Rental Agreement` local labels, sample inventory row table, and separating acknowledgment of receipt from agreement with contents.
- **Release status:** **Not release-ready.** `HS07` manual human fact-check, final source and CMS preview verification, native BM/ZH-MY sign-off, evidence ledger bound to the final digest, fixed 2-of-3 independent voting, and Publisher authorization remain open.
