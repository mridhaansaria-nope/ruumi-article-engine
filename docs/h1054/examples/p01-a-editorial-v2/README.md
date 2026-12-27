# H-1054 Example: P01 Condition A Move-In Inventory Checklist (Post-Experiment Editorial Revision v2)

This directory separates **public article copy** from **internal editorial review evidence**:

- [`public-articles.md`](public-articles.md) — exact byte-for-byte copy of `P01-A-editorial-v2.md` (`30,759` bytes, SHA-256: `d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b`). Pure EN / BM Malaysia / ZH-MY Simplified article bodies with no internal headers, review metadata, or raw traces.
- [`internal-review-record.md`](internal-review-record.md) — separated internal evidence covering MAYA re-review (`msg_157ed3587b36` and `msg_26631f634af2`), scores (`4.40/5` per locale), `HS03` closure, open `HS07` and release gates, preserved original blind A/B scores, and portable evidence ledger/source references. **Do not publish.**

## Origin & Review Status

- **Artifact classification:** **Post-experiment editorial revision** of P01 Condition A (`outputs/P01-A-rerun.md`, SHA-256 `608bbd07f59a9d19045dc647a8ec0eb2d91ed39d2b4e0817da70889e1332f15b`). It is **not** a fresh A/B experiment run, **not** a repeat model run (`0` new model calls / cost), and **not** an automated `DahlProvider` / `ruumi-seo marketing` normal Writer run.
- **Original blind A/B experiment scores (preserved intact, external comparison `msg_f04affb7fc4f` / `msg_5a75119c1baf`):**
  - Condition A (`ruumi-arc`, blind label `Y`): EN **4.00**, BM Malaysia **3.85**, ZH-MY Simplified **3.85** (`Revise`)
  - Condition B (empty skill source control, blind label `X`): EN **3.25**, BM Malaysia **3.25**, ZH-MY Simplified **3.25** (`Revise`)
- **Post-experiment MAYA re-review of `P01-A-editorial-v2.md`** (`msg_157ed3587b36`, `msg_26631f634af2`):
  - EN: **4.40/5** — AI calibration pass
  - BM Malaysia: **4.40/5** — AI calibration pass
  - ZH-MY Simplified: **4.40/5** — AI calibration pass
  - `HS03` **closed** (stopcock / electrical panel limited to location and access with no function test; meter readings sent only when requested through the designated channel; damaged fixtures reported rather than tested; summary and step 10 aligned).
- **Ruumi links verified in baseline & live check (product labels only):** `https://ruumi.com.my/user-guide`, `https://ruumi.com.my/property`.
- **Bundling boundary:** Raw traces, sanitized JSONL traces, browser capture dumps, work snapshots, and the full 65 KB machine ledger JSON are intentionally **not** bundled here.
- **Release status:** **Not release-ready.** `HS07` manual human fact-check, native BM/ZH-MY sign-off, final source and CMS preview verification, evidence ledger bound to the final digest, fixed 2-of-3 independent voting, and Publisher authorization remain open.
