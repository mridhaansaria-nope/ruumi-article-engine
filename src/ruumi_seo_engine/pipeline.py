import csv
import hashlib
import json
import re
import uuid
import sqlite3
import tempfile
from pathlib import Path

NORMAL = ["keyword_id", "normalized_keyword", "original_forms_json", "languages_json", "personas_json", "features_json", "engines_json", "source_lines_json", "provenance_json", "review_flags_json"]
CLUSTER = ["cluster_id", "topic_candidate", "intent_candidate", "audience_candidate", "locations_explicit_json", "source_locations_json", "property_type_candidate", "modifier_candidate", "content_action_candidate", "classification_flags_json"]
REVIEW = ["cluster_id", "language_source", "audience_candidate", "topic_candidate", "intent_candidate", "locations", "property_type", "modifier", "keyword_count", "representative_keyword", "representative_rule", "content_action_candidate", "review_status"]


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def array(value):
    result = json.loads(value or "[]")
    if not isinstance(result, list):
        raise ValueError("metadata must be JSON arrays")
    return result


def merge(target, values):
    for value in values:
        if value not in target:
            target.append(value)


def ingest_keywords(input_csv, output_csv):
    with tempfile.TemporaryDirectory() as tmp, sqlite3.connect(str(Path(tmp) / "index.sqlite")) as db:
        db.execute("CREATE TABLE keywords (keyword TEXT PRIMARY KEY, metadata TEXT NOT NULL)")
        for line, row in enumerate(read_csv(input_csv), 2):
            original = (row.get("normalized_keyword") or row.get("keyword") or row.get("Keyword") or next(iter(row.values()), "")).strip()
            keyword = " ".join(original.casefold().split())
            if not keyword:
                continue
            previous = db.execute("SELECT metadata FROM keywords WHERE keyword = ?", (keyword,)).fetchone()
            entry = json.loads(previous[0]) if previous else {field: [] for field in NORMAL[2:]}
            provenance = array(row.get("provenance_json"))
            merge(entry["original_forms_json"], array(row.get("original_forms_json")) or [original])
            merge(entry["provenance_json"], provenance)
            merge(entry["source_lines_json"], [line])
            for field, key in (("languages_json", "language"), ("personas_json", "persona"), ("features_json", "feature"), ("engines_json", "engine")):
                merge(entry[field], [p[key] for p in provenance if isinstance(p, dict) and p.get(key)])
                if row.get(key):
                    merge(entry[field], [row[key]])
            db.execute("INSERT OR REPLACE INTO keywords VALUES (?, ?)", (keyword, json.dumps(entry, ensure_ascii=False)))
        def rows():
            for keyword, metadata in db.execute("SELECT keyword, metadata FROM keywords ORDER BY rowid"):
                entry = json.loads(metadata)
                yield {"keyword_id": digest(keyword), "normalized_keyword": keyword, **{k: json.dumps(v, ensure_ascii=False) for k, v in entry.items()}}
        write_csv(output_csv, NORMAL, rows())


