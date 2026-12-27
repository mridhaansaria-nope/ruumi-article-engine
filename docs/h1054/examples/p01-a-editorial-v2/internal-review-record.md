# H-1054 Internal Review Record: P01-A-editorial-v2 (Post-Experiment Editorial Revision)

**Internal only — do not publish.**

- **Public copy path:** [`public-articles.md`](public-articles.md) (byte-for-byte copy of source file `P01-A-editorial-v2.md`)
- **Bytes / lines:** `30,759` bytes / `275` lines
- **SHA-256:** `d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b`
- **Revision date:** 2026-12-27 (MYT, UTC+08:00)
- **Classification:** **Post-experiment editorial revision** of P01 Condition A only (`outputs/P01-A-rerun.md`, unchanged SHA-256 `608bbd07f59a9d19045dc647a8ec0eb2d91ed39d2b4e0817da70889e1332f15b`). Not a new model run (`model_calls_in_revision: 0`, cost `0`), not a repeat A/B test, and **not** an automated `DahlProvider` / `ruumi-seo marketing` normal Writer run.

## 1. MAYA Re-Review Record (v2 Revision)

- **Orca message references:** `msg_157ed3587b36` and `msg_26631f634af2`
- **Evaluated file SHA-256:** `d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b`
- **Scores (per locale):**

| Locale | Score | Calibration Status |
|---|---:|---|
| EN | **4.40/5** | AI calibration pass (post-experiment editorial revision) |
| BM Malaysia | **4.40/5** | AI calibration pass (post-experiment editorial revision) |
| ZH-MY Simplified | **4.40/5** | AI calibration pass (post-experiment editorial revision) |

- **Hard stop status:**
  - **`HS03`: Closed.** Step 6 limits stopcock and consumer unit/electrical panel checks to location and accessibility only (no function test), meter readings are sent only if requested by the provider/landlord through the specified channel with screenshot/receipt kept, step 4 instructs readers not to use or test damaged fixtures and to report them, and the quick summary and step 10 align on keeping the acknowledgment as a separate document from the signed tenancy agreement in the same folder.
  - **`HS07`: Open.** Manual human fact-check has **not** been performed.
- **Open release gates (not release-ready):**
  - `HS07` manual human fact-check
  - Native BM Malaysia sign-off
  - Native ZH-MY Simplified sign-off
  - Final source and CMS metadata/preview verification
  - Evidence ledger bound to the final CMS package digest
  - Fixed 2-of-3 independent release voting
  - Publisher authorization

## 2. Original Blind A/B Experiment Scores (Preserved Intact)

The post-experiment editorial revision does **not** alter, replace, or re-grade the original P01 fresh-pair blind A/B comparison (MAYA request `msg_f04affb7fc4f`, reply `msg_5a75119c1baf`). Both original artifacts required revision and neither was release-ready:

| Condition | Blind Label | Source Artifact SHA-256 | EN | BM Malaysia | ZH-MY Simplified | Original Calibration |
|---|---|---|---:|---:|---:|---|
| A (with `ruumi-arc` v5 bundle) | `Y` | `608bbd07f59a9d19045dc647a8ec0eb2d91ed39d2b4e0817da70889e1332f15b` | 4.00 | 3.85 | 3.85 | Revise |
| B (empty skill source control) | `X` | `eee6f0399fc417d21cb2f7455ab9c1570a132128e4a3f85133f7b8e78b1aa686` | 3.25 | 3.25 | 3.25 | Revise |

- Original fresh-pair experiment verdict remains `SINGLE_FRESH_PAIR_RETAINED_NOT_GRADED` (original CSV SHA-256 `42f14217c3d595a53f702dd462d6cb061af5123e7b0a63d6cf72c36dba85546e`; deterministic rubric/judge fields remain `NOT_RUN`).
- Condition B exited `1` on a post-completion Web Search input cancellation after saving its article; Condition A exited `0`.

## 3. Portable Evidence Ledger & Source References

Summary of the 5 structured ledger entries from external artifact `P01-A-editorial-v2-ledger.json` (SHA-256 `b68890f9c8c8906e445fc13f950deb29d10644328991b5cd4b3c136a64e57787`; full 65 KB file intentionally not bundled):

