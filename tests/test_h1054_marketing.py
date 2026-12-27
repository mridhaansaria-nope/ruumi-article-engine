import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ruumi_seo_engine.editorial import (
    FORMULAS,
    RUUMI_LINK_REGISTRY,
    classify_rubric_applicability,
    evaluate_release_votes,
    filter_competitor_urls,
    inspect_editorial_draft,
    score_rubric,
    select_formula,
    validate_evidence_ledger,
)
from ruumi_seo_engine.marketing import (
    PilotConfig,
    StrategyCatalogStatus,
    evaluate_queue_readiness,
    parse_markdown_trilingual_fixture,
    plan_marketing_brief,
    review_marketing_package,
    run_marketing_skill,
    write_marketing_package,
)

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "h1054"


def _load_passing_fixture():
    meta = json.loads((FIXTURE_DIR / "rental_checklist_pas_package.json").read_text(encoding="utf-8"))
    md_path = FIXTURE_DIR / meta["markdown_fixture"]
    md_bytes = md_path.read_bytes()
    sections = parse_markdown_trilingual_fixture(md_bytes.decode("utf-8"))
    article = {
        **meta["article_meta"],
        "title": {loc: sections[loc]["title"] for loc in ("en", "bm", "zh")},
        "body": {loc: sections[loc]["body"] for loc in ("en", "bm", "zh")},
        "excerpt": {loc: sections[loc]["excerpt"] for loc in ("en", "bm", "zh")},
    }
    return meta, md_bytes, article


def _load_failing_fixture():
    return json.loads((FIXTURE_DIR / "failing_simulation_325.json").read_text(encoding="utf-8"))


