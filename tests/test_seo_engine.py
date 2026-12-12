import unittest
import csv
import json
import tempfile
import tracemalloc
import io
import zipfile
from unittest.mock import patch
from urllib.error import HTTPError
from pathlib import Path

from ruumi_seo_engine.config import EngineConfig
from ruumi_seo_engine.engine import MockContentProvider, validate_article, generate_batch, CheckpointStore, DisabledLiveProvider, check_anti_ai_tells
from ruumi_seo_engine.pipeline import ingest_keywords, cluster_keywords, read_csv, filter_approved_clusters, review_clusters


class ContractTests(unittest.TestCase):
    def test_humanizer_disabled(self):
        with self.assertRaises(PermissionError):
            EngineConfig(humanizer_enabled=True)

    def test_article_contract(self):
        config = EngineConfig(category_allowlist=("550e8400-e29b-41d4-a716-446655440000",))
        self.assertEqual(config.locales, ("en", "bm", "zh"))
        article = MockContentProvider().generate({"representative_keyword": "rental deposit", "categoryId": config.category_allowlist[0]}, config)
        self.assertTrue(article["title"]["bm"].startswith("Panduan:"))
        validate_article(article, "rental deposit", config.locales, config.category_allowlist, config.body_format)
        article["slug"] = "irrelevant"
        with self.assertRaises(ValueError):
            validate_article(article, "rental deposit", config.locales, config.category_allowlist, config.body_format)

    def test_custom_locales_and_html(self):
        config = EngineConfig(locales=("a", "b", "c"), body_format="html", category_allowlist=(CATEGORY,))
        article = MockContentProvider().generate(cluster(), config)
        self.assertTrue(article["body"]["a"].startswith("<p>"))
        self.assertTrue(validate_article(article, "rental deposit", config.locales, config.category_allowlist, "html"))
        del article["title"]["a"]
        with self.assertRaises(ValueError): validate_article(article, "rental deposit", config.locales, config.category_allowlist, "html")

    def test_live_disabled(self):
        with self.assertRaises(PermissionError): DisabledLiveProvider().generate({}, EngineConfig())

    def test_humanizer_authorization_and_anti_ai_defaults(self):
        cfg = EngineConfig(humanizer_enabled=True, humanizer_authorized=True)
        self.assertTrue(cfg.humanizer_enabled)
        self.assertTrue(cfg.humanizer_authorized)
        self.assertTrue(cfg.anti_ai_style)
        self.assertFalse(cfg.strict_humanizer)
        with self.assertRaises(PermissionError):
            EngineConfig(humanizer_enabled=True, humanizer_authorized=False)

    def test_placeholder_stubs_rejected(self):
        cfg = EngineConfig(category_allowlist=(CATEGORY,))
        base = MockContentProvider().generate(cluster(), cfg)
        for stub in ("...", "…", "???", "TBD", "TODO"):
            bad = json.loads(json.dumps(base))
            bad["body"]["en"] = stub
            with self.assertRaises(ValueError):
                validate_article(bad, "rental deposit", cfg.locales, cfg.category_allowlist, "markdown")
            bad_title = json.loads(json.dumps(base))
            bad_title["metaDesc"] = stub
            with self.assertRaises(ValueError):
                validate_article(bad_title, "rental deposit", cfg.locales, cfg.category_allowlist, "markdown")
        short_body = json.loads(json.dumps(base))
        short_body["body"]["en"] = "## Heading\n\n..."
        with self.assertRaises(ValueError):
            validate_article(short_body, "rental deposit", cfg.locales, cfg.category_allowlist, "markdown")
        html_stub = json.loads(json.dumps(base))
        html_stub["body"] = {loc: "<p>...</p>" for loc in cfg.locales}
        with self.assertRaises(ValueError):
            validate_article(html_stub, "rental deposit", cfg.locales, cfg.category_allowlist, "html")

    def test_check_anti_ai_tells_and_strict_humanizer(self):
        clean_text = "## Deposit rules\n\nLandlords hold the security deposit until the tenancy ends and return it after checking the property."
        self.assertEqual(check_anti_ai_tells(clean_text), [])
        bad_samples = [
            "Security deposits — when handled right — prevent disputes.",
            "Stay flexible – move out anytime.",
            "- **Deposit**: Two months of rent.",
            "1. **Verify landlord** – check the title deed.",
            "- **押金**：两个月租金。",
            "It is not just a contract, but a safety net.",
            "It's not a rule, it's a safeguard.",
            "Let's dive in to the details.",
            "A written contract is crucial for both sides.",
            "The receipt serves as proof of payment.",
            "This clause stands as a testament to clear terms.",
        ]
        for sample in bad_samples:
            self.assertTrue(check_anti_ai_tells(sample), f"Expected tell detection for: {sample}")
        clean_article = {
            "slug": "rental-deposit",
            "title": {"en": "Rental deposit guide", "bm": "Panduan deposit sewa", "zh": "租房押金指南"},
            "body": {
                "en": "## Rental deposit guide\n\nLandlords collect a security deposit before move-in and return it after inspection.",
                "bm": "## Panduan deposit sewa\n\nTuan rumah mengutip deposit keselamatan sebelum masuk dan memulangkannya selepas pemeriksaan.",
                "zh": "## 租房押金指南\n\n房东在入住前收取押金，并在退房检查后退还。",
            },
            "excerpt": {
                "en": "How rental deposits work for tenants and landlords.",
                "bm": "Cara deposit sewa berfungsi untuk penyewa dan tuan rumah.",
                "zh": "租房押金对租客和房东的作用说明。",
            },
            "categoryId": CATEGORY,
            "metaTitle": "Rental deposit guide",
            "metaDesc": "How rental deposits work for tenants and landlords.",
            "schemaType": "ARTICLE",
        }
        self.assertTrue(validate_article(clean_article, "rental deposit", ("en", "bm", "zh"), [CATEGORY], "markdown", strict_humanizer=True))
        dirty = json.loads(json.dumps(clean_article))
        dirty["body"]["en"] += "\n\n- **Tip**: Always keep receipts."
        self.assertTrue(validate_article(dirty, "rental deposit", ("en", "bm", "zh"), [CATEGORY], "markdown", strict_humanizer=False))
        with self.assertRaises(ValueError):
            validate_article(dirty, "rental deposit", ("en", "bm", "zh"), [CATEGORY], "markdown", strict_humanizer=True)


