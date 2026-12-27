---
name: ruumi-arc
description: "Article Research & Creation (ruumi-arc) — single entry point for H-1054 Ruumi content workflow (Planner -> Writer -> Reviewer) with AIDA/PAS/FAB/BAB/PASTOR/ABT formulas, EN/BM/ZH-MY Simplified parity, evidence ledger, Ruumi links, editorial rubric, and release gates. Local offline calibration build only."
---

# ruumi-arc — Article Research & Creation (H-1054)

Single entry point for Marketing content production inside `ruumi-article-engine`. Behind this skill run three stages reusing the repository's existing runtime contracts (`EngineConfig`, `MockContentProvider`, `validate_article`, `check_anti_ai_tells`, `slugify`, `valid_category`):

1. **Planner** (`plan_marketing_brief`)
   - Captures reader intent, audience, decision stage, useful action, risk level, artifact type, and target locales (`en`, `bm`, `zh` — EN, BM Malaysia, ZH-MY Simplified).
   - Selects **one primary copywriting formula** (`AIDA`, `PAS`, `FAB`, `BAB`, `PASTOR`, `ABT`) matching intent and prerequisites. Falls back transparently (e.g., `PASTOR` without verified testimony and clear offer falls back to `PAS` or `BAB`) and records the reason.
   - Checks rubric applicability boundary: full article rubric applies only to article formats (`guide`, `pillar_page`, `faq`, `listicle`, `checklist`, `comparison`). Non-article artifacts and metadata-only artifacts use partial controls; high-risk/transactional artifacts escalate.
   - Filters competitor domains (exact host + subdomains) out of editorial evidence and links while retaining raw audit records.
   - Checks strategy catalog status. **Gap:** the referenced 46-strategy catalog is not available locally, so no IDs or contracts are fabricated (`StrategyCatalogStatus.status = "unavailable_gap"`).

2. **Writer** (`write_marketing_package`)
   - Follows the selected formula sequence as the content flow while keeping facts, logic, numbers, steps, disclaimers, and Ruumi links equivalent across EN, BM Malaysia, and ZH-MY Simplified.
   - Localizes titles, phrasing, and closing actions. Avoids ZH-MY English code-switching (`property agent`, `Tenancy Agreement`, `Security Deposit`, `earnest deposit`, `fully-furnished`) and inconsistent terms (`房东`/`屋主`, `租客`/`tenant`). Uses formal BM register (avoid standalone `ni`, `tu`, `dah`, `tak`).
   - Uses verified Ruumi links where relevant:
     - `https://ruumi.com.my/user-guide` (Rental Agreement signing & downloading)
     - `https://ruumi.com.my/property` (Find Rentals in Malaysia)
     - `/faq` and `/price-estimate` are workflow starting references only until verified for specific claims.
   - Produces a versioned private draft with a canonical SHA-256 `package_digest`. Never enables live CMS publishing or scheduling.

3. **Reviewer** (`review_marketing_package`)
   - Receives an explicit versioned **Reviewer persona brief** (`build_reviewer_brief`, digested via `reviewer_brief_digest`) defining:
     - primary role (`independent_editorial_reviewer`: *Independent Ruumi Editor for Malaysian Readers*) and two peer independent roles (`evidence_and_risk_reviewer`, `multilingual_parity_reviewer`),
     - authority boundary (**editorial assessment only**; `publisher_authorized = False`, no CMS publish/schedule/policy override),
     - mandatory inputs (intent, strategy, formula, sources & ledger, metadata, EN/BM/ZH-MY package & recomputed version),
     - explicit 10-step check order, rubric & thresholds, all 10 hard stops, and structured output contract (`decision`, `authority`, `dimension_scores`, `locale_assessments`, `evidence_summary`, `revision_instructions`).
   - Runs automated checks (`inspect_editorial_draft`) plus engine contract validation (`validate_article`), evidence ledger validation (`validate_evidence_ledger`), cross-locale parity checks, and anti-AI style checks.
   - Scores the 6-dimension editorial rubric (weights: Intent 20%, Evidence 25%, Original value 15%, Readability 15%, SEO/GEO/AEO 15%, Multilingual 10%; renormalized across the 5 core dimensions for single-language pieces).
   - Evaluates **unrounded** weighted score for pass decisions:
     - **Calibration pass (`calibration_pass`)**: weighted score `>= 3.5` (unrounded), every core dimension `>= 3`, `evidence >= 4`, `multilingual >= 3` (when multilingual), zero open content hard stops (`HS01`–`HS06`, `HS09`, `HS10`).
     - **Release ready (`release_ready`)**: requires `calibration_pass` **plus** native BM sign-off, native ZH-MY sign-off, human review with manual fact-check (`HS07`), metadata & CMS preview verification, evidence ledger reviewer recorded, no `engine_validation_only` claim (`HS08`), and fixed boundary-enforced 3-reviewer independent release voting (`>= 2` approvals, not overridable via `release_context`/CLI) with canonicalized/alias-deduplicated reviewer identities pinned to the **recomputed** `package_digest` (any material change invalidates old approvals; blocked by any unverified material claim, cross-locale conflict, or contradictory duplicate vote).
   - Enforces a **2-round automatic revision cap**: failing packages beyond round 2 transition to `hold_for_human` with recorded reasons.