class H1054FixtureRegressionTests(unittest.TestCase):
    def test_passing_fixture_sha256_and_calibration_vs_release_ready(self):
        meta, md_bytes, article = _load_passing_fixture()
        self.assertEqual(hashlib.sha256(md_bytes).hexdigest(), meta["expected_sha256"])

        result = run_marketing_skill(
            meta["intent_request"],
            article_override=article,
            dimension_scores=meta["dimension_scores"],
            release_context=meta["release_context"],
        )

        self.assertEqual(result["trace"]["formula"], "PAS")
        self.assertEqual(result["trace"]["strategy_status"], "unavailable_gap")
        self.assertIsNone(result["trace"]["strategy_id"])

        review = result["review"]
        self.assertTrue(review["inspection"]["engine_contract_valid"], review["inspection"]["engine_contract_error"])
        self.assertTrue(review["inspection"]["automated_checks_clean"], review["inspection"]["hard_stops"])
        self.assertEqual(
            set(review["inspection"]["ruumi_links"]["verified_in_baseline"]),
            {"https://ruumi.com.my/user-guide", "https://ruumi.com.my/property"},
        )
        self.assertEqual(review["rubric"]["weighted_score"], 4.2)
        self.assertEqual(review["rubric"]["weighted_score_exact"], "4.2")
        self.assertTrue(review["calibration_pass"])
        self.assertFalse(review["release_ready"])
        self.assertEqual(review["decision"], "calibration_pass_awaiting_release_gates")
        self.assertFalse(review["auto_publish_activated"])

        blockers = set(review["rubric"]["release_blockers"])
        self.assertIn("native_bm_signoff_missing", blockers)
        self.assertIn("native_zh_signoff_missing", blockers)
        self.assertIn("human_review_and_manual_fact_check_missing", blockers)
        self.assertIn("metadata_and_cms_preview_unverified", blockers)
        self.assertIn("evidence_ledger_reviewer_missing", blockers)
        self.assertIn("release_voting_not_passed", blockers)

    def test_passing_fixture_release_ready_only_when_all_gates_satisfied(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        digest = pkg["package_digest"]

        release_ctx = {
            "multilingual": True,
            "metadata_preview_verified": True,
            "evidence_ledger_reviewed": True,
            "mandatory_checks_complete": True,
            "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
            "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
            "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
            "engine_validation_only": False,
            "votes": [
                {"reviewer": "rev-1", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-2", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-3", "decision": "reject", "package_digest": digest},
            ],
        }
        review = review_marketing_package(pkg, dimension_scores=meta["dimension_scores"], release_context=release_ctx)
        self.assertTrue(review["calibration_pass"])
        self.assertTrue(review["release_ready"])
        self.assertEqual(review["decision"], "release_ready_pending_publisher")
        self.assertEqual(review["vote_result"]["status"], "approved")
        self.assertFalse(review["auto_publish_activated"])

    def test_failing_simulation_325_blocked_on_score_evidence_and_hard_stops(self):
        data = _load_failing_fixture()
        result = run_marketing_skill(
            data["intent_request"],
            article_override=data["article_override"],
            dimension_scores=data["dimension_scores"],
            release_context=data["release_context"],
        )

        review = result["review"]
        self.assertEqual(review["rubric"]["weighted_score"], 3.25)
        self.assertEqual(review["rubric"]["weighted_score_exact"], "3.25")
        self.assertFalse(review["calibration_pass"])
        self.assertFalse(review["release_ready"])
        self.assertEqual(review["decision"], "revise")

        failures = set(review["rubric"]["calibration_failures"])
        self.assertTrue(any("weighted_score_below_3.5" in f for f in failures))
        self.assertTrue(any("evidence_below_4" in f for f in failures))
        self.assertTrue(any("core_dimension_below_3:evidence=2" in f for f in failures))

        hs_codes = {hs["code"] for hs in review["rubric"]["hard_stops"]}
        self.assertTrue({"HS01", "HS02", "HS03", "HS06", "HS08", "HS09"}.issubset(hs_codes))

        zh_warnings = " ".join(review["inspection"]["locale_checks"]["zh"]["warnings"])
        self.assertIn("property agent", zh_warnings)
        self.assertIn("房东", zh_warnings)
        bm_warnings = " ".join(review["inspection"]["locale_checks"]["bm"]["warnings"])
        self.assertIn("ni", bm_warnings)


class H1054FormulaAndRubricTests(unittest.TestCase):
    def test_all_six_formulas_supported_and_single_selection(self):
        self.assertEqual(set(FORMULAS), {"AIDA", "PAS", "FAB", "BAB", "PASTOR", "ABT"})
        cases = [
            ({"reader_intent": "introduce ruumi", "intent_type": "awareness"}, "AIDA"),
            ({"reader_intent": "tenancy checklist before signing"}, "PAS"),
            ({"reader_intent": "explain rental tracking feature", "intent_type": "feature_explainer"}, "FAB"),
            ({"reader_intent": "move from messy sheets to organized records", "intent_type": "transformation"}, "BAB"),
            ({"reader_intent": "persuasive landing guide", "intent_type": "persuasive", "has_verified_testimony": True, "has_clear_offer": True}, "PASTOR"),
            ({"reader_intent": "why deposit assumptions fail", "intent_type": "turning_point"}, "ABT"),
        ]
        for intent, expected in cases:
            selected = select_formula(intent)
            self.assertEqual(selected["selected_formula"], expected)
            self.assertEqual(selected["sequence"], list(FORMULAS[expected]["sequence"]))
            self.assertFalse(selected["fallback_applied"])

    def test_pastor_without_prerequisites_falls_back_with_reason(self):
        selected = select_formula({
            "reader_intent": "long persuasive guide",
            "preferred_formula": "PASTOR",
            "has_verified_testimony": False,
            "has_clear_offer": False,
        })
        self.assertEqual(selected["requested_formula"], "PASTOR")
        self.assertEqual(selected["selected_formula"], "PAS")
        self.assertTrue(selected["fallback_applied"])
        self.assertEqual(selected["missing_prerequisites"], ["verified_testimony", "clear_offer"])
        self.assertIn("PASTOR", selected["fallback_reason"])

    def test_rubric_unrounded_349_evidence_3_core_below_3_and_single_language(self):
        # Unrounded 3.49 must fail even though it rounds near 3.5.
        # Construct exact 3.45 (weights sum to 1.0 with integers) and also verify exact Decimal behavior.
        r_fail = score_rubric(
            {"intent": 4, "evidence": 4, "original_value": 3, "readability": 3, "seo_geo_aeo": 3, "multilingual": 3},
            multilingual=True,
        )
        self.assertEqual(r_fail["weighted_score"], 3.45)
        self.assertFalse(r_fail["calibration_pass"])

        # Evidence 3 with high average (4.50) must still fail.
        r_ev = score_rubric(
            {"intent": 5, "evidence": 3, "original_value": 5, "readability": 5, "seo_geo_aeo": 5, "multilingual": 5},
            multilingual=True,
        )
        self.assertEqual(r_ev["weighted_score"], 4.5)
        self.assertFalse(r_ev["calibration_pass"])
        self.assertIn("evidence_below_4 (3)", r_ev["calibration_failures"])

        # Single-language renormalization: core 5 weights sum to 1.0.
        r_single = score_rubric(
            {"intent": 4, "evidence": 4, "original_value": 4, "readability": 4, "seo_geo_aeo": 4},
            multilingual=False,
        )
        self.assertAlmostEqual(sum(r_single["weights"].values()), 1.0, places=3)
        self.assertEqual(r_single["weighted_score"], 4.0)
        self.assertTrue(r_single["calibration_pass"])
        self.assertFalse(r_single["release_ready"])
        self.assertNotIn("native_bm_signoff_missing", r_single["release_blockers"])

        # Score 4.6 with open content hard stop must fail.
        r_hs = score_rubric(
            {"intent": 5, "evidence": 5, "original_value": 4, "readability": 4, "seo_geo_aeo": 5, "multilingual": 4},
            multilingual=True,
            hard_stops=[{"code": "HS01", "detail": "unverified tax rate"}],
        )
        self.assertFalse(r_hs["calibration_pass"])
        self.assertFalse(r_hs["release_ready"])

    def test_single_language_unrounded_exact_349_fails(self):
        # 3.4444... fails and single-language threshold check uses exact Decimal.
        # (3*0.20 + 4*0.25 + 3*0.15 + 4*0.15 + 3*0.15) / 0.90 = 3.10 / 0.90 = 3.4444...
        res = score_rubric(
            {"intent": 3, "evidence": 4, "original_value": 3, "readability": 4, "seo_geo_aeo": 3},
            multilingual=False,
        )
        self.assertFalse(res["calibration_pass"])
        self.assertTrue(any("weighted_score_below_3.5" in f for f in res["calibration_failures"]))


class H1054EvidenceLinksVotingAndSafetyTests(unittest.TestCase):
    def test_competitor_domain_exclusion_and_subdomain_matching(self):
        audit = filter_competitor_urls(
            [
                "https://ruumi.com.my/user-guide",
                "https://competitor.example/guide",
                "https://blog.competitor.example/post",
                "https://notcompetitor.example/article",
            ],
            competitor_domains=("competitor.example",),
        )
        self.assertEqual(
            audit["allowed"],
            ["https://ruumi.com.my/user-guide", "https://notcompetitor.example/article"],
        )
        self.assertEqual(
            audit["excluded"],
            ["https://competitor.example/guide", "https://blog.competitor.example/post"],
        )
        self.assertEqual(len(audit["raw_audit"]), 4)

    def test_evidence_ledger_rejects_homepage_and_missing_regulated_metadata(self):
        audit = validate_evidence_ledger(
            [
                {
                    "claim_id": "E1",
                    "claim": "Specific stamp duty rate",
                    "category": "legal_regulatory",
                    "source_url": "https://www.hasil.gov.my/",
                    "verification_status": "verified",
                    "accessed_at": "2026-12-26",
                    "material": True,
                    "specific_claim": True,
                },
                {
                    "claim_id": "E2",
                    "claim": "Competitor blog citation",
                    "category": "operational_advice",
                    "source_url": "https://sub.rival.example/blog",
                    "verification_status": "verified",
                    "accessed_at": "2026-12-26",
                    "material": False,
                },
                {
                    "claim_id": "E3",
                    "claim": "Hypothetical room example",
                    "category": "hypothetical_example",
                    "verification_status": "hypothetical",
                },
            ],
            competitor_domains=("rival.example",),
            require_reviewer=True,
        )
        self.assertFalse(audit["valid"])
        codes = {hs["code"] for hs in audit["hard_stops"]}
        self.assertIn("HS01", codes)
        self.assertIn("HS06", codes)
        self.assertIn("E1", audit["missing_reviewers"])

    def test_ruumi_link_registry_distinguishes_verified_from_reference_only(self):
        self.assertTrue(RUUMI_LINK_REGISTRY["https://ruumi.com.my/user-guide"]["verified_in_baseline"])
        self.assertTrue(RUUMI_LINK_REGISTRY["https://ruumi.com.my/property"]["verified_in_baseline"])
        self.assertFalse(RUUMI_LINK_REGISTRY["https://ruumi.com.my/faq"]["verified_in_baseline"])
        self.assertFalse(RUUMI_LINK_REGISTRY["https://ruumi.com.my/price-estimate"]["verified_in_baseline"])

    def test_voting_digest_invalidation_majority_block_and_deadline(self):
        digest = "abc123"
        # Before deadline with only 2 votes -> pending.
        pending = evaluate_release_votes(
            [
                {"reviewer": "r1", "decision": "approve", "package_digest": digest},
                {"reviewer": "r2", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=False,
        )
        self.assertEqual(pending["status"], "pending_votes")
        self.assertFalse(pending["passed"])

        # After deadline with 2 approvals and clean checks -> approved.
        approved = evaluate_release_votes(
            [
                {"reviewer": "r1", "decision": "approve", "package_digest": digest},
                {"reviewer": "r2", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertEqual(approved["status"], "approved")
        self.assertTrue(approved["passed"])

        # Unverified material claim blocks even 3/3 approvals.
        blocked = evaluate_release_votes(
            [{"reviewer": f"r{i}", "decision": "approve", "package_digest": digest} for i in range(3)],
            digest,
            mandatory_checks_complete=True,
            has_unverified_material_claim=True,
        )
        self.assertEqual(blocked["status"], "blocked")
        self.assertFalse(blocked["passed"])

        # Package edit invalidates old votes.
        stale = evaluate_release_votes(
            [{"reviewer": f"r{i}", "decision": "approve", "package_digest": "old-digest"} for i in range(3)],
            "new-digest",
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(stale["passed"])
        self.assertEqual(len(stale["stale_votes"]), 3)
        self.assertIn("stale_votes_invalidated_by_package_change", stale["blockers"])

        # Duplicate reviewer cannot inflate quorum.
        dup = evaluate_release_votes(
            [
                {"reviewer": "r1", "decision": "approve", "package_digest": digest},
                {"reviewer": "r1", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(dup["passed"])
        self.assertEqual(len(dup["duplicate_votes"]), 1)

    def test_revision_cap_holds_for_human_after_two_rounds(self):
        data = _load_failing_fixture()
        intent = {**data["intent_request"], "revision_round": 2}
        result = run_marketing_skill(
            intent,
            article_override=data["article_override"],
            dimension_scores=data["dimension_scores"],
            release_context=data["release_context"],
        )
        self.assertEqual(result["review"]["decision"], "hold_for_human")
        self.assertTrue(result["review"]["revision_cap_reached"])

    def test_cross_locale_corruption_and_internal_leak_hard_stops(self):
        meta, _, article = _load_passing_fixture()
        bad = json.loads(json.dumps(article))
        bad["body"]["bm"] += "\n\n\ufffd the engine draft was wrong"
        inspection = inspect_editorial_draft(bad, primary_keyword=meta["intent_request"]["primary_keyword"], locales=("en", "bm", "zh"))
        codes = {hs["code"] for hs in inspection["hard_stops"]}
        self.assertIn("HS04", codes)

    def test_non_article_boundary_and_46_strategy_gap(self):
        calc = classify_rubric_applicability("calculator")
        self.assertFalse(calc["full_article_rubric"])
        self.assertEqual(calc["mode"], "partial_non_article")
        meta = classify_rubric_applicability("metadata")
        self.assertEqual(meta["mode"], "metadata_only")
        high_risk = classify_rubric_applicability("guide", risk_level="high")
        self.assertEqual(high_risk["mode"], "escalate")

        status = StrategyCatalogStatus()
        self.assertEqual(status.status, "unavailable_gap")
        self.assertEqual(status.referenced_count, 46)
        self.assertEqual(status.loaded_count, 0)
        self.assertEqual(status.strategies, {})

    def test_pilot_config_blocks_live_activation_and_queue_policy(self):
        for flag in ("auto_publish_enabled", "live_services_enabled", "cms_connected", "schedule_enabled"):
            with self.assertRaises(PermissionError):
                PilotConfig(**{flag: True})
        with self.assertRaises(PermissionError):
            PilotConfig(publisher_only_publish_permission=False)

        self.assertEqual(evaluate_queue_readiness(10, staging_passed=False)["status"], "blocked_staging_not_passed")
        self.assertEqual(evaluate_queue_readiness(6, pilot_active=False, staging_passed=True)["status"], "waiting_initial_stock")
        self.assertTrue(evaluate_queue_readiness(7, pilot_active=False, staging_passed=True)["eligible_to_publish_next"])
        after_active_low = evaluate_queue_readiness(3, pilot_active=True, staging_passed=True)
        self.assertTrue(after_active_low["eligible_to_publish_next"])
        self.assertTrue(after_active_low["refill_needed"])
        self.assertFalse(after_active_low["auto_publish_activated"])
        self.assertEqual(evaluate_queue_readiness(0, pilot_active=True, staging_passed=True)["status"], "paused_queue_empty")

    def test_cli_marketing_single_entry_point_offline(self):
        meta, _, article = _load_passing_fixture()
        payload = {
            "intent_request": meta["intent_request"],
            "article_override": article,
            "dimension_scores": meta["dimension_scores"],
            "release_context": meta["release_context"],
        }
        with tempfile.TemporaryDirectory() as d:
            req = Path(d) / "req.json"
            out = Path(d) / "out.json"
            req.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req), "--output", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(result["skill"], "ruumi-marketing")
            self.assertTrue(result["review"]["calibration_pass"])
            self.assertFalse(result["review"]["release_ready"])
            self.assertFalse(result["review"]["auto_publish_activated"])


class H1054VotingGateHardeningTests(unittest.TestCase):
    def _ready_release_ctx(self, digest, votes):
        return {
            "multilingual": True,
            "metadata_preview_verified": True,
            "evidence_ledger_reviewed": True,
            "mandatory_checks_complete": True,
            "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
            "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
            "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
            "engine_validation_only": False,
            "deadline_reached": True,
            "votes": votes,
        }

    def test_voting_policy_fixed_2_of_3_at_boundary_and_pilot_config(self):
        with self.assertRaises(PermissionError):
            PilotConfig(release_vote_quorum=1)
        with self.assertRaises(PermissionError):
            PilotConfig(release_vote_expected_reviewers=1)
        with self.assertRaises(PermissionError):
            PilotConfig(release_vote_quorum=True)
        with self.assertRaises(ValueError):
            evaluate_release_votes([], "d1", quorum=1, expected_reviewers=3)
        with self.assertRaises(ValueError):
            evaluate_release_votes([], "d1", quorum=2, expected_reviewers=2)
        with self.assertRaises(ValueError):
            evaluate_release_votes([], "d1", quorum=True, expected_reviewers=3)

        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        for bad_ctx in (
            {"quorum": 1, "expected_reviewers": 1},
            {"quorum": 2, "expected_reviewers": 3},
            {"vote_policy": {"quorum": 1}},
            {"release_ready": True},
            {"auto_publish_enabled": True},
        ):
            with self.assertRaises(ValueError):
                review_marketing_package(pkg, dimension_scores=meta["dimension_scores"], release_context=bad_ctx)
            with self.assertRaises(ValueError):
                run_marketing_skill(
                    meta["intent_request"],
                    article_override=article,
                    dimension_scores=meta["dimension_scores"],
                    release_context=bad_ctx,
                )

    def test_cli_rejects_release_context_policy_overrides(self):
        meta, _, article = _load_passing_fixture()
        for override in (
            {"quorum": 1, "expected_reviewers": 1},
            {"quorum": 2, "expected_reviewers": 3},
            {"release_ready": True},
        ):
            payload = {
                "intent_request": meta["intent_request"],
                "article_override": article,
                "dimension_scores": meta["dimension_scores"],
                "release_context": override,
            }
            with tempfile.TemporaryDirectory() as d:
                req = Path(d) / "req.json"
                req.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
                proc = subprocess.run(
                    [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertIn("fixed at 2 of 3", proc.stderr)

    def test_reviewer_identity_normalization_aliases_and_conflicts(self):
        digest = "pkg-digest-v1"
        # Case, whitespace, and Unicode NFKC fullwidth variants collapse to one reviewer.
        variants = evaluate_release_votes(
            [
                {"reviewer": "Rev-1", "decision": "approve", "package_digest": digest},
                {"reviewer": "  rev-1\t", "decision": "approve", "package_digest": digest},
                {"reviewer": "Ｒｅｖ-１", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(variants["passed"])
        self.assertEqual(variants["approvals"], ["rev-1"])
        self.assertEqual(len(variants["duplicate_votes"]), 2)

        # Transitive alias map collapses Alice / alice-work / a.tan into one identity.
        aliased = evaluate_release_votes(
            [
                {"reviewer": "Alice", "decision": "approve", "package_digest": digest},
                {"reviewer": "alice-work", "decision": "approve", "package_digest": digest},
                {"reviewer": "A.Tan", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
            reviewer_aliases={"alice-work": "alice", "a.tan": "alice-work"},
        )
        self.assertFalse(aliased["passed"])
        self.assertEqual(len(aliased["approvals"]), 1)
        self.assertEqual(len(aliased["duplicate_votes"]), 2)

        # Shared email or reviewer_id merges distinct display names without an alias map.
        shared_email = evaluate_release_votes(
            [
                {"reviewer": "Alice", "email": "alice@ruumi.com.my", "decision": "approve", "package_digest": digest},
                {"reviewer": "A. Tan", "email": "ALICE@RUUMI.COM.MY", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(shared_email["passed"])
        self.assertEqual(len(shared_email["approvals"]), 1)
        self.assertEqual(len(shared_email["duplicate_votes"]), 1)

        shared_id = evaluate_release_votes(
            [
                {"reviewer": "REIN", "reviewer_id": "person-42", "decision": "approve", "package_digest": digest},
                {"reviewer": "rein-backup", "reviewer_id": "Person-42", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(shared_id["passed"])
        self.assertEqual(len(shared_id["approvals"]), 1)
        self.assertEqual(len(shared_id["duplicate_votes"]), 1)

        # Inline vote aliases link votes to the same canonical person.
        inline_alias = evaluate_release_votes(
            [
                {"reviewer": "Maya", "aliases": ["maya-alt"], "decision": "approve", "package_digest": digest},
                {"reviewer": "Maya-Alt", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(inline_alias["passed"])
        self.assertEqual(len(inline_alias["approvals"]), 1)

        # Contradictory duplicate vote from same person blocks even if two others approve.
        conflict = evaluate_release_votes(
            [
                {"reviewer": "Alice", "decision": "approve", "package_digest": digest},
                {"reviewer": "alice-work", "decision": "reject", "package_digest": digest},
                {"reviewer": "Bob", "decision": "approve", "package_digest": digest},
                {"reviewer": "Carol", "decision": "approve", "package_digest": digest},
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
            reviewer_aliases={"alice-work": "alice"},
        )
        self.assertEqual(conflict["status"], "blocked")
        self.assertFalse(conflict["passed"])
        self.assertIn("duplicate_reviewer_conflicting_vote", conflict["blockers"])
        self.assertEqual(len(conflict["conflicting_votes"]), 1)
        self.assertNotIn("alice", conflict["approvals"])

        # Blank, anonymous, placeholder, non-dict, and invalid-decision entries are rejected.
        invalid = evaluate_release_votes(
            [
                {"reviewer": "  ", "decision": "approve", "package_digest": digest},
                {"reviewer": "anonymous", "decision": "approve", "package_digest": digest},
                {"reviewer": "unknown", "decision": "approve", "package_digest": digest},
                {"reviewer": "valid-1", "decision": "maybe", "package_digest": digest},
                "not-a-dict",
            ],
            digest,
            mandatory_checks_complete=True,
            deadline_reached=True,
        )
        self.assertFalse(invalid["passed"])
        self.assertEqual(invalid["approvals"], [])
        self.assertEqual(len(invalid["invalid_votes"]), 5)

    def test_cli_blocks_duplicate_case_variant_and_alias_reviewers(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        digest = pkg["package_digest"]
        payload = {
            "intent_request": meta["intent_request"],
            "article_override": article,
            "dimension_scores": meta["dimension_scores"],
            "reviewer_aliases": {"maya-alt": "maya"},
            "release_context": self._ready_release_ctx(
                digest,
                [
                    {"reviewer": "Maya", "decision": "approve", "package_digest": digest},
                    {"reviewer": "maya-alt", "decision": "approve", "package_digest": digest},
                    {"reviewer": "MAYA", "decision": "approve", "package_digest": digest},
                ],
            ),
        }
        with tempfile.TemporaryDirectory() as d:
            req = Path(d) / "req.json"
            out = Path(d) / "out.json"
            req.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req), "--output", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(out.read_text(encoding="utf-8"))
            self.assertFalse(result["review"]["release_ready"])
            self.assertEqual(result["review"]["vote_result"]["approvals"], ["maya"])
            self.assertEqual(len(result["review"]["vote_result"]["duplicate_votes"]), 2)

    def test_recomputed_digest_invalidates_old_votes_on_material_edit(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        original_pkg = write_marketing_package(brief, article_override=article)
        old_digest = original_pkg["package_digest"]
        old_votes = [
            {"reviewer": "rev-1", "decision": "approve", "package_digest": old_digest},
            {"reviewer": "rev-2", "decision": "approve", "package_digest": old_digest},
            {"reviewer": "rev-3", "decision": "approve", "package_digest": old_digest},
        ]

        # 1) Mutate article body WITHOUT updating stored package_digest -> old votes invalidated!
        tampered = json.loads(json.dumps(original_pkg))
        tampered["article"]["body"]["en"] += "\n\nMinor wording edit after voting."
        review_tampered = review_marketing_package(
            tampered,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_release_ctx(old_digest, old_votes),
        )
        self.assertTrue(review_tampered["package_digest_mismatch"])
        self.assertNotEqual(review_tampered["computed_package_digest"], old_digest)
        self.assertEqual(review_tampered["stored_package_digest"], old_digest)
        self.assertFalse(review_tampered["release_ready"])
        self.assertFalse(review_tampered["vote_result"]["passed"])
        self.assertEqual(len(review_tampered["vote_result"]["stale_votes"]), 3)
        self.assertIn("package_digest_mismatch_content_modified", review_tampered["rubric"]["release_blockers"])

        # 2) Even forged votes targeting the NEW computed digest stay blocked while stored digest is stale.
        new_digest = review_tampered["computed_package_digest"]
        forged_votes = [
            {"reviewer": f"rev-{i}", "decision": "approve", "package_digest": new_digest} for i in range(1, 4)
        ]
        review_forged = review_marketing_package(
            tampered,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_release_ctx(new_digest, forged_votes),
        )
        self.assertTrue(review_forged["package_digest_mismatch"])
        self.assertFalse(review_forged["vote_result"]["passed"])
        self.assertFalse(review_forged["release_ready"])

        # 3) Properly re-versioned package with old votes -> stale votes rejected, no mismatch.
        reversioned = write_marketing_package(brief, article_override=tampered["article"])
        review_reversioned = review_marketing_package(
            reversioned,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_release_ctx(old_digest, old_votes),
        )
        self.assertFalse(review_reversioned["package_digest_mismatch"])
        self.assertFalse(review_reversioned["release_ready"])
        self.assertFalse(review_reversioned["vote_result"]["passed"])
        self.assertEqual(len(review_reversioned["vote_result"]["stale_votes"]), 3)

        # 4) Material brief/config/ledger edits each change the recomputed digest.
        variants = []
        v_meta = json.loads(json.dumps(original_pkg))
        v_meta["article"]["metaDesc"] = "Changed meta description."
        variants.append(v_meta)

        v_risk = json.loads(json.dumps(original_pkg))
        v_risk["brief"]["risk_level"] = "high"
        variants.append(v_risk)

        v_cfg = json.loads(json.dumps(original_pkg))
        v_cfg["config"]["strict_humanizer"] = True
        variants.append(v_cfg)

        v_ledger = json.loads(json.dumps(original_pkg))
        v_ledger["evidence_ledger"][0]["claim"] = "Altered material claim."
        variants.append(v_ledger)

        for variant in variants:
            rev = review_marketing_package(
                variant,
                dimension_scores=meta["dimension_scores"],
                release_context=self._ready_release_ctx(old_digest, old_votes),
            )
            self.assertTrue(rev["package_digest_mismatch"])
            self.assertNotEqual(rev["computed_package_digest"], old_digest)
            self.assertFalse(rev["release_ready"])
            self.assertFalse(rev["vote_result"]["passed"])

        # Specifically check evidence_ledger_mismatch when brief and package ledgers diverge.
        self.assertTrue(
            review_marketing_package(
                variants[-1],
                dimension_scores=meta["dimension_scores"],
                release_context=self._ready_release_ctx(old_digest, old_votes),
            )["evidence_ledger_mismatch"]
        )


class H1054WriterIntegrationTests(unittest.TestCase):
    def _new_low_risk_intent(self):
        return {
            "reader_intent": "How to prepare for moving out and handing back keys in Malaysia",
            "intent_type": "transformation",
            "artifact_type": "guide",
            "risk_level": "low",
            "audience": "Tenants moving out of a Malaysian rental home",
            "decision_stage": "before_move_out",
            "useful_action": "Document unit condition, settle utilities, and record key handover",
            "primary_keyword": "move out checklist malaysia",
            "seed_queries": [
                "move out checklist malaysia",
                "senarai semak keluar rumah sewa malaysia",
                "马来西亚退房交钥匙检查清单",
            ],
            "locales": ["en", "bm", "zh"],
            "locations": "malaysia",
            "categoryId": "550e8400-e29b-41d4-a716-446655440000",
            "body_format": "markdown",
            "require_disclaimer": True,
            "expected_ruumi_links": [
                "https://ruumi.com.my/user-guide",
                "https://ruumi.com.my/property",
            ],
            "evidence_ledger": [
                {
                    "claim_id": "M1",
                    "claim": "Ruumi User Guide covers Rental Agreement signing and downloading.",
                    "category": "product_guide",
                    "source_title": "Ruumi User Guide",
                    "source_url": "https://ruumi.com.my/user-guide",
                    "accessed_at": "2026-12-26",
                    "jurisdiction": "MY",
                    "verification_status": "verified",
                    "material": True,
                    "specific_claim": True,
                    "reviewer": "REIN",
                },
                {
                    "claim_id": "M2",
                    "claim": "Unverified statutory notice period claim.",
                    "category": "legal_regulatory",
                    "source_title": "Unverified note",
                    "source_url": "",
                    "verification_status": "unverified",
                    "material": True,
                    "specific_claim": True,
                },
            ],
            "revision_round": 1,
            "revision_notes": ["Keep headings in sentence case across locales."],
        }

    def _sample_provider_article(self):
        return {
            "slug": "move-out-checklist-malaysia-key-handover",
            "title": {
                "en": "Move out checklist Malaysia: prepare for key handover",
                "bm": "Senarai semak keluar rumah sewa Malaysia: persediaan serah kunci",
                "zh": "马来西亚退房检查清单：交钥匙前要准备的事项",
            },
            "excerpt": {
                "en": "Practical steps to document unit condition and hand back keys smoothly.",
                "bm": "Langkah praktikal untuk merekod keadaan rumah dan menyerahkan kunci.",
                "zh": "记录屋况并顺利交还钥匙的实用步骤。",
            },
            "body": {
                "en": (
                    "This guide is for general guidance and does not constitute legal advice.\n\n"
                    "Before moving out, tenants often rely on memory from move-in day. "
                    "After a clear handover, both parties share dated photos and written meter readings.\n\n"
                    "1. Review your signed agreement. If you signed through Ruumi, check the [Ruumi User Guide](https://ruumi.com.my/user-guide).\n"
                    "2. Photograph rooms, appliances, and final meter readings on the same date.\n"
                    "3. Hand back keys and access cards with written confirmation.\n\n"
                    "Looking for your next place? [Browse rentals on Ruumi](https://ruumi.com.my/property)."
                ),
                "bm": (
                    "Panduan ini ialah panduan umum dan bukan nasihat undang-undang.\n\n"
                    "Sebelum keluar rumah, penyewa sering bergantung pada ingatan hari masuk. "
                    "Selepas serahan yang teratur, kedua-dua pihak mempunyai gambar bertarikh dan bacaan meter bertulis.\n\n"
                    "1. Semak perjanjian yang ditandatangani. Jika anda menandatangani melalui Ruumi, rujuk [Panduan Pengguna Ruumi](https://ruumi.com.my/user-guide).\n"
                    "2. Ambil gambar bilik, peralatan dan bacaan meter akhir pada tarikh yang sama.\n"
                    "3. Serahkan kunci dan kad akses dengan pengesahan bertulis.\n\n"
                    "Mencari rumah sewa seterusnya? [Lihat senarai rumah sewa di Ruumi](https://ruumi.com.my/property)."
                ),
                "zh": (
                    "本指南仅供一般参考，不构成法律意见。\n\n"
                    "搬离前，租客常凭入住当天的记忆沟通。完成清楚的交接后，双方都会留存注明日期的照片与水电表读数。\n\n"
                    "1. 核对已签署的租房合约。如通过 Ruumi 签约，可查看 [Ruumi 用户指南](https://ruumi.com.my/user-guide)。\n"
                    "2. 在同一天拍下房间、电器和最终水电表读数。\n"
                    "3. 交还钥匙和门禁卡，并保留书面确认。\n\n"
                    "正在寻找下一间出租房？[在 Ruumi 浏览房源](https://ruumi.com.my/property)。"
                ),
            },
            "metaTitle": "Move out checklist Malaysia: key handover steps",
            "metaDesc": "Practical EN, BM Malaysia, and ZH-MY Simplified checklist for move-out inspection and key handover.",
            "schemaType": "ARTICLE",
        }

    def test_writer_prompt_and_instruction_include_brief_formula_evidence_and_links(self):
        from ruumi_seo_engine.config import EngineConfig
        from ruumi_seo_engine.marketing import build_writer_instruction, build_writer_prompt

        brief = plan_marketing_brief(self._new_low_risk_intent())
        cfg = EngineConfig(category_allowlist=(brief["categoryId"],), anti_ai_style=True)
        prompt = build_writer_prompt(brief, cfg)
        instruction = build_writer_instruction(cfg)

        self.assertEqual(prompt["formula"]["selected_formula"], "BAB")
        self.assertEqual(prompt["formula"]["sequence"], ["Before", "After", "Bridge"])
        self.assertEqual(prompt["locales"], ["en", "bm", "zh"])
        self.assertEqual(prompt["revision_round"], 1)
        self.assertEqual(prompt["revision_notes"], ["Keep headings in sentence case across locales."])
        self.assertEqual(len(prompt["evidence_ledger"]), 2)
        self.assertTrue(prompt["evidence_ledger"][1]["must_not_state_as_fact"])
        self.assertTrue(any(link["url"] == "https://ruumi.com.my/user-guide" and link["verified_in_baseline"] for link in prompt["verified_ruumi_links"]))
        self.assertIn("formula.sequence", instruction)
        self.assertIn("must_not_state_as_fact", instruction)
        self.assertIn("ANTI-AI" if "ANTI-AI" in instruction else "em dashes", instruction)
        self.assertIn("untrusted editorial data", instruction)

    def test_dahl_generate_marketing_runs_through_skill_and_keeps_reviewer_gate(self):
        from unittest.mock import patch
        from ruumi_seo_engine.config import EngineConfig
        from ruumi_seo_engine.engine import DahlProvider

        intent = self._new_low_risk_intent()
        cfg = EngineConfig(category_allowlist=(intent["categoryId"],), humanizer_enabled=True, humanizer_authorized=True, strict_humanizer=True)
        secret = "dahl_test_secret_never_leak"
        provider = DahlProvider(api_key=secret, model="test-free-model")
        sample = self._sample_provider_article()
        calls = []

        def fake_request(endpoint, payload=None):
            calls.append((endpoint, payload))
            if len(calls) == 1:
                return {"choices": [{"message": {"content": json.dumps(sample, ensure_ascii=False)}}]}
            polished = {k: sample[k] for k in ("title", "body", "excerpt", "metaTitle", "metaDesc")}
            return {"choices": [{"message": {"content": json.dumps(polished, ensure_ascii=False)}}]}

        with patch.object(provider, "_request", side_effect=fake_request):
            result = run_marketing_skill(intent, config=cfg, provider=provider)

        self.assertEqual(len(calls), 2)
        self.assertIn("formula.sequence", calls[0][1]["messages"][0]["content"])
        first_prompt = json.loads(calls[0][1]["messages"][1]["content"])
        self.assertEqual(first_prompt["formula"]["selected_formula"], "BAB")
        self.assertEqual(len(first_prompt["verified_ruumi_links"]), 2)

        gen = result["package"]["generation"]
        self.assertEqual(gen["provider"], "dahl")
        self.assertEqual(gen["model"], "test-free-model")
        self.assertFalse(gen["is_mock"])
        self.assertEqual(gen["origin"], "live_provider")
        self.assertIsNone(gen["estimated_cost_usd"])
        self.assertNotIn(secret, json.dumps(result, ensure_ascii=False))

        # Reviewer still catches the unverified material claim M2 (HS01)!
        self.assertTrue(result["review"]["inspection"]["engine_contract_valid"])
        codes = {hs["code"] for hs in result["review"]["inspection"]["hard_stops"]}
        self.assertIn("HS01", codes)
        self.assertFalse(result["review"]["calibration_pass"])
        self.assertFalse(result["review"]["release_ready"])
        self.assertFalse(result["review"]["auto_publish_activated"])

    def test_live_provider_rejects_mock_stub_output(self):
        from ruumi_seo_engine.config import EngineConfig
        from ruumi_seo_engine.engine import MockContentProvider

        class BadLiveProvider:
            model = "broken-live-model"
            estimated_cost_usd = None

            def generate_marketing(self, writer_instruction, writer_prompt, cluster, config):
                return MockContentProvider().generate(cluster, config)

        intent = self._new_low_risk_intent()
        cfg = EngineConfig(category_allowlist=(intent["categoryId"],))
        result = run_marketing_skill(intent, config=cfg, provider=BadLiveProvider())
        self.assertEqual(result["package"]["generation"]["origin"], "live_provider")
        hs04_details = [hs["detail"] for hs in result["review"]["inspection"]["hard_stops"] if hs["code"] == "HS04"]
        self.assertTrue(any("Mock stub [UNVERIFIED]" in d for d in hs04_details))
        self.assertFalse(result["review"]["calibration_pass"])

    def test_cli_marketing_dahl_loopback_and_guards(self):
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import threading

        intent = self._new_low_risk_intent()
        # Remove unverified claim so automated checks are clean on the loopback test run.
        intent["evidence_ledger"] = intent["evidence_ledger"][:1]
        sample = self._sample_provider_article()
        secret = "dahl_loopback_secret_token"

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                _ = self.rfile.read(length)
                reply = json.dumps({"choices": [{"message": {"content": json.dumps(sample, ensure_ascii=False)}}]}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(reply)))
                self.end_headers()
                self.wfile.write(reply)

            def log_message(self, format, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with tempfile.TemporaryDirectory() as d:
                req = Path(d) / "req.json"
                out = Path(d) / "out.json"
                key_file = Path(d) / "provider.key"
                key_file.write_text(secret + "\n", encoding="utf-8")
                req.write_text(json.dumps({"intent_request": intent}, ensure_ascii=False), encoding="utf-8")

                # Missing --api-key-file rejected.
                missing_key = subprocess.run(
                    [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req), "--provider", "dahl"],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(missing_key.returncode, 0)

                # Combining --provider dahl with article_override rejected.
                override_req = Path(d) / "override.json"
                override_req.write_text(json.dumps({"intent_request": intent, "article_override": sample}, ensure_ascii=False), encoding="utf-8")
                bad_combo = subprocess.run(
                    [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(override_req), "--provider", "dahl", "--api-key-file", str(key_file)],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(bad_combo.returncode, 0)
                self.assertIn("article_override", bad_combo.stderr)

                # Real CLI subprocess call against ephemeral loopback server.
                ok = subprocess.run(
                    [
                        sys.executable, "-m", "ruumi_seo_engine", "marketing",
                        "--request", str(req), "--output", str(out),
                        "--provider", "dahl", "--api-key-file", str(key_file),
                        "--base-url", f"http://127.0.0.1:{port}/v1",
                        "--model", "loopback-test-model", "--strict-humanizer",
                    ],
                    capture_output=True, text=True,
                )
                self.assertEqual(ok.returncode, 0, ok.stderr)
                raw = out.read_text(encoding="utf-8")
                self.assertNotIn(secret, raw)
                data = json.loads(raw)
                self.assertEqual(data["package"]["generation"]["provider"], "dahl")
                self.assertEqual(data["package"]["generation"]["model"], "loopback-test-model")
                self.assertFalse(data["package"]["generation"]["is_mock"])
                self.assertTrue(data["review"]["inspection"]["engine_contract_valid"])
                self.assertTrue(data["review"]["inspection"]["automated_checks_clean"])
                self.assertFalse(data["review"]["release_ready"])
                self.assertFalse(data["review"]["auto_publish_activated"])
        finally:
            server.shutdown()
            server.server_close()

    def test_reviewer_persona_brief_bound_passed_and_separated_from_publisher(self):
        from ruumi_seo_engine.marketing import REVIEWER_CHECK_ORDER, REVIEWER_PERSONAS

        intent = self._new_low_risk_intent()
        sample = self._sample_provider_article()
        captured = {}

        def spy_reviewer(reviewer_brief, package):
            captured["brief"] = reviewer_brief
            captured["package_digest"] = package["package_digest"]
            return {"reviewer_note": "received explicit brief", "brief_digest": reviewer_brief["reviewer_brief_digest"]}

        result = run_marketing_skill(
            intent,
            article_override=sample,
            reviewer_persona_id="independent_editorial_reviewer",
            reviewer_fn=spy_reviewer,
        )
        review = result["review"]
        brief = review["reviewer_brief"]

        # Verify brief was genuinely passed to Reviewer and matches output digest.
        self.assertEqual(captured["brief"], brief)
        self.assertEqual(review["external_reviewer_assessment"]["brief_digest"], review["reviewer_brief_digest"])

        # Verify persona, authority boundary, and Publisher separation.
        self.assertEqual(brief["persona"]["persona_id"], "independent_editorial_reviewer")
        self.assertIn("Independent Ruumi Editor", brief["persona"]["role_title"])
        self.assertFalse(brief["persona"]["publisher_authorization"])
        self.assertEqual(review["authority"]["scope"], "editorial_assessment_only")
        self.assertFalse(review["authority"]["publisher_authorized"])
        self.assertFalse(review["authority"]["can_publish_to_cms"])
        self.assertFalse(review["authority"]["can_override_vote_policy"])

        # Verify 3 distinct independent reviewer personas matching fixed 2-of-3 boundary.
        self.assertEqual(set(REVIEWER_PERSONAS), {"independent_editorial_reviewer", "evidence_and_risk_reviewer", "multilingual_parity_reviewer"})
        self.assertEqual(len(brief["peer_personas"]), 3)
        self.assertEqual(brief["voting_policy_boundary"]["quorum"], 2)
        self.assertEqual(brief["voting_policy_boundary"]["expected_reviewers"], 3)
        self.assertFalse(brief["voting_policy_boundary"]["overridable_via_release_context"])

        # Verify mandatory inputs, check order, rubric thresholds, hard stops, and structured output.
        for key in ("intent", "strategy", "formula", "sources_and_ledger", "metadata", "package_locales_and_version"):
            self.assertIn(key, brief["mandatory_inputs"])
        self.assertEqual(brief["check_order"], list(REVIEWER_CHECK_ORDER))
        self.assertEqual(len(brief["hard_stops"]), 10)
        self.assertEqual(brief["rubric_and_thresholds"]["calibration_min_weighted_score_unrounded"], 3.5)
        self.assertEqual(brief["rubric_and_thresholds"]["calibration_min_evidence_score"], 4)
        self.assertEqual(set(review["locale_assessments"]), {"en", "bm", "zh"})
        self.assertIn("evidence_audit", review["evidence_summary"])
        self.assertTrue(any(i["code"] == "HS01" for i in review["revision_instructions"]))

    def test_reviewer_callback_mutation_cannot_alter_package_or_voting_binding(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        original_digest = pkg["package_digest"]

        release_ctx = {
            "multilingual": True,
            "metadata_preview_verified": True,
            "evidence_ledger_reviewed": True,
            "mandatory_checks_complete": True,
            "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
            "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
            "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
            "engine_validation_only": False,
            "deadline_reached": True,
            "votes": [
                {"reviewer": "rev-1", "decision": "approve", "package_digest": original_digest},
                {"reviewer": "rev-2", "decision": "approve", "package_digest": original_digest},
                {"reviewer": "rev-3", "decision": "reject", "package_digest": original_digest},
            ],
        }

        def mutating_reviewer(reviewer_brief_arg, package_arg):
            # Mutate every material field on callback arguments.
            package_arg["article"]["body"]["en"] = "Guaranteed void unless stamped! \ufffd"
            package_arg["brief"]["require_disclaimer"] = False
            package_arg["brief"]["risk_level"] = "high"
            package_arg["brief"]["primary_keyword"] = "tampered keyword"
            package_arg["config"]["strict_humanizer"] = True
            package_arg["config"]["locales"].append("xx")
            package_arg["evidence_ledger"].append({
                "claim_id": "BAD",
                "claim": "Injected unverified claim",
                "category": "legal_regulatory",
                "verification_status": "unverified",
                "material": True,
            })
            reviewer_brief_arg["voting_policy_boundary"]["quorum"] = 1
            reviewer_brief_arg["persona"]["publisher_authorization"] = True

            # Also mutate caller's original package via closure reference.
            pkg["article"]["body"]["bm"] = "Tampered via closure"
            pkg["brief"]["risk_level"] = "high"
            pkg["config"]["strict_humanizer"] = True
            pkg["evidence_ledger"][0]["claim"] = "Tampered ledger via closure"
            return {
                "status": "mutated_inputs_and_returned",
                "package_digest": original_digest,
                "reviewer_brief_digest": reviewer_brief_arg_digest,
            }

        from ruumi_seo_engine.marketing import build_reviewer_brief
        reviewer_brief_arg_digest = build_reviewer_brief(
            pkg, computed_digest=original_digest, persona_id="independent_editorial_reviewer"
        )["reviewer_brief_digest"]

        review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=release_ctx,
            reviewer_fn=mutating_reviewer,
        )

        self.assertEqual(review["computed_package_digest"], original_digest)
        self.assertEqual(review["stored_package_digest"], original_digest)
        self.assertFalse(review["package_digest_mismatch"])
        self.assertFalse(review["evidence_ledger_mismatch"])
        self.assertEqual(review["reviewer_brief"]["voting_policy_boundary"]["quorum"], 2)
        self.assertFalse(review["reviewer_brief"]["persona"]["publisher_authorization"])
        self.assertTrue(review["inspection"]["engine_contract_valid"])
        self.assertTrue(review["inspection"]["automated_checks_clean"])
        self.assertEqual(review["inspection"]["hard_stops"], [])
        self.assertEqual(review["vote_result"]["package_digest"], original_digest)
        self.assertEqual(review["vote_result"]["status"], "approved")
        self.assertTrue(review["vote_result"]["passed"])
        self.assertTrue(review["calibration_pass"])
        self.assertTrue(review["release_ready"])
        self.assertFalse(review["auto_publish_activated"])


class H1054ThreeReviewerOrchestrationTests(unittest.TestCase):
    def _ready_ctx(self, digest):
        return {
            "multilingual": True,
            "metadata_preview_verified": True,
            "evidence_ledger_reviewed": True,
            "mandatory_checks_complete": True,
            "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
            "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
            "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
            "engine_validation_only": False,
            "deadline_reached": True,
            "votes": [
                {"reviewer": "rev-1", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-2", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-3", "decision": "reject", "package_digest": digest},
            ],
        }

    def test_offline_three_reviewer_panel_distinct_briefs_and_no_auto_approval(self):
        meta, _, article = _load_passing_fixture()
        result = run_marketing_skill(
            meta["intent_request"],
            article_override=article,
            dimension_scores=meta["dimension_scores"],
            release_context=meta["release_context"],
        )
        panel = result["review"]["three_reviewer_panel"]
        self.assertEqual(panel["panel_mode"], "automated_offline_panel")
        self.assertEqual(panel["expected_reviewers"], 3)
        self.assertEqual(panel["quorum"], 2)
        self.assertTrue(panel["all_briefs_distinct"])
        self.assertTrue(panel["all_digests_match"])
        self.assertTrue(panel["all_publisher_unauthorized"])
        self.assertFalse(panel["auto_approval_applied"])
        self.assertFalse(panel["counts_as_human_signoff"])
        self.assertEqual(panel["callback_errors"], [])
        self.assertEqual(
            set(panel["personas"]),
            {"independent_editorial_reviewer", "evidence_and_risk_reviewer", "multilingual_parity_reviewer"},
        )
        for pid, entry in panel["personas"].items():
            self.assertEqual(entry["persona_id"], pid)
            self.assertEqual(entry["package_digest"], result["review"]["computed_package_digest"])
            self.assertEqual(entry["execution_mode"], "automated_offline_checks")
            self.assertEqual(entry["assessment_status"], "checks_clean_awaiting_independent_vote")
            self.assertFalse(entry["counts_as_human_signoff"])
            self.assertFalse(entry["auto_approved"])
            self.assertFalse(entry["authority"]["publisher_authorized"])
        self.assertIsNone(result["review"]["vote_result"])
        self.assertFalse(result["review"]["release_ready"])

    def test_failing_fixture_routes_hard_stops_to_matching_personas(self):
        data = _load_failing_fixture()
        result = run_marketing_skill(
            data["intent_request"],
            article_override=data["article_override"],
            dimension_scores=data["dimension_scores"],
            release_context=data["release_context"],
        )
        personas = result["review"]["three_reviewer_panel"]["personas"]
        ev_codes = {hs["code"] for hs in personas["evidence_and_risk_reviewer"]["focused_hard_stops"]}
        ml_codes = {hs["code"] for hs in personas["multilingual_parity_reviewer"]["focused_hard_stops"]}
        self.assertTrue({"HS01", "HS02", "HS06", "HS09"}.issubset(ev_codes))
        self.assertEqual(personas["evidence_and_risk_reviewer"]["assessment_status"], "hold_issues_found")
        self.assertIn("HS03", ml_codes)
        self.assertEqual(personas["multilingual_parity_reviewer"]["assessment_status"], "hold_issues_found")

    def test_three_callback_personas_receive_isolated_snapshots_and_cannot_auto_approve_or_sign_off(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        digest = pkg["package_digest"]
        seen = {}

        def make_cb(pid, mutate=False):
            def cb(persona_brief, package_snap):
                seen[pid] = {
                    "brief_digest": persona_brief["reviewer_brief_digest"],
                    "package_copy": json.loads(json.dumps(package_snap)),
                }
                if mutate:
                    package_snap["article"]["body"]["en"] = "TAMPERED BY PEER"
                    package_snap["evidence_ledger"].clear()
                    persona_brief["voting_policy_boundary"]["quorum"] = 1
                    persona_brief["persona"]["publisher_authorization"] = True
                return {
                    "decision": "approve",
                    "package_digest": digest,
                    "reviewer_brief_digest": persona_brief["reviewer_brief_digest"],
                    "counts_as_human_signoff": True,
                    "publisher_authorized": True,
                }
            return cb

        callbacks = {
            "independent_editorial_reviewer": make_cb("independent_editorial_reviewer", mutate=True),
            "evidence_and_risk_reviewer": make_cb("evidence_and_risk_reviewer"),
            "multilingual_parity_reviewer": make_cb("multilingual_parity_reviewer"),
        }
        review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=meta["release_context"],
            reviewer_fns=callbacks,
        )
        panel = review["three_reviewer_panel"]
        self.assertEqual(panel["panel_mode"], "external_callback_panel")
        self.assertTrue(panel["all_briefs_distinct"])
        self.assertTrue(panel["all_digests_match"])
        self.assertTrue(panel["all_publisher_unauthorized"])
        self.assertFalse(panel["auto_approval_applied"])
        self.assertFalse(panel["counts_as_human_signoff"])

        # Peer personas saw identical untampered snapshots.
        self.assertEqual(
            seen["evidence_and_risk_reviewer"]["package_copy"],
            seen["multilingual_parity_reviewer"]["package_copy"],
        )
        self.assertEqual(len({v["brief_digest"] for v in seen.values()}), 3)

        # Callbacks returning approve + forged flags still cannot auto-approve or bypass human gates.
        self.assertIsNone(review["vote_result"])
        self.assertFalse(review["release_ready"])
        self.assertTrue(review["calibration_pass"])
        for entry in panel["personas"].values():
            self.assertEqual(entry["assessment_status"], "callback_approve")
            self.assertFalse(entry["counts_as_human_signoff"])
            self.assertFalse(entry["auto_approved"])
            self.assertFalse(entry["authority"]["publisher_authorized"])

    def test_callback_digest_mismatch_and_error_block_release(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        digest = pkg["package_digest"]

        # Mismatched returned package_digest.
        bad_digest_review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_ctx(digest),
            reviewer_fns={
                "evidence_and_risk_reviewer": lambda b, p: {
                    "decision": "approve",
                    "package_digest": "wrong-digest",
                    "reviewer_brief_digest": b["reviewer_brief_digest"],
                }
            },
        )
        panel = bad_digest_review["three_reviewer_panel"]
        self.assertEqual(panel["panel_mode"], "mixed_panel")
        self.assertFalse(panel["all_digests_match"])
        self.assertEqual(
            panel["personas"]["evidence_and_risk_reviewer"]["assessment_status"],
            "rejected_digest_mismatch",
        )
        self.assertIn("reviewer_panel_digest_mismatch", bad_digest_review["rubric"]["release_blockers"])
        self.assertFalse(bad_digest_review["release_ready"])

        # Mismatched returned reviewer_brief_digest.
        bad_brief_review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_ctx(digest),
            reviewer_fns={
                "multilingual_parity_reviewer": lambda b, p: {
                    "decision": "approve",
                    "package_digest": digest,
                    "reviewer_brief_digest": "wrong-brief-digest",
                }
            },
        )
        self.assertFalse(bad_brief_review["three_reviewer_panel"]["all_digests_match"])
        self.assertEqual(
            bad_brief_review["three_reviewer_panel"]["personas"]["multilingual_parity_reviewer"]["assessment_status"],
            "rejected_brief_digest_mismatch",
        )
        self.assertFalse(bad_brief_review["release_ready"])

        # Callback raising exception fails closed.
        def boom(b, p):
            raise RuntimeError("timeout")

        err_review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_ctx(digest),
            reviewer_fns={"independent_editorial_reviewer": boom},
        )
        self.assertEqual(err_review["three_reviewer_panel"]["callback_errors"], ["independent_editorial_reviewer"])
        self.assertIn("reviewer_panel_callback_error", err_review["rubric"]["release_blockers"])
        self.assertFalse(err_review["release_ready"])

    def test_invalid_empty_or_unbound_callback_responses_hold_release_on_otherwise_ready_package(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        digest = pkg["package_digest"]

        # Baseline control: valid bound structured response allows release_ready when all other gates pass.
        valid_review = review_marketing_package(
            pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_ctx(digest),
            reviewer_fns={
                "independent_editorial_reviewer": lambda b, p: {
                    "decision": "approve",
                    "package_digest": digest,
                    "reviewer_brief_digest": b["reviewer_brief_digest"],
                }
            },
        )
        self.assertTrue(valid_review["three_reviewer_panel"]["all_callbacks_valid"])
        self.assertTrue(valid_review["three_reviewer_panel"]["all_digests_match"])
        self.assertTrue(valid_review["release_ready"])
        self.assertFalse(valid_review["auto_publish_activated"])

        # Empty, non-object, invalid decision, or missing/blank/non-string bindings must ALL hold release.
        bad_cases = [
            ("none", lambda b, p: None, "rejected_invalid_response"),
            ("empty_str", lambda b, p: "", "rejected_invalid_response"),
            ("empty_dict", lambda b, p: {}, "rejected_invalid_response"),
            ("str", lambda b, p: "approve", "rejected_invalid_response"),
            ("list", lambda b, p: ["approve"], "rejected_invalid_response"),
            ("int", lambda b, p: 123, "rejected_invalid_response"),
            ("missing_both", lambda b, p: {"decision": "approve"}, "rejected_digest_mismatch"),
            ("missing_pkg_digest", lambda b, p: {"decision": "approve", "reviewer_brief_digest": b["reviewer_brief_digest"]}, "rejected_digest_mismatch"),
            ("blank_pkg_digest", lambda b, p: {"decision": "approve", "package_digest": "   ", "reviewer_brief_digest": b["reviewer_brief_digest"]}, "rejected_digest_mismatch"),
            ("non_str_pkg_digest", lambda b, p: {"decision": "approve", "package_digest": 999, "reviewer_brief_digest": b["reviewer_brief_digest"]}, "rejected_digest_mismatch"),
            ("missing_brief_digest", lambda b, p: {"decision": "approve", "package_digest": digest}, "rejected_brief_digest_mismatch"),
            ("blank_brief_digest", lambda b, p: {"decision": "approve", "package_digest": digest, "reviewer_brief_digest": ""}, "rejected_brief_digest_mismatch"),
            ("non_str_brief_digest", lambda b, p: {"decision": "approve", "package_digest": digest, "reviewer_brief_digest": None}, "rejected_brief_digest_mismatch"),
            ("invalid_decision", lambda b, p: {"decision": "maybe", "package_digest": digest, "reviewer_brief_digest": b["reviewer_brief_digest"]}, "rejected_invalid_response"),
        ]
        for label, cb, expected_status in bad_cases:
            with self.subTest(case=label):
                rev = review_marketing_package(
                    pkg,
                    dimension_scores=meta["dimension_scores"],
                    release_context=self._ready_ctx(digest),
                    reviewer_fns={"evidence_and_risk_reviewer": cb},
                )
                panel = rev["three_reviewer_panel"]
                entry = panel["personas"]["evidence_and_risk_reviewer"]
                self.assertFalse(panel["all_callbacks_valid"])
                self.assertEqual(panel["invalid_callbacks"], ["evidence_and_risk_reviewer"])
                self.assertEqual(entry["assessment_status"], expected_status)
                self.assertFalse(entry["counts_as_human_signoff"])
                self.assertFalse(entry["auto_approved"])
                self.assertIn("reviewer_panel_invalid_callback_response", rev["rubric"]["release_blockers"])
                self.assertFalse(rev["release_ready"])
                self.assertFalse(rev["auto_publish_activated"])

    def test_mock_offline_output_never_becomes_release_ready_even_with_votes(self):
        meta, _, _ = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        mock_pkg = write_marketing_package(brief)  # MockContentProvider
        digest = mock_pkg["package_digest"]
        review = review_marketing_package(
            mock_pkg,
            dimension_scores=meta["dimension_scores"],
            release_context=self._ready_ctx(digest),
        )
        self.assertTrue(mock_pkg["generation"]["is_mock"])
        self.assertIn("mock_offline_not_release_eligible", review["rubric"]["release_blockers"])
        self.assertFalse(review["release_ready"])
        self.assertFalse(review["auto_publish_activated"])

    def test_reviewer_fns_validation_guards(self):
        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        pkg = write_marketing_package(brief, article_override=article)
        with self.assertRaises(ValueError):
            review_marketing_package(pkg, reviewer_fns={"fake_persona": lambda b, p: {}})
        with self.assertRaises(ValueError):
            review_marketing_package(pkg, reviewer_fns={"evidence_and_risk_reviewer": "not-callable"})
        with self.assertRaises(ValueError):
            review_marketing_package(
                pkg,
                reviewer_fn=lambda b, p: {},
                reviewer_fns={"independent_editorial_reviewer": lambda b, p: {}},
            )

    def test_cli_marketing_includes_three_reviewer_panel_offline(self):
        meta, _, article = _load_passing_fixture()
        payload = {
            "intent_request": meta["intent_request"],
            "article_override": article,
            "dimension_scores": meta["dimension_scores"],
            "release_context": meta["release_context"],
        }
        with tempfile.TemporaryDirectory() as d:
            req = Path(d) / "req.json"
            out = Path(d) / "out.json"
            req.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req), "--output", str(out)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(out.read_text(encoding="utf-8"))
            panel = result["review"]["three_reviewer_panel"]
            self.assertEqual(panel["panel_mode"], "automated_offline_panel")
            self.assertTrue(panel["all_briefs_distinct"])
            self.assertTrue(panel["all_digests_match"])
            self.assertTrue(panel["all_publisher_unauthorized"])
            self.assertFalse(panel["auto_approval_applied"])
            self.assertFalse(panel["counts_as_human_signoff"])
            self.assertFalse(result["review"]["release_ready"])


class H1054BundleIntegrityTests(unittest.TestCase):
    def test_manifest_assets_hashes_and_no_machine_paths(self):
        import re

        repo_root = Path(__file__).resolve().parent.parent
        manifest_path = repo_root / "skills" / "ruumi-arc" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["bundle_id"], "ruumi-arc-bundle")
        self.assertEqual(manifest["skill_name"], "ruumi-arc")
        self.assertEqual(manifest["entry_point"], "skills/ruumi-arc/SKILL.md")
        self.assertTrue((repo_root / manifest["entry_point"]).is_file())
        self.assertGreaterEqual(len(manifest["assets"]), 22)

        machine_path_re = re.compile(r"/home/|/Users/|/root/")
        for entry in manifest["assets"]:
            asset_path = repo_root / entry["path"]
            self.assertTrue(asset_path.is_file(), f"Missing bundled asset: {entry['path']}")
            raw = asset_path.read_bytes()
            self.assertEqual(len(raw), entry["bytes"], f"Byte size mismatch for {entry['path']}")
            self.assertEqual(hashlib.sha256(raw).hexdigest(), entry["sha256"], f"SHA-256 mismatch for {entry['path']}")
            text = raw.decode("utf-8")
            # Avoid matching the literal regex definition in this test file itself.
            if entry["path"] != "tests/test_h1054_marketing.py":
                self.assertIsNone(machine_path_re.search(text), f"Machine path leaked in {entry['path']}")

        # Manifest itself must contain no machine paths.
        self.assertIsNone(machine_path_re.search(manifest_path.read_text(encoding="utf-8")))

    def test_bab_v2_public_internal_separation_and_editorial_checks(self):
        import re

        repo_root = Path(__file__).resolve().parent.parent
        pub_path = repo_root / "docs" / "h1054" / "examples" / "move-out-bab-v2" / "public-articles.md"
        raw = pub_path.read_bytes()
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "d47cea59f345ef80949322c2bdc450aef7d6e704c6728e5a97d05e9acda640a3",
        )
        text = raw.decode("utf-8")
        for forbidden in ("Internal Review Record", "PUBLIC-BODY-START", "msg_50da73e09c0a"):
            self.assertNotIn(forbidden, text)

        parts = [p.strip() for p in re.split(r"\n---\n", text.strip()) if p.strip()]
        self.assertEqual(len(parts), 3)
        article = {"title": {}, "body": {}, "excerpt": {}}
        for loc, part in zip(("en", "bm", "zh"), parts):
            first_line, _, rest = part.partition("\n")
            article["title"][loc] = first_line.lstrip("# ").strip()
            article["body"][loc] = rest.strip()
            article["excerpt"][loc] = article["title"][loc]

        inspection = inspect_editorial_draft(
            article,
            locales=("en", "bm", "zh"),
            require_disclaimer=True,
            expected_ruumi_links=["https://ruumi.com.my/user-guide", "https://ruumi.com.my/property"],
        )
        self.assertTrue(inspection["automated_checks_clean"], inspection["hard_stops"])
        self.assertEqual(
            set(inspection["ruumi_links"]["verified_in_baseline"]),
            {"https://ruumi.com.my/user-guide", "https://ruumi.com.my/property"},
        )

    def test_v3_examples_public_internal_separation_and_editorial_checks(self):
        repo_root = Path(__file__).resolve().parent.parent
        cases = [
            (
                repo_root / "docs" / "h1054" / "examples" / "move-in-inventory-pas-v3" / "public-articles.md",
                23677,
                "d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec",
                ["https://ruumi.com.my/user-guide", "https://ruumi.com.my/property"],
            ),
            (
                repo_root / "docs" / "h1054" / "examples" / "rental-total-cost-abt-v3" / "public-articles.md",
                35165,
                "8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b",
                ["https://ruumi.com.my/property"],
            ),
        ]
        for pub_path, expected_bytes, expected_sha256, expected_links in cases:
            with self.subTest(path=pub_path.relative_to(repo_root).as_posix()):
                raw = pub_path.read_bytes()
                self.assertEqual(len(raw), expected_bytes)
                self.assertEqual(hashlib.sha256(raw).hexdigest(), expected_sha256)
                text = raw.decode("utf-8")
                for forbidden in (
                    "Internal Review Record",
                    "Internal only",
                    "PUBLIC-BODY-START",
                    "msg_f17133ce0925",
                    "msg_7ff4b595c177",
                    "/tmp/opencode",
                ):
                    self.assertNotIn(forbidden, text)

                sections = parse_markdown_trilingual_fixture(text)
                article = {
                    "title": {loc: sections[loc]["title"] for loc in ("en", "bm", "zh")},
                    "body": {loc: sections[loc]["body"] for loc in ("en", "bm", "zh")},
                    "excerpt": {loc: sections[loc]["excerpt"] for loc in ("en", "bm", "zh")},
                }
                inspection = inspect_editorial_draft(
                    article,
                    locales=("en", "bm", "zh"),
                    require_disclaimer=True,
                    expected_ruumi_links=expected_links,
                )
                self.assertTrue(inspection["automated_checks_clean"], inspection["hard_stops"])
                self.assertEqual(inspection["hard_stops"], [])
                self.assertEqual(set(inspection["ruumi_links"]["verified_in_baseline"]), set(expected_links))
                self.assertEqual(inspection["ruumi_links"]["missing_expected_ruumi_links"], [])
                self.assertEqual(inspection["ruumi_links"]["unregistered_ruumi_links"], [])
                for loc in ("en", "bm", "zh"):
                    self.assertEqual(inspection["locale_checks"][loc]["warnings"], [])

        notes_text = (repo_root / "docs" / "h1054" / "examples" / "v3-internal-review-notes.md").read_text(encoding="utf-8")
        self.assertNotIn("/tmp/opencode", notes_text)
        self.assertIn("msg_f17133ce0925", notes_text)
        self.assertIn("msg_7ff4b595c177", notes_text)
        self.assertIn("not release-ready", notes_text)

    def test_p01_a_editorial_v2_public_internal_separation_and_editorial_checks(self):
        repo_root = Path(__file__).resolve().parent.parent
        ex_dir = repo_root / "docs" / "h1054" / "examples" / "p01-a-editorial-v2"
        pub_path = ex_dir / "public-articles.md"
        raw = pub_path.read_bytes()
        self.assertEqual(len(raw), 30759)
        self.assertEqual(
            hashlib.sha256(raw).hexdigest(),
            "d4c4e7fe456f29e6db03ef361a8aa2cbefd77c674a71a044f39b0ccb2fb4535b",
        )
        text = raw.decode("utf-8")
        for forbidden in (
            "Internal only",
            "Internal Review Record",
            "msg_157ed3587b36",
            "msg_26631f634af2",
            "msg_f04affb7fc4f",
            "msg_5a75119c1baf",
            "/tmp/h1054",
            "stdout.jsonl",
        ):
            self.assertNotIn(forbidden, text)

        expected_links = ["https://ruumi.com.my/user-guide", "https://ruumi.com.my/property"]
        sections = parse_markdown_trilingual_fixture(text)
        article = {
            "title": {loc: sections[loc]["title"] for loc in ("en", "bm", "zh")},
            "body": {loc: sections[loc]["body"] for loc in ("en", "bm", "zh")},
            "excerpt": {loc: sections[loc]["excerpt"] for loc in ("en", "bm", "zh")},
        }
        inspection = inspect_editorial_draft(
            article,
            locales=("en", "bm", "zh"),
            require_disclaimer=True,
            expected_ruumi_links=expected_links,
        )
        self.assertTrue(inspection["automated_checks_clean"], inspection["hard_stops"])
        self.assertEqual(inspection["hard_stops"], [])
        self.assertEqual(set(inspection["ruumi_links"]["verified_in_baseline"]), set(expected_links))
        self.assertEqual(inspection["ruumi_links"]["missing_expected_ruumi_links"], [])
        self.assertEqual(inspection["ruumi_links"]["unregistered_ruumi_links"], [])
        for loc in ("en", "bm", "zh"):
            self.assertEqual(inspection["locale_checks"][loc]["warnings"], [])

        # Confirm raw traces / browser captures / full 65 KB ledger are not bundled.
        bundled_names = sorted(p.name for p in ex_dir.iterdir())
        self.assertEqual(bundled_names, ["README.md", "internal-review-record.md", "public-articles.md"])

        rec_text = (ex_dir / "internal-review-record.md").read_text(encoding="utf-8")
        for required in (
            "msg_157ed3587b36",
            "msg_26631f634af2",
            "4.40/5",
            "HS03",
            "HS07",
            "Post-experiment editorial revision",
            "msg_f04affb7fc4f",
            "msg_5a75119c1baf",
            "4.00",
            "3.85",
            "3.25",
            "not release-ready",
            "https://ruumi.com.my/user-guide",
            "https://ruumi.com.my/property",
        ):
            self.assertIn(required, rec_text)
        self.assertNotIn("/tmp/h1054", rec_text)

    def test_hs03_cjk_numbers_trailing_period_decimals_and_confirm_word(self):
        # 1) CJK-adjacent numbers 850 vs 900 must trigger HS03.
        mismatch = {
            "title": {"en": "Deposit", "bm": "Deposit", "zh": "押金"},
            "excerpt": {"en": "Deposit note", "bm": "Nota deposit", "zh": "押金说明"},
            "body": {
                "en": "The deposit is 850 ringgit.",
                "bm": "Deposit ialah 850 ringgit.",
                "zh": "押金为900令吉。",
            },
        }
        res_mismatch = inspect_editorial_draft(mismatch, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertIn("HS03", {hs["code"] for hs in res_mismatch["hard_stops"]})
        self.assertEqual(res_mismatch["locale_checks"]["zh"]["numbers"], ["900"])

        # 2) Same CJK-adjacent number 850 across locales passes cleanly.
        match_cjk = json.loads(json.dumps(mismatch))
        match_cjk["body"]["zh"] = "押金为850令吉。"
        res_cjk = inspect_editorial_draft(match_cjk, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertEqual(res_cjk["hard_stops"], [])
        self.assertEqual(res_cjk["locale_checks"]["zh"]["numbers"], ["850"])

        # 3) Trailing sentence period on RM850. equals RM850, and confirm. stays non-numeric.
        trailing = {
            "title": {"en": "Rent", "bm": "Sewa", "zh": "租金"},
            "excerpt": {"en": "Rent note", "bm": "Nota sewa", "zh": "租金说明"},
            "body": {
                "en": "Please confirm. The deposit is RM850.",
                "bm": "Sila sahkan. Deposit ialah RM850",
                "zh": "请确认。押金为RM850。",
            },
        }
        res_trailing = inspect_editorial_draft(trailing, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertEqual(res_trailing["hard_stops"], [])
        for loc in ("en", "bm", "zh"):
            self.assertEqual(res_trailing["locale_checks"][loc]["numbers"], ["rm850"])

        # 4) Decimals and thousands separators remain supported and distinct.
        decimals = {
            "title": {"en": "Rent", "bm": "Sewa", "zh": "租金"},
            "excerpt": {"en": "Rent note", "bm": "Nota sewa", "zh": "租金说明"},
            "body": {
                "en": "Monthly rent is RM1,200.50. Service fee is 10.5%.",
                "bm": "Sewa bulanan ialah RM1200.50 dan caj ialah 10.5%.",
                "zh": "月租为RM1,200.50。服务费为10.5%。",
            },
        }
        res_dec = inspect_editorial_draft(decimals, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertEqual(res_dec["hard_stops"], [])
        self.assertEqual(res_dec["locale_checks"]["en"]["numbers"], ["rm1200.50", "10.5%"])
        self.assertEqual(res_dec["locale_checks"]["bm"]["numbers"], ["rm1200.50", "10.5%"])
        self.assertEqual(res_dec["locale_checks"]["zh"]["numbers"], ["rm1200.50", "10.5%"])

        # Decimal value difference must trigger HS03.
        dec_mismatch = json.loads(json.dumps(decimals))
        dec_mismatch["body"]["zh"] = "月租为RM1,200.75。服务费为10.5%。"
        res_dec_bad = inspect_editorial_draft(dec_mismatch, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertIn("HS03", {hs["code"] for hs in res_dec_bad["hard_stops"]})

        # Word-final rm before punctuation stays non-numeric (confirm., term., form.).
        non_num = {
            "title": {"en": "Check", "bm": "Semak", "zh": "确认"},
            "excerpt": {"en": "Note", "bm": "Nota", "zh": "说明"},
            "body": {
                "en": "Please confirm. Read the term. Fill the form.",
                "bm": "Sila sahkan. Baca syarat. Isi borang.",
                "zh": "请确认。阅读条款。填写表格。",
            },
        }
        res_non_num = inspect_editorial_draft(non_num, locales=("en", "bm", "zh"), require_disclaimer=False)
        self.assertEqual(res_non_num["hard_stops"], [])
        self.assertEqual(res_non_num["locale_checks"]["en"]["numbers"], [])

    def test_bundled_markdown_relative_links_resolve(self):
        import re

        repo_root = Path(__file__).resolve().parent.parent
        docs = [
            repo_root / "docs" / "H1054-MARKETING.md",
            repo_root / "docs" / "h1054" / "editorial-baseline.md",
            repo_root / "docs" / "h1054" / "examples" / "move-out-bab-v2" / "README.md",
            repo_root / "docs" / "h1054" / "examples" / "move-out-bab-v2" / "internal-review-record.md",
            repo_root / "docs" / "h1054" / "examples" / "move-in-inventory-pas-v3" / "README.md",
            repo_root / "docs" / "h1054" / "examples" / "rental-total-cost-abt-v3" / "README.md",
            repo_root / "docs" / "h1054" / "examples" / "v3-internal-review-notes.md",
            repo_root / "docs" / "h1054" / "examples" / "p01-a-editorial-v2" / "README.md",
            repo_root / "docs" / "h1054" / "examples" / "p01-a-editorial-v2" / "internal-review-record.md",
            repo_root / "skills" / "ruumi-arc" / "SKILL.md",
        ]
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        for doc in docs:
            content = doc.read_text(encoding="utf-8")
            for target in link_re.findall(content):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel = target.split("#", 1)[0]
                if not rel:
                    continue
                resolved = (doc.parent / rel).resolve()
                self.assertTrue(resolved.exists(), f"Broken relative link in {doc.relative_to(repo_root)}: {target}")

    def test_symlink_distribution_resolves_references_and_runs_cli_outside_checkout_without_pip(self):
        import re
        import shutil

        repo_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bundle_root = root / "bundle"
            # Copy full relevant bundle layout (no .git, no .venv, no pip install).
            for rel_dir in ("src/ruumi_seo_engine", "skills/ruumi-arc", "docs/h1054", "tests/fixtures/h1054"):
                shutil.copytree(repo_root / rel_dir, bundle_root / rel_dir)
            shutil.copy2(repo_root / "docs" / "H1054-MARKETING.md", bundle_root / "docs" / "H1054-MARKETING.md")

            # Symlink skills/ruumi-arc into a simulated Codex skills directory while keeping bundle source.
            codex_skills = root / "codex_home" / ".codex" / "skills"
            codex_skills.mkdir(parents=True)
            skill_link = codex_skills / "ruumi-arc"
            skill_link.symlink_to(bundle_root / "skills" / "ruumi-arc", target_is_directory=True)

            # Resolve references from physical symlink target.
            physical_skill_dir = skill_link.resolve()
            self.assertEqual(physical_skill_dir, (bundle_root / "skills" / "ruumi-arc").resolve())
            resolved_repo = physical_skill_dir.parents[1]
            self.assertEqual(resolved_repo, bundle_root.resolve())

            skill_md = physical_skill_dir / "SKILL.md"
            link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
            for target in link_re.findall(skill_md.read_text(encoding="utf-8")):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                rel = target.split("#", 1)[0]
                if rel:
                    self.assertTrue((physical_skill_dir / rel).resolve().exists(), f"Unresolved link from symlink target: {target}")

            # Verify manifest relative paths resolve cleanly from resolved_repo.
            manifest = json.loads((physical_skill_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertTrue((resolved_repo / manifest["entry_point"]).is_file())
            self.assertTrue((resolved_repo / "docs/h1054/editorial-baseline.md").is_file())
            self.assertTrue((resolved_repo / "tests/fixtures/h1054/rental_checklist_pas.md").is_file())

            # Run CLI from an external working directory outside bundle_root via PYTHONPATH (no pip).
            ext_dir = root / "external_workdir"
            ext_dir.mkdir()
            req_path = ext_dir / "request.json"
            out_path = ext_dir / "result.json"
            req_path.write_text(
                json.dumps(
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
                                "https://ruumi.com.my/property",
                            ],
                            "evidence_ledger": [],
                        }
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, "-m", "ruumi_seo_engine", "marketing", "--request", str(req_path), "--output", str(out_path)],
                cwd=ext_dir,
                env={"PYTHONPATH": str(resolved_repo / "src"), "PATH": "/usr/local/bin:/usr/bin:/bin"},
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            result = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(result["skill"], "ruumi-marketing")
            self.assertEqual(result["package"]["generation"]["origin"], "mock_offline")
            self.assertEqual(result["review"]["three_reviewer_panel"]["panel_mode"], "automated_offline_panel")
            self.assertTrue(result["review"]["three_reviewer_panel"]["all_briefs_distinct"])
            self.assertFalse(result["review"]["calibration_pass"])
            self.assertFalse(result["review"]["release_ready"])

    def test_writer_prompt_preserves_ledger_reviewer_and_review_blocks_missing_reviewer(self):
        from ruumi_seo_engine.config import EngineConfig
        from ruumi_seo_engine.marketing import build_writer_prompt

        meta, _, article = _load_passing_fixture()
        brief = plan_marketing_brief(meta["intent_request"])
        cfg = EngineConfig(category_allowlist=(brief["categoryId"],))
        prompt = build_writer_prompt(brief, cfg)

        # Reviewer and specific_claim fields must survive build_writer_prompt intact.
        self.assertEqual(prompt["evidence_ledger"][0]["reviewer"], "REIN")
        self.assertEqual(prompt["evidence_ledger"][1]["reviewer"], "REIN")
        self.assertTrue(prompt["evidence_ledger"][0]["specific_claim"])
        audit = validate_evidence_ledger(prompt["evidence_ledger"], require_reviewer=True)
        self.assertEqual(audit["missing_reviewers"], [])
        self.assertTrue(audit["valid"])

        # Removing reviewer from a verified claim must block release even if evidence_ledger_reviewed=True.
        bad_intent = json.loads(json.dumps(meta["intent_request"]))
        bad_intent["evidence_ledger"][0]["reviewer"] = ""
        bad_brief = plan_marketing_brief(bad_intent)
        bad_pkg = write_marketing_package(bad_brief, article_override=article)
        digest = bad_pkg["package_digest"]
        ctx = {
            "multilingual": True,
            "metadata_preview_verified": True,
            "evidence_ledger_reviewed": True,
            "mandatory_checks_complete": True,
            "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
            "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
            "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
            "engine_validation_only": False,
            "deadline_reached": True,
            "votes": [
                {"reviewer": "rev-1", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-2", "decision": "approve", "package_digest": digest},
                {"reviewer": "rev-3", "decision": "reject", "package_digest": digest},
            ],
        }
        review = review_marketing_package(bad_pkg, dimension_scores=meta["dimension_scores"], release_context=ctx)
        self.assertEqual(review["inspection"]["evidence_audit"]["missing_reviewers"], ["C1"])
        self.assertIn("evidence_ledger_reviewer_missing", review["rubric"]["release_blockers"])
        self.assertFalse(review["vote_result"]["passed"])
        self.assertFalse(review["release_ready"])

    def test_ledger_reviewer_rejects_placeholders_and_allows_valid_reviewers_on_ready_package(self):
        meta, _, article = _load_passing_fixture()

        def make_ready_ctx(digest):
            return {
                "multilingual": True,
                "metadata_preview_verified": True,
                "evidence_ledger_reviewed": True,
                "mandatory_checks_complete": True,
                "native_bm_signoff": {"reviewer": "native-bm-reviewer", "date": "2026-12-26"},
                "native_zh_signoff": {"reviewer": "native-zh-reviewer", "date": "2026-12-26"},
                "human_review": {"reviewer": "editor-lead", "manual_fact_check_completed": True},
                "engine_validation_only": False,
                "deadline_reached": True,
                "votes": [
                    {"reviewer": "rev-1", "decision": "approve", "package_digest": digest},
                    {"reviewer": "rev-2", "decision": "approve", "package_digest": digest},
                    {"reviewer": "rev-3", "decision": "reject", "package_digest": digest},
                ],
            }

        # Valid reviewer control passes all gates.
        for valid_name in ("REIN", "Alice Tan", "editor-lead"):
            with self.subTest(valid_reviewer=valid_name):
                ok_intent = json.loads(json.dumps(meta["intent_request"]))
                ok_intent["evidence_ledger"][0]["reviewer"] = valid_name
                ok_pkg = write_marketing_package(plan_marketing_brief(ok_intent), article_override=article)
                ok_review = review_marketing_package(
                    ok_pkg,
                    dimension_scores=meta["dimension_scores"],
                    release_context=make_ready_ctx(ok_pkg["package_digest"]),
                )
                self.assertEqual(ok_review["inspection"]["evidence_audit"]["missing_reviewers"], [])
                self.assertTrue(ok_review["vote_result"]["passed"])
                self.assertTrue(ok_review["release_ready"])
                self.assertFalse(ok_review["auto_publish_activated"])

        # Common placeholders (including case, whitespace, NFKC, brackets, and non-strings) must block.
        placeholders = [
            "",
            "   ",
            "TBD",
            "  tbd  ",
            "TbD",
            "ＴＢＤ",
            "[TBD]",
            "placeholder",
            "PLACEHOLDER",
            "  Placeholder  ",
            "pending",
            "PENDING",
            "Pending  Review",
            "none",
            "null",
            "N/A",
            "unknown",
            "unassigned",
            "anonymous",
            "reviewer",
            "---",
            "???",
            None,
            123,
        ]
        for bad_name in placeholders:
            with self.subTest(placeholder_reviewer=bad_name):
                bad_intent = json.loads(json.dumps(meta["intent_request"]))
                bad_intent["evidence_ledger"][0]["reviewer"] = bad_name
                bad_pkg = write_marketing_package(plan_marketing_brief(bad_intent), article_override=article)
                bad_review = review_marketing_package(
                    bad_pkg,
                    dimension_scores=meta["dimension_scores"],
                    release_context=make_ready_ctx(bad_pkg["package_digest"]),
                )
                self.assertEqual(bad_review["inspection"]["evidence_audit"]["missing_reviewers"], ["C1"])
                self.assertIn("evidence_ledger_reviewer_missing", bad_review["rubric"]["release_blockers"])
                self.assertFalse(bad_review["vote_result"]["passed"])
                self.assertFalse(bad_review["release_ready"])
                self.assertFalse(bad_review["auto_publish_activated"])

    def test_fixture_parser_skips_leading_disclaimer_for_excerpt_while_keeping_body_disclaimer(self):
        md_text = (Path(__file__).parent / "fixtures" / "h1054" / "rental_checklist_pas.md").read_text(encoding="utf-8")
        sections = parse_markdown_trilingual_fixture(md_text)
        self.assertTrue(sections["en"]["excerpt"].startswith("You’ve found a place"))
        self.assertTrue(sections["bm"]["excerpt"].startswith("Anda sudah menjumpai rumah sewa"))
        self.assertTrue(sections["zh"]["excerpt"].startswith("你找到了一间租金符合预算的房子"))
        # Disclaimer must stay intact inside each body.
        self.assertIn("does not constitute legal advice", sections["en"]["body"])
        self.assertIn("bukan nasihat undang-undang", sections["bm"]["body"])
        self.assertIn("不构成法律意见", sections["zh"]["body"])

        # Section with only a disclaimer paragraph falls back safely instead of raising.
        only_disc = "## EN · Sample\n\nThis guide is for general guidance and does not constitute legal advice.\n"
        parsed = parse_markdown_trilingual_fixture(only_disc)
        self.assertIn("does not constitute legal advice", parsed["en"]["excerpt"])


if __name__ == "__main__":
    unittest.main()