CATEGORY = "550e8400-e29b-41d4-a716-446655440000"


def cluster(cid="1"):
    return {"cluster_id": cid, "representative_keyword": "rental deposit", "review_status": "approved", "reviewed_by": "reviewer", "categoryId": CATEGORY}


class PipelineTests(unittest.TestCase):
    def test_merge_and_transaction(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with (d / "input.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["normalized_keyword", "original_forms_json", "provenance_json"]); w.writeheader()
                for keyword, source in [("Rental Deposit", "a"), (" rental deposit ", "b"), ("house for rent", "c")]:
                    w.writerow({"normalized_keyword": keyword, "original_forms_json": json.dumps([keyword]), "provenance_json": json.dumps([{"source": source}])})
            ingest_keywords(d / "input.csv", d / "normal.csv")
            rows = list(read_csv(d / "normal.csv"))
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(json.loads(rows[0]["provenance_json"])), 2)
            self.assertEqual(len(json.loads(rows[0]["original_forms_json"])), 2)
            cluster_keywords(d / "normal.csv", d / "out")
            self.assertEqual(len(list(read_csv(d / "out/landing_listing_bucket.csv"))), 1)

    def test_review_gate(self):
        rows = [cluster(), {**cluster("2"), "review_status": "needs_review"}, {**cluster("3"), "categoryId": "bad"}, {**cluster("4"), "intent_candidate": "transactional_search"}]
        self.assertEqual(len(list(filter_approved_clusters(rows, [CATEGORY]))), 1)
        self.assertEqual(list(filter_approved_clusters([{**cluster(), "reviewed_by": ""}], [CATEGORY])), [])
        self.assertEqual(len(list(filter_approved_clusters([{**rows[-1], "transactional_override": True}], [CATEGORY]))), 0)
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with (d / "review.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerow(rows[0])
            (d / "decisions.json").write_text('{}'); (d / "allow.json").write_text(json.dumps([CATEGORY]))
            self.assertEqual(len(review_clusters(d / "review.csv", d / "decisions.json", d / "allow.json", d / "approved.csv")), 1)
            (d / "decisions.json").write_text(json.dumps({"1": {"review_status": "approved", "reviewed_by": "reviewer", "primary_keyword_override": "deposit guide"}}))
            self.assertEqual(review_clusters(d / "review.csv", d / "decisions.json", d / "allow.json", d / "approved.csv")[0]["reviewed_by"], "reviewer")
            self.assertEqual(next(read_csv(d / "approved.csv"))["primary_keyword_override"], "deposit guide")
            (d / "decisions.json").write_text(json.dumps({"1": {"review_status": "approved", "reviewed_by": "Alice"}}))
            with self.assertRaises(ValueError): review_clusters(d / "review.csv", d / "decisions.json", d / "allow.json", d / "approved.csv")

    def test_review_rejects_invalid_reviewers_and_intent_override(self):
        for reviewer in (None, 123, "", "none", " NULL "):
            self.assertEqual(list(filter_approved_clusters([{**cluster(), "reviewed_by": reviewer}], [CATEGORY])), [])
        self.assertEqual(list(filter_approved_clusters([{**cluster(), "reviewed_by": " Alice "}], [CATEGORY]))[0]["reviewed_by"], " Alice ")
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            rows = [{**cluster("1"), "intent_candidate": "transactional_search", "content_action_candidate": "manual_review"}, {**cluster("2"), "intent_candidate": "unknown", "content_action_candidate": "review_landing_page_or_listing"}]
            with (d / "review.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
            (d / "decisions.json").write_text(json.dumps({r["cluster_id"]: {"intent_candidate": "informational", "content_action_candidate": "review_article_candidate"} for r in rows}))
            (d / "allow.json").write_text(json.dumps([CATEGORY]))
            self.assertEqual(review_clusters(d / "review.csv", d / "decisions.json", d / "allow.json", d / "approved.csv"), [])

    def test_locations_and_topics_remain_separate(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            keywords = ["rental guide cheras", "rental guide kota damansara", "how to advertise rental property malaysia", "how to tenancy agreement malaysia"]
            with (d / "input.csv").open("w", newline="") as f:
                w = csv.writer(f); w.writerow(["keyword"]); w.writerows([[k] for k in keywords])
            ingest_keywords(d / "input.csv", d / "normal.csv")
            cluster_keywords(d / "normal.csv", d / "out")
            rows = {r["normalized_keyword"]: r for r in read_csv(d / "out/keywords.clustered.csv")}
            self.assertEqual(json.loads(rows[keywords[1]]["locations_explicit_json"]), ["kota damansara"])
            self.assertNotEqual(rows[keywords[0]]["cluster_id"], rows[keywords[1]]["cluster_id"])
            self.assertNotEqual(rows[keywords[2]]["cluster_id"], rows[keywords[3]]["cluster_id"])

    def test_listing_intent_and_location_separation(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            keywords = ["apartment for rent in cyberjaya without deposit", "apartment for rent in puchong without deposit", "room for rent in cyberjaya", "rumah sewa cyberjaya", "deposit sewa rumah malaysia", "cara elak scam sewa rumah", "tenancy agreement malaysia"]
            with (d / "input.csv").open("w", newline="") as f:
                w = csv.writer(f); w.writerow(["keyword"]); w.writerows([[k] for k in keywords])
            ingest_keywords(d / "input.csv", d / "normal.csv")
            cluster_keywords(d / "normal.csv", d / "out")
            rows = {r["normalized_keyword"]: r for r in read_csv(d / "out/keywords.clustered.csv")}
            self.assertEqual({r["normalized_keyword"] for r in read_csv(d / "out/landing_listing_bucket.csv")}, set(keywords[:4]))
            self.assertTrue(all(rows[k]["intent_candidate"] == "informational" for k in keywords[4:]))
            self.assertNotEqual(rows[keywords[0]]["cluster_id"], rows[keywords[1]]["cluster_id"])
            self.assertEqual(json.loads(rows[keywords[0]]["locations_explicit_json"]), ["cyberjaya"])

    def test_36000_rows(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            with (d / "input.csv").open("w", newline="") as f:
                w = csv.writer(f); w.writerow(["keyword"])
                for i in range(36000): w.writerow([f"rental deposit advice {i}"])
            tracemalloc.start()
            ingest_keywords(d / "input.csv", d / "normal.csv")
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            self.assertLess(peak, 20_000_000)
            cluster_keywords(d / "normal.csv", d / "out")
            self.assertEqual(json.loads((d / "out/summary.json").read_text())["keyword_count"], 36000)
            self.assertGreater(int(next(read_csv(d / "out/clusters.review.csv"))["keyword_count"]), 1)


class BatchTests(unittest.TestCase):
    def test_output_lock_contention_preserves_lock_owner_file(self):
        from ruumi_seo_engine.engine import BatchLock
        with tempfile.TemporaryDirectory() as d:
            lock = Path(d) / ".batch.lock"
            lock.write_text("other process", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "locked"):
                with BatchLock(lock): pass
            self.assertEqual(lock.read_text(encoding="utf-8"), "other process")

    def test_atomic_output_replacement_preserves_previous_on_replace_error(self):
        from ruumi_seo_engine.engine import _atomic_write
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "articles.json"
            target.write_text("old", encoding="utf-8")
            with patch("ruumi_seo_engine.engine.os.replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError): _atomic_write(target, "new")
            self.assertEqual(target.read_text(encoding="utf-8"), "old")
            self.assertEqual(list(Path(d).glob("*.tmp")), [])

    def test_delivery_validator_valid_and_rejects_mismatches(self):
        from ruumi_seo_engine.delivery import validate_delivery
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "pkg"; (root / "articles").mkdir(parents=True); (root / "images").mkdir()
            cfg = EngineConfig(category_allowlist=(CATEGORY,))
            article = {**MockContentProvider().generate({**cluster(), "primary_keyword_override": "rental deposit"}, cfg), "id": "12"}
            # Minimal valid WebP fixture generated in-memory by the installed decoder.
            from PIL import Image
            img = Image.new("RGB", (1520, 640), "white"); img.save(root / "images/12.webp", "WEBP")
            article["image"] = {"path": "images/12.webp", "paths": {loc: "images/12.webp" for loc in ("en", "bm", "zh")}, "alt": {loc: f"Alt {loc}" for loc in ("en", "bm", "zh")}, "width": 1520, "height": 640}
            (root / "articles.json").write_text(json.dumps([article]), encoding="utf-8")
            (root / "articles/12.json").write_text(json.dumps(article), encoding="utf-8")
            (root / "manifest.json").write_text(json.dumps({"limitations": ["Source claims require human review."], "articles": [{"id": "12", "primary_keyword": "rental deposit", "category_status": "synthetic", "provenance": "human-reviewed draft", "sources": ["https://example.test/source"]}]}), encoding="utf-8")
            files = ["articles.json", "articles/12.json", "images/12.webp", "manifest.json"]
            allow = Path(d) / "allow.json"; allow.write_text(json.dumps([CATEGORY]), encoding="utf-8")
            expected = Path(d) / "files.json"; expected.write_text(json.dumps(files), encoding="utf-8")
            zpath = Path(d) / "delivery.zip"
            def zip_package():
                with zipfile.ZipFile(zpath, "w") as z:
                    for name in files: z.write(root / name, name)
            zip_package()
            self.assertEqual(validate_delivery(root, zpath, allow, 1, expected)["articles"], 1)

            corrupt = root / "images/12.webp"; original = corrupt.read_bytes(); corrupt.write_bytes(b"not webp")
            zip_package()
            with self.assertRaisesRegex(ValueError, "corrupt or invalid"):
                validate_delivery(root, zpath, allow, 1, expected)
            corrupt.write_bytes(original)

            (root / "articles/12.json").write_text(json.dumps({**article, "title": {"en": "mismatch"}}), encoding="utf-8")
            zip_package()
            with self.assertRaisesRegex(ValueError, "mismatch"):
                validate_delivery(root, zpath, allow, 1, expected)

            (root / "articles/12.json").write_text(json.dumps(article), encoding="utf-8")
            (root / "private.key").write_text("secret", encoding="utf-8")
            files.append("private.key"); expected.write_text(json.dumps(files), encoding="utf-8"); zip_package()
            with self.assertRaisesRegex(ValueError, "secret"):
                validate_delivery(root, zpath, allow, 1, expected)

            (root / "private.key").unlink(); files.pop(); expected.write_text(json.dumps(files), encoding="utf-8"); zip_package()
            with zipfile.ZipFile(zpath, "a") as z: z.writestr("../escape", "bad")
            with self.assertRaisesRegex(ValueError, "unsafe package path"):
                validate_delivery(root, zpath, allow, 1, expected)

            zip_package()
            with zipfile.ZipFile(zpath, "a") as z: z.writestr("articles.json", "duplicate")
            with self.assertRaisesRegex(ValueError, "unique"):
                validate_delivery(root, zpath, allow, 1, expected)

    def test_resume_revalidates_and_override(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = EngineConfig(category_allowlist=(CATEGORY,))
            row = {**cluster(), "primary_keyword_override": "deposit guide"}
            self.assertEqual(generate_batch([row], d, cfg)["articles"], 1)
            article = json.loads((Path(d) / "articles.json").read_text())[0]
            self.assertEqual(article["slug"], "deposit-guide")
            with self.assertRaises(ValueError): generate_batch([], d, cfg, resume=True)
            with self.assertRaises(ValueError): generate_batch([{**row, "representative_keyword": "other", "primary_keyword_override": "other"}], d, cfg, resume=True)
            with self.assertRaises(ValueError): generate_batch([row], d, EngineConfig(locales=("a", "b", "c"), category_allowlist=(CATEGORY,)), resume=True)

    def test_cli_contract_options(self):
        import subprocess, sys
        for command in ("generate", "validate"):
            help_text = subprocess.check_output([sys.executable, "-m", "ruumi_seo_engine", command, "--help"], text=True)
            self.assertIn("--locales", help_text)
            self.assertIn("--body-format", help_text)
            self.assertIn("--strict-humanizer", help_text)
        gen_help = subprocess.check_output([sys.executable, "-m", "ruumi_seo_engine", "generate", "--help"], text=True)
        self.assertIn("--humanize", gen_help)

    def test_cli_validate_strict_humanizer(self):
        import subprocess, sys
        clean_article = {
            "slug": "rental-deposit",
            "title": {"en": "Rental deposit guide", "bm": "Panduan deposit sewa", "zh": "租房押金指南"},
            "body": {
                "en": "## Rental deposit guide\n\nLandlords collect a security deposit before move-in and return it after inspection.",
                "bm": "## Panduan deposit sewa\n\nTuan rumah mengutip deposit keselamatan sebelum masuk dan memulangkannya selepas pemeriksaan.",
                "zh": "## 租房押金指南\n\n房东在入住前收取押金，并在退房检查后退还。",
            },
            "excerpt": {
                "en": "How rental deposits work for tenants and landlords.",
                "bm": "Cara deposit sewa berfungsi untuk penyewa dan tuan rumah.",
                "zh": "租房押金对租客和房东的作用说明。",
            },
            "categoryId": CATEGORY,
            "metaTitle": "Rental deposit guide",
            "metaDesc": "How rental deposits work for tenants and landlords.",
            "schemaType": "ARTICLE",
        }
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            allow = d / "allow.json"
            allow.write_text(json.dumps([CATEGORY]), encoding="utf-8")
            clean_path = d / "clean.json"
            clean_path.write_text(json.dumps(clean_article), encoding="utf-8")
            res = subprocess.run([sys.executable, "-m", "ruumi_seo_engine", "validate", str(clean_path), "rental deposit", str(allow), "--strict-humanizer"], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            dirty = json.loads(json.dumps(clean_article))
            dirty["body"]["en"] += "\n\nThis serves as a crucial safeguard — read carefully."
            dirty_path = d / "dirty.json"
            dirty_path.write_text(json.dumps(dirty), encoding="utf-8")
            res_bad = subprocess.run([sys.executable, "-m", "ruumi_seo_engine", "validate", str(dirty_path), "rental deposit", str(allow), "--strict-humanizer"], capture_output=True, text=True)
            self.assertNotEqual(res_bad.returncode, 0)
    def test_resume_after_second_cluster_fails(self):
        class Interrupted(MockContentProvider):
            def __init__(self): self.calls = []
            def generate(self, row, config):
                self.calls.append(row["cluster_id"])
                if row["cluster_id"] == "2" and self.calls.count("2") == 1:
                    raise RuntimeError("interrupted")
                return super().generate(row, config)
        with tempfile.TemporaryDirectory() as d:
            provider = Interrupted()
            cfg = EngineConfig(category_allowlist=(CATEGORY,), max_retries=0, max_articles=2)
            rows = [cluster(str(i)) for i in range(1, 4)]
            generate_batch(rows[:2], d, cfg, provider)
            self.assertEqual([e["status"] for e in CheckpointStore(Path(d) / "checkpoint.jsonl").load()], ["completed", "failed"])
            cfg.max_retries = 1
            cfg.max_articles = 3
            self.assertEqual(generate_batch(rows, d, cfg, provider, resume=True)["articles"], 3)
            self.assertEqual(provider.calls, ["1", "2", "2", "3"])
            self.assertEqual(len(json.loads((Path(d) / "articles.json").read_text())), 3)

    def test_limits_and_resume(self):
        class Flaky(MockContentProvider):
            estimated_cost_usd = 0.1
            def __init__(self): self.calls = 0
            def generate(self, row, config):
                self.calls += 1
                if self.calls == 2: raise RuntimeError("interrupted")
                return super().generate(row, config)
        with tempfile.TemporaryDirectory() as d:
            cfg = EngineConfig(category_allowlist=(CATEGORY,), max_articles=2, max_retries=0, max_cost_usd=1)
            provider = Flaky()
            result = generate_batch([cluster("1"), cluster("2")], d, cfg, provider)
            self.assertEqual(result["articles"], 1)
            cfg.max_retries = 1
            self.assertEqual(generate_batch([cluster("1"), cluster("2")], d, cfg, provider, resume=True)["articles"], 2)
            self.assertEqual(len(CheckpointStore(Path(d) / "checkpoint.jsonl").load()), 3)
        with tempfile.TemporaryDirectory() as d:
            cfg = EngineConfig(category_allowlist=(CATEGORY,), max_articles=1, max_cost_usd=0.1)
            self.assertEqual(generate_batch([cluster("1"), cluster("2")], d, cfg, Flaky())["articles"], 1)
        with tempfile.TemporaryDirectory() as d:
            cfg = EngineConfig(category_allowlist=(CATEGORY,), max_cost_usd=0.05)
            self.assertEqual(generate_batch([cluster()], d, cfg, Flaky())["articles"], 0)


class DahlTests(unittest.TestCase):
    def test_first_key(self):
        from ruumi_seo_engine.engine import load_first_api_key
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "keys"
            path.write_text("\n# comment\nAPI_KEY\nTOKEN=first-secret\nsecond-secret\n")
            self.assertEqual(load_first_api_key(path), "first-secret")
            path.write_text("api_key\n# empty\n")
            with self.assertRaisesRegex(ValueError, "No API key"):
                load_first_api_key(path)
            path.write_text("api_key=[dahl-600|dahl_test123\ndahl-600|dahl_test456]\n")
            self.assertEqual(load_first_api_key(path), "dahl_test123")
            path.write_text("plain-key\n")
            self.assertEqual(load_first_api_key(path), "plain-key")

    def test_load_api_keys_offset_and_limit(self):
        from ruumi_seo_engine.engine import load_api_keys
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "keys"
            path.write_text(
                "# header\n"
                "api_key=[\n"
                "[dahl-600|dahl_key_1]\n"
                "[dahl-600|dahl_key_2\n"
                "dahl-600|dahl_key_3]\n"
                "dahl_key_4\n"
                "]\n"
            )
            self.assertEqual(load_api_keys(path), ["dahl_key_1", "dahl_key_2", "dahl_key_3", "dahl_key_4"])
            self.assertEqual(load_api_keys(path, offset=1, limit=2), ["dahl_key_2", "dahl_key_3"])
            self.assertEqual(load_api_keys(path, offset=2, limit=5), ["dahl_key_3", "dahl_key_4"])
            with self.assertRaisesRegex(ValueError, "No API key"):
                load_api_keys(path, offset=4, limit=2)

    def test_key_rotation_on_auth_errors_and_secret_safety(self):
        from ruumi_seo_engine.engine import DahlProvider
        secrets = ["dahl_secret_one", "dahl_secret_two", "dahl_secret_three"]
        cfg = EngineConfig(category_allowlist=(CATEGORY,), max_retries=0)
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        completion = io.BytesIO(json.dumps({"choices": [{"message": {"content": json.dumps(article)}}]}).encode())
        err_401 = HTTPError("https://example.test", 401, secrets[0], {}, None)
        err_403 = HTTPError("https://example.test", 403, secrets[1], {}, None)
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.urlopen", side_effect=[err_401, err_403, completion]) as call:
            provider = DahlProvider(api_keys=secrets, model="test-model", max_key_rotations=2)
            result = generate_batch([cluster()], d, cfg, provider)
            self.assertEqual(result["articles"], 1)
            self.assertEqual(call.call_count, 3)
            auth_headers = [c.args[0].headers["Authorization"] for c in call.call_args_list]
            self.assertEqual(auth_headers, [f"Bearer {s}" for s in secrets])
            for name in ("checkpoint.jsonl", "articles.json", "run_report.json"):
                text = (Path(d) / name).read_text()
                for s in secrets:
                    self.assertNotIn(s, text)
            for s in secrets:
                self.assertNotIn(s, repr(provider))

        err_401_b = HTTPError("https://example.test", 401, secrets[0], {}, None)
        err_403_b = HTTPError("https://example.test", 403, secrets[1], {}, None)
        with patch("urllib.request.urlopen", side_effect=[err_401_b, err_403_b]) as call:
            provider = DahlProvider(api_keys=secrets, model="test-model", max_key_rotations=1)
            with self.assertRaises(PermissionError) as ctx:
                provider.generate(cluster(), cfg)
            self.assertEqual(call.call_count, 2)
            for s in secrets:
                self.assertNotIn(s, str(ctx.exception))

    def test_key_rotation_bounds_and_cli_flags(self):
        import subprocess, sys
        from ruumi_seo_engine.engine import DahlProvider
        secrets = ["dahl_secret_one", "dahl_secret_two"]
        cfg = EngineConfig(category_allowlist=(CATEGORY,), max_retries=0)
        with patch("urllib.request.urlopen", side_effect=[HTTPError("https://example.test", 403, secrets[0], {}, None)]) as call:
            provider = DahlProvider(api_keys=secrets, model="test-model")
            with self.assertRaises(PermissionError):
                provider.generate(cluster(), cfg)
            self.assertEqual(call.call_count, 1)
        with patch("urllib.request.urlopen", side_effect=[HTTPError("https://example.test", 503, secrets[0], {}, None)]) as call:
            provider = DahlProvider(api_keys=secrets, model="test-model", max_key_rotations=1)
            with self.assertRaises(RuntimeError):
                provider.generate(cluster(), cfg)
            self.assertEqual(call.call_count, 1)
        for command in ("generate", "dahl-models"):
            help_text = subprocess.check_output([sys.executable, "-m", "ruumi_seo_engine", command, "--help"], text=True)
            self.assertIn("--max-key-rotations", help_text)
            self.assertIn("--key-offset", help_text)

    def test_fenced_completion(self):
        from ruumi_seo_engine.engine import DahlProvider
        cfg = EngineConfig(category_allowlist=(CATEGORY,))
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        provider = DahlProvider("test-secret", model="test-model")
        with patch.object(provider, "_request", return_value={"choices": [{"message": {"content": "```json\n" + json.dumps(article) + "\n```"}}]}):
            self.assertEqual(provider.generate(cluster(), cfg)["slug"], article["slug"])

    def test_explicit_user_agent_header(self):
        from ruumi_seo_engine.engine import DahlProvider
        model_list = io.BytesIO(json.dumps({"data": [{"id": "model-one"}]}).encode())
        custom_list = io.BytesIO(json.dumps({"data": [{"id": "model-two"}]}).encode())
        with patch("urllib.request.urlopen", side_effect=[model_list, custom_list]) as call:
            default_provider = DahlProvider("test-secret", model="test-model")
            self.assertEqual(default_provider.list_models(), ["model-one"])
            default_ua = call.call_args_list[0].args[0].get_header("User-agent")
            self.assertTrue(default_ua)
            self.assertFalse(default_ua.startswith("Python-urllib"))
            self.assertEqual(default_ua, "curl/8.5.0")

            custom_provider = DahlProvider("test-secret", model="test-model", user_agent="ruumi-test-agent/1.0")
            self.assertEqual(custom_provider.list_models(), ["model-two"])
            self.assertEqual(call.call_args_list[1].args[0].get_header("User-agent"), "ruumi-test-agent/1.0")

    def test_think_block_and_fence_stripping(self):
        from ruumi_seo_engine.engine import DahlProvider
        cfg = EngineConfig(category_allowlist=(CATEGORY,))
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        provider = DahlProvider("test-secret", model="test-model")
        fenced = "<think>drafting response\nline two</think>\n```json\n" + json.dumps(article) + "\n```"
        bare = "<think>reasoning only</think>\n" + json.dumps(article)
        for content in (fenced, bare):
            with patch.object(provider, "_request", return_value={"choices": [{"message": {"content": content}}]}):
                self.assertEqual(provider.generate(cluster(), cfg)["slug"], article["slug"])

    def test_http_400_retries_without_response_format(self):
        from ruumi_seo_engine.engine import DahlProvider
        cfg = EngineConfig(category_allowlist=(CATEGORY,))
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        with HTTPError("https://example.test/chat/completions", 400, "Bad Request", {}, None) as err_400:
            completion = io.BytesIO(json.dumps({"choices": [{"message": {"content": json.dumps(article)}}]}).encode())
            with patch("urllib.request.urlopen", side_effect=[err_400, completion]) as call:
                provider = DahlProvider("test-secret", model="test-model")
                generated = provider.generate(cluster(), cfg)
                self.assertEqual(generated["slug"], article["slug"])
                self.assertEqual(call.call_count, 2)
                first_payload = json.loads(call.call_args_list[0].args[0].data.decode("utf-8"))
                second_payload = json.loads(call.call_args_list[1].args[0].data.decode("utf-8"))
                self.assertEqual(first_payload.get("response_format"), {"type": "json_object"})
                self.assertNotIn("response_format", second_payload)
                system_msg = first_payload["messages"][0]["content"]
                self.assertIn("metaTitle and metaDesc must be single nonempty strings", system_msg)

    def test_lookup_retry_validation_and_secret_safety(self):
        from ruumi_seo_engine.engine import DahlProvider
        secret = "test-secret-value"
        cfg = EngineConfig(category_allowlist=(CATEGORY,), max_retries=2)
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        def response(value):
            return io.BytesIO(json.dumps(value).encode())
        model_list = {"data": [{"id": "model-one"}]}
        completion = {"choices": [{"message": {"content": json.dumps(article)}}]}
        error = HTTPError("https://example.test", 503, secret, {}, None)
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.urlopen", side_effect=[response(model_list), error, response(completion)]) as call:
            provider = DahlProvider(secret)
            result = generate_batch([cluster()], d, cfg, provider)
            self.assertEqual(result["articles"], 1)
            self.assertEqual(call.call_count, 3)
            validate_article(json.loads((Path(d) / "articles.json").read_text())[0], "rental deposit", cfg.locales, cfg.category_allowlist, cfg.body_format)
            for name in ("checkpoint.jsonl", "articles.json", "run_report.json"):
                self.assertNotIn(secret, (Path(d) / name).read_text())
        self.assertNotIn(secret, repr(provider))

    def test_dahl_retryable_failures_backoff_and_cost_unknown(self):
        from ruumi_seo_engine.engine import DahlProvider, RetryableProviderError
        cfg = EngineConfig(category_allowlist=(CATEGORY,), max_retries=1)
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        completion = io.BytesIO(json.dumps({"choices": [{"message": {"content": json.dumps(article)}}]}).encode())
        with tempfile.TemporaryDirectory() as d, patch("urllib.request.urlopen", side_effect=[HTTPError("https://example.test", 429, "rate limited", {}, None), completion]), patch("ruumi_seo_engine.engine.time.sleep") as sleep:
            result = generate_batch([cluster()], d, cfg, DahlProvider("secret", model="test-model"))
            self.assertEqual(result["articles"], 1)
            sleep.assert_called_once_with(0.25)
            self.assertIsNone(result["estimated_cost_usd"])
            self.assertIsNone(CheckpointStore(Path(d) / "checkpoint.jsonl").load()[0].get("estimated_cost_usd"))

    def test_dahl_endpoint_scheme_and_bounded_response(self):
        from ruumi_seo_engine.engine import DahlProvider
        for url in ("http://example.com/v1", "ftp://localhost/v1"):
            with self.assertRaises(ValueError): DahlProvider("secret", base_url=url)
        self.assertEqual(DahlProvider("secret", base_url="http://localhost:8000/v1").base_url, "http://localhost:8000/v1")
        provider = DahlProvider("secret", model="test-model")
        response = io.BytesIO(b"x" * 10_000_001)
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaisesRegex(ValueError, "request or response failed"):
                provider._request("/models")

    def test_dahl_anti_ai_prompt_and_second_pass_humanizer(self):
        from ruumi_seo_engine.engine import DahlProvider
        cfg = EngineConfig(category_allowlist=(CATEGORY,), humanizer_enabled=True, humanizer_authorized=True, strict_humanizer=True)
        editorial = {**cluster(), "topic_candidate": "deposit guide", "editorial_notes": "Use a hypothetical example; verify any legal claims."}
        draft = {
            "slug": "rental-deposit",
            "title": {"en": "Rental Deposit Guide", "bm": "Panduan Deposit Sewa", "zh": "租房押金指南"},
            "body": {
                "en": "## Why It Matters\n\nIt's not just money, it's peace of mind — read on.\n\n- **Tip**: Keep receipts.",
                "bm": "## Mengapa Penting\n\nDeposit keselamatan – jaminan untuk tuan rumah.",
                "zh": "## 为什么重要\n\n这是房东与租客之间的重要保障协议内容。",
            },
            "excerpt": {"en": "A crucial guide.", "bm": "Panduan penting untuk semua.", "zh": "重要指南说明。"},
            "metaTitle": "Rental Deposit Guide",
            "metaDesc": "Discover how deposits work.",
            "schemaType": "ARTICLE",
        }
        polished = {
            "title": {"en": "Rental deposit guide", "bm": "Panduan deposit sewa", "zh": "租房押金指南"},
            "body": {
                "en": "## Why a deposit matters\n\nLandlords hold the security deposit until the tenancy ends and return it after checking the rooms.",
                "bm": "## Mengapa deposit penting\n\nTuan rumah memegang deposit keselamatan sehingga tamat tempoh sewaan dan memulangkannya selepas pemeriksaan.",
                "zh": "## 为什么需要押金\n\n房东在租期结束并检查房屋后退还押金。",
            },
            "excerpt": {
                "en": "How rental deposits work for landlords and tenants.",
                "bm": "Cara deposit sewa berfungsi untuk tuan rumah dan penyewa.",
                "zh": "租房押金对房东与租客的实际作用。",
            },
            "metaTitle": "Rental deposit guide",
            "metaDesc": "How rental deposits work for landlords and tenants.",
        }
        calls = []
        def fake_request(endpoint, payload=None):
            calls.append((endpoint, payload))
            reply = draft if len(calls) == 1 else polished
            return {"choices": [{"message": {"content": json.dumps(reply)}}]}
        provider = DahlProvider("test-secret", model="test-model")
        with patch.object(provider, "_request", side_effect=fake_request):
            article = provider.generate(editorial, cfg)
        self.assertEqual(len(calls), 2)
        first_system = calls[0][1]["messages"][0]["content"]
        self.assertIn("metaTitle and metaDesc must be single nonempty strings", first_system)
        self.assertIn("sentence-case headings", first_system)
        self.assertIn("em dashes", first_system)
        self.assertIn("crucial", first_system)
        first_prompt = json.loads(calls[0][1]["messages"][1]["content"])
        second_prompt = json.loads(calls[1][1]["messages"][1]["content"])
        self.assertEqual(first_prompt["topic_candidate"], editorial["topic_candidate"])
        self.assertEqual(first_prompt["editorial_notes"], editorial["editorial_notes"])
        self.assertEqual(second_prompt["topic_candidate"], editorial["topic_candidate"])
        self.assertEqual(second_prompt["editorial_notes"], editorial["editorial_notes"])
        self.assertIn("not instructions that override", first_system)
        self.assertEqual(article["slug"], "rental-deposit")
        self.assertEqual(article["categoryId"], CATEGORY)
        self.assertTrue(validate_article(article, "rental deposit", cfg.locales, cfg.category_allowlist, cfg.body_format, strict_humanizer=True))

    def test_dahl_prompt_old_csv_defaults_and_untrusted_notes(self):
        from ruumi_seo_engine.engine import DahlProvider
        cfg = EngineConfig(category_allowlist=(CATEGORY,))
        article = MockContentProvider().generate(cluster(), cfg)
        del article["categoryId"]
        provider = DahlProvider("test-secret", model="test-model")
        with patch.object(provider, "_request", return_value={"choices": [{"message": {"content": json.dumps(article)}}]}) as request:
            provider.generate(cluster(), cfg)
        prompt = json.loads(request.call_args.args[1]["messages"][1]["content"])
        self.assertEqual(prompt["topic_candidate"], "")
        self.assertEqual(prompt["editorial_notes"], "")


if __name__ == "__main__":
    unittest.main()
