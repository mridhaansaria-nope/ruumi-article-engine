---
name: ruumi-marketing
description: "Single entry point for H-1054 Ruumi Marketing content workflow (Planner -> Writer -> Reviewer) with AIDA/PAS/FAB/BAB/PASTOR/ABT formulas, EN/BM/ZH-MY Simplified parity, evidence ledger, Ruumi links, editorial rubric, and release gates. Local offline calibration build only."
---

# Ruumi Marketing Skill (H-1054)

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
     - primary role (`independent_editorial_reviewer`: *Editor Independen Ruumi untuk Pembaca Malaysia*) and two peer independent roles (`evidence_and_risk_reviewer`, `multilingual_parity_reviewer`),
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

## Explicit Integration Gaps

- 46-strategy catalog (`strategy_id` and per-strategy artifact contracts) is not available locally.
- Ruumi Intel API is not connected; competitor filtering uses caller-supplied domains.
- LHDN Stamp Act / 2026 rates PDF is not extracted/verified locally.
- Live SERP, Exa, CMS private drafts, staging E2E, scheduler, and Search Console are not activated.
- Native BM/ZH-MY sign-off and manual human fact-check cannot be automated by this skill.
- Offline CLI runs execute `orchestrate_three_reviewers` in `automated_offline_panel` mode: three distinct persona briefs and isolated snapshots run over **one deterministic local inspection engine** (not three independently prompted live LLMs and not three independent human reviewers), with no auto-approval and no human sign-off substitution. External callback responses must return a non-empty object bound to the exact `package_digest` and `reviewer_brief_digest` or release is held.