## Copywriting Formulas

| Formula | Sequence | When to use | Prerequisites |
| --- | --- | --- | --- |
| `AIDA` | Attention -> Interest -> Desire -> Action | Introduction with relevant follow-up action | None |
| `PAS` | Problem -> Agitate -> Solution | Clear problem, proportionate impact without shaming, practical solution | None |
| `FAB` | Features -> Advantages -> Benefits | Feature explanation with verifiable function and benefit | `verifiable_features` |
| `BAB` | Before -> After -> Bridge | Current state, realistic outcome, bridging steps | None |
| `PASTOR` | Problem -> Amplify -> Solution -> Testimony -> Offer -> Response | Long persuasive article or sales page | `verified_testimony`, `clear_offer` |
| `ABT` | And -> But -> Therefore | Guide with one turning point: context, obstacle, next step | None |

## CLI Entry Point

Offline mock mode (testing only; outputs `[UNVERIFIED]` stubs):

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine marketing --request request.json --output result.json
```

Authorized live provider mode (reuses `DahlProvider.generate_marketing` with full Planner brief, selected formula, evidence ledger, verified Ruumi links, disclaimer templates, and anti-AI rules; cannot be combined with `article_override`):

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine marketing \
  --request request.json --output result.json \
  --provider dahl --api-key-file /secure/path/provider.key \
  --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL \
  --strict-humanizer
```

## Pilot Policy (Configuration Only — Disabled Locally)

- `auto_publish_enabled = False`, `live_services_enabled = False`, `cms_connected = False`, `schedule_enabled = False`
- Queue start threshold: 7 ready-to-publish drafts after staging E2E passes.
- Max publish rate after activation: 1 article/day in `Asia/Kuala_Lumpur` (publish time configurable; unset by default). Below 7 triggers refill signal without pausing while eligible drafts exist.
- Only Publisher holds publishing permission.

## Distribution, Discovery, Installation & Quickstart

- **Bundle manifest:** [`manifest.json`](manifest.json) lists all bundled assets with relative paths, SHA-256 hashes, public/internal visibility, provider requirements, acceptance conditions, and blocked assets.
- **Proven offline distribution path (full bundle + symlink + `PYTHONPATH`, no `pip` required):**
  1. Extract the **complete** repository checkout or portable bundle to a persistent directory (`<BUNDLE_ROOT>`). Do **not** copy `skills/ruumi-arc/` alone — `SKILL.md` references `../../docs/...` and `../../tests/...`, and the CLI runtime lives in `src/ruumi_seo_engine/`.
  2. Symlink `skills/ruumi-arc` into your Codex skill discovery directory while keeping `<BUNDLE_ROOT>` intact, then resolve relative references from the **physical target**:

```bash
# Replace placeholders with your actual extracted bundle and Codex skills paths
BUNDLE_ROOT="/path/to/extracted/ruumi-article-engine-h1054"
CODEX_SKILLS_DIR="/path/to/.codex/skills"
mkdir -p "$CODEX_SKILLS_DIR"
ln -s "$BUNDLE_ROOT/skills/ruumi-arc" "$CODEX_SKILLS_DIR/ruumi-arc"

# Verify physical target resolution for relative references and source tree
SKILL_TARGET="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve())' "$CODEX_SKILLS_DIR/ruumi-arc")"
REPO_ROOT="$(python3 -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).resolve().parents[1])' "$SKILL_TARGET")"
test -f "$SKILL_TARGET/SKILL.md"
test -f "$REPO_ROOT/docs/h1054/editorial-baseline.md"
```

- **Other harness limitations:** Copying only `skills/ruumi-arc/` into `.agents/skills/`, `.claude/skills/`, `.codex/skills/`, or `.opencode/skills/` is **not** a complete installation because relative links to `docs/` and `tests/` break and `src/ruumi_seo_engine/` is absent. Harnesses that do not preserve symlinks or do not resolve relative links against the symlink's physical target must load the full `<BUNDLE_ROOT>` checkout explicitly. Do not commit harness-local symlink folders.
- **Bundled references (resolved from physical `skills/ruumi-arc/` target):**
  - Editorial baseline: [`../../docs/h1054/editorial-baseline.md`](../../docs/h1054/editorial-baseline.md)
  - BAB v2 example (public copy vs internal record separated): [`../../docs/h1054/examples/move-out-bab-v2/README.md`](../../docs/h1054/examples/move-out-bab-v2/README.md)
  - Move-in inventory PAS v3 example (direct OpenCode draft, MAYA AI calibration pass EN/BM/ZH 4.00/3.85/4.00, not release-ready): [`../../docs/h1054/examples/move-in-inventory-pas-v3/README.md`](../../docs/h1054/examples/move-in-inventory-pas-v3/README.md)
  - Rental total-cost ABT v3 example (direct OpenCode draft, MAYA AI calibration pass EN/BM/ZH 4.15/4.00/4.00, not release-ready): [`../../docs/h1054/examples/rental-total-cost-abt-v3/README.md`](../../docs/h1054/examples/rental-total-cost-abt-v3/README.md)
  - Shared v3 internal review notes (do not publish): [`../../docs/h1054/examples/v3-internal-review-notes.md`](../../docs/h1054/examples/v3-internal-review-notes.md)
  - P01-A-editorial-v2 post-experiment editorial revision (MAYA re-review 4.40/5 per locale, `HS03` closed, `HS07` open; original blind A/B scores intact, not release-ready): [`../../docs/h1054/examples/p01-a-editorial-v2/README.md`](../../docs/h1054/examples/p01-a-editorial-v2/README.md)
  - PAS passing calibration fixture & metadata: [`../../tests/fixtures/h1054/rental_checklist_pas.md`](../../tests/fixtures/h1054/rental_checklist_pas.md), [`../../tests/fixtures/h1054/rental_checklist_pas_package.json`](../../tests/fixtures/h1054/rental_checklist_pas_package.json)
  - Failing simulation fixture (3.25/5): [`../../tests/fixtures/h1054/failing_simulation_325.json`](../../tests/fixtures/h1054/failing_simulation_325.json)
- **Reproducible offline quickstart from outside the checkout (no `pip`, no API key, no live service):**

```bash
# Run full suite inside the extracted bundle (stdlib only; no pip required)
(cd "$REPO_ROOT" && PYTHONPATH=src python3 -m unittest discover -s tests -v)

# Run normal CLI entry point from an external working directory via PYTHONPATH
WORKDIR="/path/to/external-workdir"
mkdir -p "$WORKDIR"
cat <<'JSON' > "$WORKDIR/request.json"
{
  "intent_request": {
    "reader_intent": "Move out checklist before handing back keys in Malaysia",
    "intent_type": "transformation",
    "artifact_type": "guide",
    "risk_level": "low",
    "audience": "Tenants moving out of a Malaysian rental home",
    "decision_stage": "before_move_out",
    "useful_action": "Document unit condition, settle utilities, and record key handover",
    "primary_keyword": "move out checklist malaysia",
    "locales": ["en", "bm", "zh"],
    "categoryId": "550e8400-e29b-41d4-a716-446655440000",
    "expected_ruumi_links": [
      "https://ruumi.com.my/user-guide",
      "https://ruumi.com.my/property"
    ],
    "evidence_ledger": []
  }
}
JSON
(
  cd "$WORKDIR"
  PYTHONPATH="$REPO_ROOT/src" python3 -m ruumi_seo_engine marketing \
    --request "$WORKDIR/request.json" \
    --output "$WORKDIR/result.json"
)
```

