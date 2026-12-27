# H-1054 Marketing Skill — Local Implementation Notes

This document describes the offline local H-1054 implementation added to `ruumi-article-engine`. Live services, schedules, CMS connections, publishing, deployment, and remote actions remain disabled.

## Architecture (Single Entry Point)

- Skill definition: [`skills/ruumi-arc/SKILL.md`](../skills/ruumi-arc/SKILL.md) (display title: **ruumi-arc — Article Research & Creation**; CLI subcommand `marketing` and runtime output field `"skill": "ruumi-marketing"` preserved for compatibility)
- Editorial domain contracts: [`src/ruumi_seo_engine/editorial.py`](../src/ruumi_seo_engine/editorial.py)
- Single entry-point runtime (`Planner -> Writer -> Reviewer`): [`src/ruumi_seo_engine/marketing.py`](../src/ruumi_seo_engine/marketing.py)
- CLI subcommand:
  - Offline mock (test/calibration only): `PYTHONPATH=src python3 -m ruumi_seo_engine marketing --request request.json [--output result.json]`
  - Authorized provider (`DahlProvider.generate_marketing`, rejects `article_override`, enforces Reviewer + stub rejection): `PYTHONPATH=src python3 -m ruumi_seo_engine marketing --request request.json --provider dahl --api-key-file /secure/path/provider.key --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL [--humanize] [--strict-humanizer]`

- Three-reviewer orchestration & persona briefs: every review run invokes `orchestrate_three_reviewers` to evaluate all three independent personas (`independent_editorial_reviewer`, `evidence_and_risk_reviewer`, `multilingual_parity_reviewer`), giving each its own `reviewer_brief` (distinct `reviewer_brief_digest`) and an isolated deep-copied package snapshot pinned to the identical `computed_package_digest`. Any external callback response must be a non-empty structured object with exact matching `package_digest` and `reviewer_brief_digest` (and a valid `decision` if supplied); empty, non-object, invalid, or unbound responses hold `release_ready` (`reviewer_panel_invalid_callback_response` / `reviewer_panel_digest_mismatch`). All three are strictly scoped to `editorial_assessment_only` (`publisher_authorized = False`), never auto-approve release voting, and never substitute for human/native sign-offs (`counts_as_human_signoff = False`, `auto_approval_applied = False`). `mock_offline` outputs are explicitly blocked from `release_ready` (`mock_offline_not_release_eligible`). **Offline independence limit:** without external callbacks, CLI runs execute `panel_mode = "automated_offline_panel"`, which splits one deterministic local inspection engine across three role-scoped briefs/views — it is **not** three independently prompted live LLMs and **not** three independent human reviewers.
- Existing modules (`config.py`, `pipeline.py`, `engine.py`, `delivery.py`) remain backward compatible and are reused directly (`EngineConfig`, `MockContentProvider`, `validate_article`, `check_anti_ai_tells`, `slugify`, `valid_category`).

## Calibration Pass vs Release Ready

- **`calibration_pass`** checks editorial rubric quality and content hard stops:
  - unrounded weighted score `>= 3.5` (weights: Intent 20%, Evidence 25%, Original value 15%, Readability 15%, SEO/GEO/AEO 15%, Multilingual 10%; renormalized across core 5 when single-language),
  - every core dimension `>= 3`,
  - `evidence >= 4`,
  - `multilingual >= 3` (for trilingual packages),
  - zero open content hard stops (`HS01`–`HS06`, `HS09`, `HS10`).
- **`release_ready`** additionally requires:
  - native BM Malaysia sign-off,
  - native ZH-MY Simplified sign-off,
  - human review with manual fact-check (`HS07`),
  - metadata and CMS preview verification,
  - evidence ledger reviewer recorded,
  - no claim that engine validation alone suffices (`HS08`),
  - 3-reviewer independent vote (`>= 2` approvals, fixed at the boundary and not overridable via `release_context` or CLI) with canonicalized/alias-deduplicated reviewer identities, pinned to the **recomputed** SHA-256 `package_digest` of the package currently under review, with no unverified material claim and no cross-locale conflict.

Even when `release_ready` is true in local testing, `auto_publish_activated` remains `False`.

## Bundle Contents & Public/Internal Separation

The complete offline H-1054 bundle is indexed in [`skills/ruumi-arc/manifest.json`](../skills/ruumi-arc/manifest.json) with SHA-256 digests and visibility labels:

- **Skill entry point & manifest:** [`skills/ruumi-arc/SKILL.md`](../skills/ruumi-arc/SKILL.md), [`skills/ruumi-arc/manifest.json`](../skills/ruumi-arc/manifest.json).
- **Editorial baseline (internal reference, links relativized):** [`docs/h1054/editorial-baseline.md`](h1054/editorial-baseline.md).
- **Reviewed BAB v2 example (separated):**
  - Public article copy only: [`docs/h1054/examples/move-out-bab-v2/public-articles.md`](h1054/examples/move-out-bab-v2/public-articles.md) (`SHA-256: d47cea59f345ef80949322c2bdc450aef7d6e704c6728e5a97d05e9acda640a3`).
  - Internal review record (do not publish): [`docs/h1054/examples/move-out-bab-v2/internal-review-record.md`](h1054/examples/move-out-bab-v2/internal-review-record.md).
  - Example index: [`docs/h1054/examples/move-out-bab-v2/README.md`](h1054/examples/move-out-bab-v2/README.md).
- **Reviewed v3 examples (separated; MAYA AI calibration pass `msg_f17133ce0925` / `msg_7ff4b595c177`, not release-ready):**
  - Move-in inventory PAS v3 — public copy only: [`docs/h1054/examples/move-in-inventory-pas-v3/public-articles.md`](h1054/examples/move-in-inventory-pas-v3/public-articles.md) (`SHA-256: d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec`, EN/BM/ZH **4.00 / 3.85 / 4.00**); index: [`README.md`](h1054/examples/move-in-inventory-pas-v3/README.md).
  - Rental total-cost ABT v3 — public copy only: [`docs/h1054/examples/rental-total-cost-abt-v3/public-articles.md`](h1054/examples/rental-total-cost-abt-v3/public-articles.md) (`SHA-256: 8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b`, EN/BM/ZH **4.15 / 4.00 / 4.00**); index: [`README.md`](h1054/examples/rental-total-cost-abt-v3/README.md).
  - Shared internal review notes (do not publish): [`docs/h1054/examples/v3-internal-review-notes.md`](h1054/examples/v3-internal-review-notes.md).
- **Post-experiment editorial revision (`P01-A-editorial-v2`; original blind A/B scores intact, not release-ready):**
  - Public article copy only (byte-for-byte `P01-A-editorial-v2.md`): [`docs/h1054/examples/p01-a-editorial-v2/public-articles.md`](h1054/examples/p01-a-editorial-v2/public-articles.md) (`SHA-256: d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b`, MAYA re-review `msg_157ed3587b36` / `msg_26631f634af2`, **4.40/5 per locale**, `HS03` closed, `HS07` open).
  - Internal review record with portable ledger/source references (do not publish; raw traces omitted): [`docs/h1054/examples/p01-a-editorial-v2/internal-review-record.md`](h1054/examples/p01-a-editorial-v2/internal-review-record.md).
  - Example index: [`docs/h1054/examples/p01-a-editorial-v2/README.md`](h1054/examples/p01-a-editorial-v2/README.md).
- **Regression fixtures (no machine paths or live dependencies):**
  - [`tests/fixtures/h1054/rental_checklist_pas.md`](../tests/fixtures/h1054/rental_checklist_pas.md) — exact copy of the H-1054 PAS passing calibration fixture (`SHA-256: 326fd48d80c6d4a40f4c7faed1067aa87c08a09c780b1b108366a9c09abb7276`). Evaluates to **4.20/5**, `calibration_pass = True`, `release_ready = False`.
  - [`tests/fixtures/h1054/rental_checklist_pas_package.json`](../tests/fixtures/h1054/rental_checklist_pas_package.json) — structured intent, evidence ledger, REIN scores, and open release gates for the PAS fixture.
  - [`tests/fixtures/h1054/failing_simulation_325.json`](../tests/fixtures/h1054/failing_simulation_325.json) — failing baseline simulation (**3.25/5**): unverified LHDN stamp duty rate, overstated legal claims, ZH-MY code-switching, BM informal register, missing disclaimer, and cross-locale mismatch.

## Distribution, Agent Discovery & Clean-Checkout Quickstart

1. **Proven offline discovery (full bundle + symlink, no copy-only install):** Extract the complete checkout/bundle to `<BUNDLE_ROOT>` and symlink `<BUNDLE_ROOT>/skills/ruumi-arc` into Codex's skill directory (e.g., `ln -s "$BUNDLE_ROOT/skills/ruumi-arc" "$CODEX_SKILLS_DIR/ruumi-arc"`), keeping `<BUNDLE_ROOT>` intact. Resolve relative links (`../../docs/...`, `../../tests/...`) from the symlink's **physical target**. Do **not** copy `skills/ruumi-arc/` alone — it omits `docs/`, `tests/`, and `src/ruumi_seo_engine/`. Other harnesses that do not follow symlinks or resolve relative links from the physical target must point directly to the full `<BUNDLE_ROOT>` checkout.
2. **Offline CLI execution without `pip`:** Core `marketing` CLI and tests use only the Python 3.14+ standard library. Run from any external working directory via `PYTHONPATH="$REPO_ROOT/src" python3 -m ruumi_seo_engine marketing --request ... --output ...` (no `pip install` needed).
3. **Optional `pip install -e .` (separate from offline path):** `pyproject.toml` does not vendor a build backend; editable installation requires a PEP 517 build backend (such as `setuptools`) pre-installed locally or fetched online. Do not rely on `pip install -e .` for air-gapped offline runs.
4. **Run full test suite from checkout:**

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