def cluster_keywords(normalized_csv, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    groups = {}
    count = 0
    with open(out / "keywords.clustered.csv", "w", encoding="utf-8", newline="") as cf, open(out / "landing_listing_bucket.csv", "w", encoding="utf-8", newline="") as bf:
        writers = [csv.DictWriter(f, fieldnames=NORMAL + CLUSTER) for f in (cf, bf)]
        for writer in writers:
            writer.writeheader()
        for row in read_csv(normalized_csv):
            count += 1
            keyword = row["normalized_keyword"]
            # shortcut: lexical grouping is approximate; replace with reviewed semantic clustering when available.
            info = bool(re.search(r"\b(how|what|why|guide|tips|deposit|agreement|cara|panduan|scam)\b", keyword))
            transaction = bool(re.search(r"\b(for rent|rental listings?)\b", keyword)) or bool(re.search(r"\b(?:rumah|bilik|apartmen|apartment|kondo)\s+sewa\b", keyword) and not re.search(r"\b(cara|panduan|tips|agreement|scam)\b", keyword) and not re.search(r"\bdeposit\s+sewa\b", keyword))
            info = info and not transaction
            intent = "informational" if info else "transactional_search" if transaction else "unknown"
            action = "review_landing_page_or_listing" if transaction else "review_article_candidate" if info else "manual_review"
            words = re.findall(r"\w+", keyword)
            patterns = [("listing_onboarding", r"\b(advertis\w*|post\w*|list(?:ing)? (?:a |your )?(?:property|rental|room)|onboard\w*)\b"), ("tenancy_agreement", r"\b(agreement|tenancy contract|perjanjian)\b"), ("rental_deposit", r"\bdeposit\b"), ("rental_safety", r"\b(scam\w*|fraud\w*|safety|safe|penipuan)\b"), ("identity_screening", r"\b(screen\w*|identity|verification|verify|background check)\b"), ("rental_tax", r"\b(tax|taxes|cukai)\b"), ("platform_comparison", r"\b(compare|comparison|versus|vs|alternative\w*)\b"), ("brand_research", r"\b(ruumi|rentverse)\b"), ("rental_guidance", r"\b(guide|guidance|tips|how|what|why|cara|panduan)\b"), ("rental_search", r"\b(rent|rental|sewa|listing\w*)\b")]
            topic = next((name for name, pattern in patterns if re.search(pattern, keyword)), "unclassified")
            # shortcut: known place names and prepositions miss some locations; upgrade to reviewed geographic entity extraction.
            places = re.findall(r"\b(?:kota damansara|mont kiara|kuala lumpur|petaling jaya|shah alam|johor bahru|subang jaya|cyberjaya|putrajaya|puchong|cheras|bangsar|ampang|damansara|penang|selangor|malaysia|kl)\b", keyword)
            locations = sorted(set("kuala lumpur" if p == "kl" else p for p in places))
            property_type = next((w for w in words if w in {"apartment", "apartmen", "room", "bilik", "rumah", "house", "condo", "kondo"}), "unspecified")
            modifier = ", ".join(m for m in ("without deposit", "no deposit", "zero deposit", "cheap", "monthly") if m in keyword) or "general"
            audience = ", ".join(array(row.get("personas_json"))) or "unknown"
            group = (topic, intent, audience, tuple(locations), property_type, modifier)
            cid = digest(json.dumps(group, ensure_ascii=False))[:16]
            extra = dict(cluster_id=cid, topic_candidate=topic, intent_candidate=intent, audience_candidate=", ".join(array(row.get("personas_json"))) or "unknown", locations_explicit_json=json.dumps(locations, ensure_ascii=False), source_locations_json="[]", property_type_candidate=property_type, modifier_candidate=modifier, content_action_candidate=action, classification_flags_json='["heuristic_cluster_requires_review"]')
            writers[0].writerow({**row, **extra})
            if transaction:
                writers[1].writerow({**row, **extra})
            g = groups.setdefault(cid, dict(cluster_id=cid, language_source=", ".join(array(row.get("languages_json"))), audience_candidate=extra["audience_candidate"], topic_candidate=topic, intent_candidate=intent, locations=", ".join(locations) or "not_explicit", property_type=property_type, modifier=modifier, keyword_count=0, representative_keyword=keyword, representative_rule="shortest keyword; not SEO priority", content_action_candidate=action, review_status="needs_review"))
            g["keyword_count"] += 1
            if len(keyword) < len(g["representative_keyword"]):
                g["representative_keyword"] = keyword
    write_csv(out / "clusters.review.csv", REVIEW, groups.values())
    (out / "summary.json").write_text(json.dumps({"keyword_count": count, "candidate_clusters": len(groups), "method": "Deterministic lexical heuristics, not semantic or SERP clustering", "limitations": ["All groups require human review", "Clusters are not approved article counts", "Transactional searches need listing or landing review", "No search volume, category UUIDs, or verified facts inferred"]}, indent=2), encoding="utf-8")


def valid_category(value, allowlist):
    try:
        parsed = uuid.UUID(value)
        return parsed.variant == uuid.RFC_4122 and value in allowlist
    except (ValueError, TypeError, AttributeError):
        return False


def filter_approved_clusters(rows, allowlist):
    for row in rows:
        reviewer = row.get("reviewed_by")
        if row.get("review_status") != "approved" or not isinstance(reviewer, str) or not reviewer.strip() or reviewer.strip().casefold() in {"none", "null"} or not valid_category(row.get("categoryId"), allowlist):
            continue
        if row.get("intent_candidate") == "transactional_search" or row.get("content_action_candidate") == "review_landing_page_or_listing":
            continue
        yield row


def review_clusters(review_csv, decisions_path, allowlist_path, out_csv):
    allowlist = json.loads(Path(allowlist_path).read_text(encoding="utf-8"))
    decisions = json.loads(Path(decisions_path).read_text(encoding="utf-8"))
    if isinstance(decisions, list):
        decisions = {r["cluster_id"]: r for r in decisions}
    rows = []
    for row in read_csv(review_csv):
        decision = decisions.get(row["cluster_id"], {})
        existing = row.get("reviewed_by", "").strip()
        if existing and "reviewed_by" in decision and decision["reviewed_by"] != existing:
            raise ValueError("cannot overwrite existing reviewer")
        row.update({k: v for k, v in decision.items() if k in {"review_status", "reviewed_by", "primary_keyword_override", "editorial_notes"}})
        if "category_id" in decision:
            row["categoryId"] = decision["category_id"]
        rows.append(row)
    approved = list(filter_approved_clusters(rows, allowlist))
    write_csv(out_csv, REVIEW + ["categoryId", "reviewed_by", "primary_keyword_override", "editorial_notes"], approved)
    return approved