- **Optional editable install (separate from the offline path):** The core `marketing` CLI and tests use only the Python 3.14+ standard library and do **not** require `pip`. If you choose to install the `ruumi-seo` script with `python -m pip install -e .` inside a virtual environment, note that `pyproject.toml` does not vendor a build backend — `pip` requires a PEP 517 build backend (such as `setuptools`) either pre-installed locally or fetched from an index. No extra dependencies are bundled.

## Explicit Integration Gaps & Blocked Assets

- 46-strategy catalog (`strategy_id` and per-strategy artifact contracts) is not available locally (`unavailable_gap`; no IDs fabricated).
- External brand design-system JSON (`ruumi-ux-research/wiki/design-system.json`) and approved brand-voice/logo packs are not present in this checkout; only the art-direction color tokens already listed in `docs/WORKFLOW.md` exist here as reference.
- Authorized zero-new-cost live LLM provider (`--api-key-file` / endpoint) is not bundled; `DahlProvider` pricing is unknown. Do not claim `mock` stubs, pre-authored fixtures, or manual OpenCode drafts as normal automated Writer outputs.
- **Mock labeling & public-vs-QA output separation:** Offline `--provider mock` outputs carry `generation.provider="mock"`, `generation.model="mock-offline"`, `generation.is_mock=true`, `generation.origin="mock_offline"`, and `[UNVERIFIED]` body markers, and are always blocked from `release_ready` (`mock_offline_not_release_eligible`). Keep public copy (`docs/h1054/examples/move-out-bab-v2/public-articles.md`, `docs/h1054/examples/move-in-inventory-pas-v3/public-articles.md`, `docs/h1054/examples/rental-total-cost-abt-v3/public-articles.md`, `docs/h1054/examples/p01-a-editorial-v2/public-articles.md`, `tests/fixtures/h1054/rental_checklist_pas.md`) strictly separate from QA/internal records (`internal-review-record.md`, `v3-internal-review-notes.md`, JSON outputs, checkpoints, and reports).
- **Per-locale metadata contract:** `validate_article` currently requires single-string `metaTitle` and `metaDesc` (not `{en, bm, zh}` dicts). Keep localized metadata proposals in internal/manifest records unless the CMS owner confirms a versioned schema migration (`Option B`).
- **Ledger reviewer input check:** `validate_evidence_ledger(..., require_reviewer=True)` rejects blank, non-string, punctuation-only, and common placeholder reviewer strings (`TBD`, `placeholder`, `pending`, `pending review`, `none`, `null`, `n/a`, `unknown`, `unassigned`, `anonymous`, `reviewer`, etc., across case/whitespace/NFKC variations). This is strictly an **offline input check**, not identity verification or authentication.
- **Live URL verification:** No automatic HTTP checks are added here. Verify all cited and Ruumi URLs from the actual publishing environment before release.
- Ruumi Intel API is not connected; competitor filtering uses caller-supplied domains.
- LHDN Stamp Act / 2026 rates PDF is not extracted/verified locally.
- Live SERP, Exa, CMS private drafts, staging E2E, scheduler, and Search Console are not activated.
- Native BM/ZH-MY sign-off and manual human fact-check cannot be automated by this skill.
- Offline CLI runs execute `orchestrate_three_reviewers` in `automated_offline_panel` mode: three distinct persona briefs and isolated snapshots run over **one deterministic local inspection engine** (not three independently prompted live LLMs and not three independent human reviewers), with no auto-approval and no human sign-off substitution. External callback responses must return a non-empty object bound to the exact `package_digest` and `reviewer_brief_digest` or release is held.