5. **Run reproducible offline quickstart (from outside the checkout):** see the explicit commands in [`skills/ruumi-arc/SKILL.md`](../skills/ruumi-arc/SKILL.md#distribution-discovery-installation--quickstart).
5. **Writer path honesty & mock labeling:**
   - `--provider mock` outputs `[UNVERIFIED]` stubs only, explicitly labeled `generation.provider="mock"`, `generation.model="mock-offline"`, `generation.is_mock=true`, `generation.origin="mock_offline"`, and blocked from `release_ready` (`mock_offline_not_release_eligible`).
   - `rental_checklist_pas.md` is a pre-authored calibration fixture (`article_override`).
   - `move-out-bab-v2/public-articles.md`, `move-in-inventory-pas-v3/public-articles.md`, `rental-total-cost-abt-v3/public-articles.md`, and post-experiment revision `p01-a-editorial-v2/public-articles.md` were drafted directly inside OpenCode sessions (`opencode/deepseek-v4.1-flash-free`), **not** by automated `DahlProvider` runs. Original blind A/B scores for P01 (A/Y `4.00/3.85/3.85`, B/X `3.25/3.25/3.25`) remain intact separately from the post-experiment `4.40/5` re-review.
   - The normal automated Writer path for complete live articles is implemented in `DahlProvider.generate_marketing` and verified offline via mocked/loopback HTTP tests; running it live requires an authorized provider endpoint and `--api-key-file` (pricing is unknown to the engine).
   - Keep **public copy** (`public-articles.md` under `move-out-bab-v2/`, `move-in-inventory-pas-v3/`, `rental-total-cost-abt-v3/`, and `p01-a-editorial-v2/`, plus `rental_checklist_pas.md`) strictly separate from **QA/internal outputs** (`internal-review-record.md`, `v3-internal-review-notes.md`, JSON run outputs, checkpoints, test logs, and review reports). Do not publish QA/internal records directly to a CMS.
6. **Per-locale metadata & excerpt evaluation:**
   - `parse_markdown_trilingual_fixture` skips leading legal-disclaimer paragraphs when extracting localized `excerpt` values while retaining the disclaimer inside each locale `body`.
   - **`metaTitle` and `metaDesc` remain single strings** in the existing engine contract (`validate_article`).
     - *Option A (current compatible contract):* keep single primary-language strings in the article JSON and store localized metadata proposals in internal/manifest records (as in `move-out-bab-v2/internal-review-record.md`).
     - *Option B (CMS contract migration, out of scope):* bump to a versioned schema (`schemaVersion: 2`) updating `validate_article`, providers, `delivery.py`, and the CMS importer together.
     - *Blocker for Option B:* requires CMS owner confirmation of the target CMS API schema.

## Explicit Integration Gaps & Blocked Assets

1. **46-strategy catalog:** referenced in the plan (`share.orca.dev` external link), not present locally. No strategy IDs or contracts are fabricated; `StrategyCatalogStatus` reports `unavailable_gap`.
2. **Approved brand assets & design-system JSON:** `ruumi-ux-research/wiki/design-system.json` and an approved brand-voice/logo asset pack are not present in this checkout; only color tokens noted in `docs/WORKFLOW.md` exist here as reference (check current brand guidelines before production).
3. **Authorized zero-new-cost live LLM provider:** not available locally (`DahlProvider` pricing unknown; no API key file or local inference server bundled).
4. **Live URL verification from the publishing environment:** no automatic HTTP checks are added in this build; all cited primary-source and Ruumi URLs must be verified from the actual publishing environment prior to release.
5. **Per-locale `metaTitle`/`metaDesc` CMS schema:** requires CMS owner confirmation before migrating away from single-string engine metadata.
6. **Ruumi Intel API:** not connected locally. `filter_competitor_urls` accepts caller-supplied domains and keeps raw URLs for audit while excluding exact hosts and subdomains from editorial evidence/links.
7. **LHDN 2026 stamp duty PDF:** not extracted or verified locally.
8. **Live SERP / Exa / CMS / staging / scheduler / Search Console:** intentionally disabled in this local build.
9. **Native BM/ZH-MY, human editorial sign-off (`HS07`), and reviewer identity:** modeled as required release gates; ledger reviewer validation is strictly an offline input check rejecting blank/placeholder names (`TBD`, `placeholder`, `pending`, `none`, `null`, etc.), **not** cryptographic or organizational identity verification. Cannot be substituted by automated checks, offline panel runs, or engine validation.
10. **GitLab tooling (`glab`):** locally installed, but configured tokens for `gitlab.com` and `gitlab.ruumi.com.my` are currently reported invalid by `glab auth status`.