| ID | Claim / Role | Category | Status | Source URL & Observed Labels | Accessed / Provenance |
|---|---|---|---|---|---|
| E1 | Ruumi User Guide, Rental Agreement section, lists `"Signing the Agreement"` and `"Signed and Downloading"`. | `product_guide` | `verified` (product label only; non-human) | `https://ruumi.com.my/user-guide` (`Rental Agreement`, `Signing the Agreement`, `Signed and Downloading`) | Live Orca Browser read `2026-12-27T11:50:52+08:00` (capture SHA-256 `55573ba7882ce4f7f98bfd2b79b279faaccd2d441e28cfbc7c455a4d272c1f11`); prior baseline check `2026-12-26`. BM/ZH parentheticals translate the EN UI labels. |
| E2 | Ruumi Property Search opens the `"Find Rentals in Malaysia"` page. | `product_guide` | `verified` (product label only; non-human) | `https://ruumi.com.my/property` (`Find Rentals in Malaysia`) | Live Orca Browser navigation/read `2026-12-27T11:50:58+08:00` (capture SHA-256 `65f19986a2463261c1314720f77c491f1caa414bc0f525f8c2fe0aaeef5e82d7`); prior baseline check `2026-12-26`. |
| E3 | Sofa stain scenario illustrating how a dated photo and written line preserve move-in condition. | `hypothetical_example` | `hypothetical` | None (explicitly framed hypothetical scenario in EN/BM/ZH) | Not a real tenant story, testimonial, or legal finding. |
| E4 | Practical inventory steps and wording examples checkable against agreement, unit, inventory list, meter, keys, and receipts. | `operational_advice` | `hedged` | None (no statutory form, tax, stamp-duty, deposit-outcome, notice-period, or legal-validity claim) | Includes step 4 damaged-fixture safety instruction and step 6 location/access-only boundary. |
| E5 | Written acknowledgment of receipt is separate from agreement with individual entries; documents kept separate in the same folder. | `operational_advice` | `hedged` | None (document-organization practice only) | No legal-validity claim. |

- **Reviewer recorded for E1/E2 in source ledger:** `REIN (automated assistant; non-human)` — product-label verification only, **not** human fact-check sign-off (`HS07`).
- **External provenance digests (not bundled):**
  - Browser evidence summary (`P01-A-editorial-v2-browser-evidence.json`): `edb01372a044d11b7737167e91aea61b3585a4970fddc58af538b4e3536b4b19`
  - Offline validation summary (`P01-A-editorial-v2-validation.json`): `892fa0e0ccabc0e56e2d0c133503fb33e00f9b9452677b4cda3e134e6c33c3fc`
  - Source revision report (`P01-A-editorial-v2-review-report.md`): `0615fcbc65f909102a599629236bf0c25df761c354dc06f8c9267a3ece6cc3b4`
  - External blind review result (`P01-blind-review-result.md`): `f3ca2b69fcee64d6994b98d405a36870cf75e9604a2eb990263956bb7cdb33e2`

## 4. Revision Changes & Offline Verification Summary

- **Applied revisions (`32` line blocks / `45` changed line pairs: EN `9`, BM `22`, ZH `14`):**
  1. `HS03` step 6: stopcock and consumer unit/electrical panel location & access only (no function test); meter readings sent only if requested via the specified channel with screenshot/receipt saved.
  2. Quick summary & step 10: acknowledgment kept as a separate document from the signed tenancy agreement inside the same folder; utility table rows and tick list aligned.
  3. Step 4 safety: do not use or test fixtures that look damaged; note location and report to landlord or property agent; common-mistakes bullet aligned.
  4. BM/ZH polish: tightened natural phrasing without altering meaning or evidence boundaries.
  5. Evidence binding: only two Ruumi-specific claims (E1/E2) retained, quoting exact EN UI labels with parenthetical BM/ZH glosses; non-legal/financial disclaimers intact in all locales.
- **Structural parity & offline engine checks:** Each locale has `10` section H2s, `10` numbered steps, `3` tables, `6` checkboxes, and both verified Ruumi links (`https://ruumi.com.my/user-guide`, `https://ruumi.com.my/property`). Bundled offline validation reported `engine_contract_valid: true`, `automated_checks_clean: true`, `hard_stops: []`, `warnings: []`, `has_cross_locale_conflict: false`, and `has_unverified_material_claim: false`.
- **Intentionally excluded from bundle:** Raw stdout/stderr logs, sanitized JSONL traces, browser capture JSON dumps, full 65 KB machine ledger JSON, work snapshots, and local machine paths.

This record documents MAYA's AI re-review and portable provenance only. It does **not** certify human fact-checking (`HS07`), native BM/ZH-MY sign-off, independent 2-of-3 release voting, CMS readiness, or publication approval.
