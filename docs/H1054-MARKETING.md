# H-1054 Marketing Skill — Local Implementation Notes

This document describes the offline local H-1054 implementation added to `ruumi-article-engine`. Live services, schedules, CMS connections, publishing, deployment, and remote actions remain disabled.

## Architecture (Single Entry Point)

- Skill definition: [`skills/ruumi-marketing/SKILL.md`](../skills/ruumi-marketing/SKILL.md)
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

## Regression Fixtures

All fixtures live inside the repository with no machine-specific paths or live dependencies:

- `tests/fixtures/h1054/rental_checklist_pas.md` — exact copy of the H-1054 PAS passing calibration fixture (`SHA-256: 326fd48d80c6d4a40f4c7faed1067aa87c08a09c780b1b108366a9c09abb7276`). Evaluates to **4.20/5**, `calibration_pass = True`, `release_ready = False` (awaiting native sign-offs, human review, metadata/CMS preview, and 3-reviewer vote).
- `tests/fixtures/h1054/rental_checklist_pas_package.json` — structured intent, evidence ledger, REIN scores, and open release gates for the passing fixture.
- `tests/fixtures/h1054/failing_simulation_325.json` — failing baseline simulation (**3.25/5**): unverified LHDN stamp duty rate, overstated legal claims, ZH-MY code-switching, BM informal register, missing disclaimer, and cross-locale mismatch.

Run all tests from checkout:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Explicit Integration Gaps

1. **46-strategy catalog:** referenced in the plan, not present locally. No strategy IDs or contracts are fabricated; `StrategyCatalogStatus` reports `unavailable_gap`.
2. **Ruumi Intel API:** not connected locally. `filter_competitor_urls` accepts caller-supplied domains and keeps raw URLs for audit while excluding exact hosts and subdomains from editorial evidence/links.
3. **LHDN 2026 stamp duty PDF:** not extracted or verified locally.
4. **Live SERP / Exa / CMS / staging / scheduler / Search Console:** intentionally disabled in this local build.
5. **Native BM/ZH-MY and human editorial sign-off:** modeled as required release gates; cannot be substituted by automated checks or engine validation.
6. **GitLab tooling (`glab`):** locally installed, but configured tokens for `gitlab.com` and `gitlab.ruumi.com.my` are currently reported invalid by `glab auth status`.
