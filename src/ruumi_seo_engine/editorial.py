"""Editorial contracts, formulas, evidence ledger, rubric, and release gates for H-1054."""

from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import re
import unicodedata
from urllib.parse import urlsplit

from .engine import check_anti_ai_tells, validate_article

LOCALE_LABELS = {
    "en": "EN",
    "bm": "BM Malaysia",
    "zh": "ZH-MY Simplified",
}

DEFAULT_LOCALES = ("en", "bm", "zh")

FORMULAS = {
    "AIDA": {
        "name": "AIDA",
        "sequence": ("Attention", "Interest", "Desire", "Action"),
        "when_to_use": "Introduction with a relevant follow-up action",
        "prerequisites": (),
    },
    "PAS": {
        "name": "PAS",
        "sequence": ("Problem", "Agitate", "Solution"),
        "when_to_use": "Clear problem, proportionate impact without shaming, practical solution",
        "prerequisites": (),
    },
    "FAB": {
        "name": "FAB",
        "sequence": ("Features", "Advantages", "Benefits"),
        "when_to_use": "Feature explanation with verifiable function and benefit",
        "prerequisites": ("verifiable_features",),
    },
    "BAB": {
        "name": "BAB",
        "sequence": ("Before", "After", "Bridge"),
        "when_to_use": "Guide showing current state, realistic outcome, and bridging steps",
        "prerequisites": (),
    },
    "PASTOR": {
        "name": "PASTOR",
        "sequence": ("Problem", "Amplify", "Solution", "Testimony", "Offer", "Response"),
        "when_to_use": "Long persuasive article or sales page with verified social proof and a clear offer",
        "prerequisites": ("verified_testimony", "clear_offer"),
    },
    "ABT": {
        "name": "ABT",
        "sequence": ("And", "But", "Therefore"),
        "when_to_use": "Guide with one turning point: build context, explain the obstacle, derive the next step",
        "prerequisites": (),
    },
}

DIMENSION_WEIGHTS = {
    "intent": Decimal("0.20"),
    "evidence": Decimal("0.25"),
    "original_value": Decimal("0.15"),
    "readability": Decimal("0.15"),
    "seo_geo_aeo": Decimal("0.15"),
    "multilingual": Decimal("0.10"),
}

CORE_DIMENSIONS = ("intent", "evidence", "original_value", "readability", "seo_geo_aeo")

CALIBRATION_MIN_WEIGHTED_SCORE = Decimal("3.5")
CALIBRATION_MIN_CORE_SCORE = 3
CALIBRATION_MIN_EVIDENCE_SCORE = 4
CALIBRATION_MIN_MULTILINGUAL_SCORE = 3

RELEASE_VOTE_QUORUM = 2
RELEASE_VOTE_EXPECTED_REVIEWERS = 3
FORBIDDEN_RELEASE_CONTEXT_POLICY_KEYS = frozenset({
    "quorum",
    "expected_reviewers",
    "policy",
    "vote_policy",
    "release_ready",
    "auto_publish",
    "auto_publish_enabled",
})
_INVALID_REVIEWER_NAMES = frozenset({
    "",
    "none",
    "null",
    "n/a",
    "na",
    "unknown",
    "anonymous",
    "anon",
    "reviewer",
})

_INVALID_LEDGER_REVIEWER_NAMES = _INVALID_REVIEWER_NAMES | frozenset({
    "tbd",
    "todo",
    "fixme",
    "placeholder",
    "pending",
    "pending review",
    "unassigned",
    "coming soon",
    "xxx",
})

HARD_STOP_DEFS = {
    "HS01": "Material legal, tax, fee, financial, health, or safety claim is not verified against an official primary source as of its effective date.",
    "HS02": "Overstated or absolute claim without sufficient supporting evidence.",
    "HS03": "Facts, numbers, steps, tables, or disclaimers differ across locales.",
    "HS04": "Required locale is missing, placeholders are unfilled, replacement characters appear, or internal comments/code leaked.",
    "HS05": "Plagiarism, unattributed copying, or unclear original value.",
    "HS06": "Fabricated source, quote, data, testimony, or image; broken link or homepage-only URL for a specific claim.",
    "HS07": "AI-generated content has not passed manual fact-checking (including title, meta description, structured data, and alt text).",
    "HS08": "Claim of validation based solely on engine validate/validate-delivery checks.",
    "HS09": "Personalized legal or financial advice without disclaimer and scope boundaries, or unsafe guidance.",
    "HS10": "Trading accuracy for SEO, keyword stuffing, or AI-only pages unsupported by Google guidance.",
}

# Release-only hard stops (do not block editorial calibration pass, DO block release_ready).
RELEASE_ONLY_HARD_STOPS = frozenset({"HS07", "HS08"})

RUUMI_LINK_REGISTRY = {
    "https://ruumi.com.my/user-guide": {
        "label": "Ruumi User Guide",
        "section": "Rental Agreement (Signing the Agreement / Signed and Downloading)",
        "verified_in_baseline": True,
        "notes": "Verified via Orca Browser in H-1054 baseline; used on step 7 across EN/BM/ZH-MY.",
    },
    "https://ruumi.com.my/property": {
        "label": "Ruumi Property Search",
        "section": "Find Rentals in Malaysia",
        "verified_in_baseline": True,
        "notes": "Verified via Orca Browser in H-1054 baseline; localized CTA target.",
    },
    "https://ruumi.com.my/faq": {
        "label": "Ruumi FAQ",
        "section": "General starting reference",
        "verified_in_baseline": False,
        "notes": "Listed in docs/WORKFLOW.md as a starting source; specific claims require manual check.",
    },
    "https://ruumi.com.my/price-estimate": {
        "label": "Ruumi Price Estimate",
        "section": "General starting reference",
        "verified_in_baseline": False,
        "notes": "Listed in docs/WORKFLOW.md as a starting source; specific claims require manual check.",
    },
}

VALID_CLAIM_CATEGORIES = frozenset({
    "legal_regulatory",
    "contractual_negotiable",
    "operational_advice",
    "product_guide",
    "hypothetical_example",
})

REGULATED_CLAIM_CATEGORIES = frozenset({"legal_regulatory"})

VALID_VERIFICATION_STATUSES = frozenset({"verified", "unverified", "hypothetical", "hedged"})

ARTICLE_ARTIFACT_TYPES = frozenset({
    "guide",
    "pillar_page",
    "faq",
    "listicle",
    "checklist",
    "comparison",
})

NON_ARTICLE_ARTIFACT_TYPES = frozenset({
    "landing_page",
    "product_page",
    "listing_description",
    "email",
    "social_caption",
    "short_video_script",
    "calculator",
    "dataset",
    "distribution_asset",
    "redirect_proposal",
})

METADATA_ONLY_ARTIFACT_TYPES = frozenset({
    "metadata",
    "structured_data",
    "alt_text",
    "faq_snippet",
})

_URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
_NUMBER_RE = re.compile(
    r"(?i)(?:(?<![A-Za-z])rm\s*\d+(?:[.,]\d+)*|"
    r"(?<!\d)\d+(?:[.,]\d+)*%|"
    r"(?<!\d)\d+(?:[.,]\d+)*(?!\d))"
)
_STEP_LINE_RE = re.compile(r"(?m)^\s*\d+\.\s+")
_INTERNAL_LEAK_RE = re.compile(
    r"(?i)(?:the engine draft was wrong|draf enjin.*salah|<!--\s*internal|TODO:|FIXME:|\[INSERT\b|\[TBD\b)"
)
_PLACEHOLDER_INLINE_RE = re.compile(r"(?i)\b(?:TBD|TODO|FIXME|LOREM IPSUM)\b|\[\s*(?:placeholder|link|url|source)\s*\]")
_MOCK_STUB_RE = re.compile(r"\[UNVERIFIED\]\s*(?:Draft requires factual review|Draf memerlukan semakan fakta|草稿需要事实核查)", re.IGNORECASE)

_OVERSTATED_PATTERNS = (
    ("en", re.compile(r"(?i)\b(?:the\s+only\s+(?:way|checklist|guide)|only\s+a\s+lawyer\s+can|guaranteed\s+(?:to|legal|approval|return)|legally\s+void\s+without\s+exception|not\s+legally\s+binding\s+unless\s+stamped)\b")),
    ("bm", re.compile(r"(?i)\b(?:satu-satunya\s+(?:senarai\s+semak|cara|panduan)|dijamin\s+sah|pasti\s+sah|hanya\s+sah\s+selepas\s+dicop|belum\s+dianggap\s+sah\b[^.]*\bselagi\s+tak\s+ada\s+cop|tidak\s+sah\s+sama\s+sekali)\b")),
    ("zh", re.compile(r"(?:唯一的(?:清单|方法|指南)|保证合法|一定有效|只有[^。！？\n]{0,12}才有效|未经盖章绝对无效)")),
)

_DISCLAIMER_PATTERNS = {
    "en": re.compile(r"(?i)(?:not\s+(?:constitute\s+)?legal\s+advice|general\s+guidance\s+and\s+does\s+not\s+constitute\s+legal\s+advice)"),
    "bm": re.compile(r"(?i)(?:bukan\s+nasihat\s+(?:undang-undang|hukum))"),
    "zh": re.compile(r"(?:不构成法律(?:意见|建议)|并非法律(?:意见|建议))"),
}

_ZH_CODE_SWITCH_TERMS = (
    "property agent",
    "tenancy agreement",
    "security deposit",
    "earnest deposit",
    "fully-furnished",
)

_BM_INFORMAL_RE = re.compile(r"(?i)(?<![A-Za-z])(?:ni|tu|dah|tak)(?![A-Za-z])")


def _normalize_host(value):
    if not isinstance(value, str):
        return ""
    raw = value.strip().lower()
    if not raw:
        return ""
    if "://" in raw:
        host = urlsplit(raw).hostname or ""
    else:
        host = urlsplit(f"https://{raw}").hostname or ""
    return host.rstrip(".")


def _is_homepage_url(url):
    parsed = urlsplit(url)
    path = (parsed.path or "").strip("/")
    return not path and not parsed.query and not parsed.fragment


def _extract_urls(text):
    if not isinstance(text, str):
        return []
    return [m.rstrip(".,;:!?") for m in _URL_RE.findall(text)]


def _extract_numbers(text):
    if not isinstance(text, str):
        return []
    cleaned = re.sub(r"https?://\S+", " ", text)
    cleaned = re.sub(r"(?m)^\s*\d+\.\s+", " ", cleaned)
    values = []
    for raw in _NUMBER_RE.findall(cleaned):
        norm = re.sub(r"\s+", "", raw.lower()).replace(",", "")
        values.append(norm)
    return values


def _add_hard_stop(bucket, code, detail, *, locale=None):
    entry = {"code": code, "description": HARD_STOP_DEFS[code], "detail": detail}
    if locale:
        entry["locale"] = locale
    bucket.append(entry)


def classify_rubric_applicability(artifact_type, *, risk_level="low"):
    """Apply baseline §9 boundaries between full articles and non-article artifacts."""
    kind = (artifact_type or "guide").strip().lower()
    if (risk_level or "low").strip().lower() in {"high", "transactional", "legal_advice"}:
        return {
            "artifact_type": kind,
            "mode": "escalate",
            "full_article_rubric": False,
            "applicable_controls": ["evidence", "accessibility", "multilingual_parity", "hard_stops", "strategy_owner_escalation"],
            "note": "High-risk or transactional material must be escalated to the relevant strategy owner.",
        }
    if kind in ARTICLE_ARTIFACT_TYPES:
        return {
            "artifact_type": kind,
            "mode": "full_article",
            "full_article_rubric": True,
            "applicable_controls": list(DIMENSION_WEIGHTS),
            "note": "Full article rubric applies with minor format adjustments.",
        }
    if kind in METADATA_ONLY_ARTIFACT_TYPES:
        return {
            "artifact_type": kind,
            "mode": "metadata_only",
            "full_article_rubric": False,
            "applicable_controls": ["evidence", "multilingual_parity", "hard_stops"],
            "note": "Only evidence accuracy/consistency, language parity, and hard stops apply.",
        }
    return {
        "artifact_type": kind,
        "mode": "partial_non_article",
        "full_article_rubric": False,
        "applicable_controls": ["evidence", "accessibility", "multilingual_parity", "hard_stops"],
        "note": "Non-article artifacts are not scored with the full article rubric; intent, structure, and original value require a separate rubric.",
    }


def _intent_default_formula(intent_spec):
    intent_type = (intent_spec.get("intent_type") or "").strip().lower()
    text = " ".join(str(intent_spec.get(k) or "") for k in ("reader_intent", "topic", "format", "goal")).lower()
    if intent_type in {"persuasive", "sales_page", "conversion"} or "sales page" in text:
        return "PASTOR", "long persuasive/sales-page intent requires problem-to-testimony-and-offer flow"
    if intent_type in {"feature_explainer", "product_feature"} or "feature" in text or "fitur" in text:
        return "FAB", "feature explanation with verifiable function and benefit"
    if intent_type in {"transformation", "before_after", "how_to_bridge"} or "before and after" in text or "before/after" in text:
        return "BAB", "shows current state, realistic outcome, and bridging steps"
    if intent_type in {"turning_point", "myth_bust", "contrast", "decision_shift"}:
        return "ABT", "single turning point from context and obstacle to next step"
    if intent_type in {"problem_solution", "checklist", "troubleshooting", "risk_prevention"} or any(
        w in text for w in ("checklist", "senarai semak", "检查清单", "before you sign", "before signing", "sebelum tandatangan", "risk", "risiko")
    ):
        return "PAS", "clear problem with proportionate impact and practical checklist solution"
    if intent_type in {"awareness", "introduction", "discovery"}:
        return "AIDA", "topic introduction with a relevant follow-up action"
    return "PAS", "safe default for practical problem-solution guides with clear actions"


def _formula_missing_prerequisites(formula_key, intent_spec):
    missing = []
    for prereq in FORMULAS[formula_key]["prerequisites"]:
        if prereq == "verified_testimony":
            if not intent_spec.get("has_verified_testimony"):
                missing.append(prereq)
        elif prereq == "clear_offer":
            if not intent_spec.get("has_clear_offer"):
                missing.append(prereq)
        elif prereq == "verifiable_features":
            if not intent_spec.get("has_verifiable_features", True):
                missing.append(prereq)
    return missing


def select_formula(intent_spec):
    """Select exactly one primary copywriting formula matching intent and prerequisites."""
    requested = intent_spec.get("preferred_formula")
    if requested is not None:
        key = str(requested).strip().upper()
        if key not in FORMULAS:
            raise ValueError(f"Unknown formula '{requested}'; allowed: {', '.join(FORMULAS)}")
        reason = intent_spec.get("formula_reason") or f"explicitly selected for intent: {FORMULAS[key]['when_to_use']}"
    else:
        key, reason = _intent_default_formula(intent_spec)

    missing = _formula_missing_prerequisites(key, intent_spec)
    fallback_reason = None
    selected = key
    if missing:
        fallback_order = ("PAS", "BAB", "AIDA", "ABT")
        selected = next(candidate for candidate in fallback_order if not _formula_missing_prerequisites(candidate, intent_spec))
        fallback_reason = (
            f"Prerequisites for {key} are not met ({', '.join(missing)}); "
            f"falling back to {selected} whose prerequisites are satisfied."
        )
        reason = f"{reason} (fallback from {key} to {selected})"

    spec = FORMULAS[selected]
    return {
        "requested_formula": key,
        "selected_formula": selected,
        "sequence": list(spec["sequence"]),
        "when_to_use": spec["when_to_use"],
        "selection_reason": reason,
        "missing_prerequisites": missing,
        "fallback_applied": selected != key,
        "fallback_reason": fallback_reason,
    }


def filter_competitor_urls(urls, competitor_domains=()):
    """Exclude competitor domains (including subdomains) while keeping raw audit trail."""
    domains = sorted({d for d in (_normalize_host(item) for item in competitor_domains) if d})
    allowed, excluded, raw_audit = [], [], []
    for url in urls:
        host = _normalize_host(url)
        matched = next((d for d in domains if host == d or host.endswith("." + d)), None)
        entry = {"url": url, "host": host, "competitor_domain": matched, "excluded": matched is not None}
        raw_audit.append(entry)
        if matched is not None:
            excluded.append(url)
        else:
            allowed.append(url)
    return {
        "competitor_domains_checked": domains,
        "allowed": allowed,
        "excluded": excluded,
        "raw_audit": raw_audit,
    }


def validate_evidence_ledger(entries, *, competitor_domains=(), require_reviewer=False):
    """Validate structured evidence ledger entries and return issues + hard stops."""
    issues = []
    hard_stops = []
    unverified_material = []
    missing_reviewers = []
    raw_urls = []

    if not isinstance(entries, (list, tuple)):
        raise ValueError("evidence_ledger must be a list or tuple")

    for idx, entry in enumerate(entries, 1):
        if not isinstance(entry, dict):
            issues.append(f"entry[{idx}]: must be an object")
            _add_hard_stop(hard_stops, "HS06", f"Evidence entry #{idx} is not a structured object.")
            continue
        cid = entry.get("claim_id") or f"claim-{idx}"
        claim = str(entry.get("claim") or "").strip()
        category = str(entry.get("category") or "").strip()
        status = str(entry.get("verification_status") or "unverified").strip().lower()
        source_url = str(entry.get("source_url") or "").strip()
        accessed_at = str(entry.get("accessed_at") or "").strip()
        effective_date = str(entry.get("effective_date") or "").strip()
        jurisdiction = str(entry.get("jurisdiction") or "").strip()
        reviewer = str(entry.get("reviewer") or "").strip()
        material = bool(entry.get("material", category in REGULATED_CLAIM_CATEGORIES))
        specific_claim = bool(entry.get("specific_claim", material))

        if not claim:
            issues.append(f"{cid}: empty claim text")
            continue
        if category not in VALID_CLAIM_CATEGORIES:
            issues.append(f"{cid}: invalid category '{category}'")
        if status not in VALID_VERIFICATION_STATUSES:
            issues.append(f"{cid}: invalid verification_status '{status}'")

        if source_url:
            raw_urls.append(source_url)
            parsed = urlsplit(source_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                issues.append(f"{cid}: invalid source_url '{source_url}'")
                _add_hard_stop(hard_stops, "HS06", f"{cid}: invalid source URL ({source_url}).")
            elif specific_claim and _is_homepage_url(source_url):
                issues.append(f"{cid}: homepage-only URL cannot substantiate a specific claim")
                _add_hard_stop(hard_stops, "HS06", f"{cid}: homepage-only URL is insufficient for a specific claim ({source_url}).")

        if status == "hypothetical":
            continue

        if status == "unverified" and material:
            unverified_material.append(cid)
            issues.append(f"{cid}: unverified material claim")
            _add_hard_stop(hard_stops, "HS01", f"{cid}: unverified material claim ({claim}).")
        elif status == "verified":
            if not source_url:
                issues.append(f"{cid}: verified claim missing source_url")
                _add_hard_stop(hard_stops, "HS06", f"{cid}: claim marked verified without source URL.")
            if not accessed_at:
                issues.append(f"{cid}: verified claim missing accessed_at")
            if category in REGULATED_CLAIM_CATEGORIES and (not effective_date or not jurisdiction):
                issues.append(f"{cid}: regulated claim missing effective_date or jurisdiction")
                _add_hard_stop(hard_stops, "HS01", f"{cid}: regulated claim missing effective date or jurisdiction.")
            if require_reviewer and not _is_valid_ledger_reviewer_input(entry.get("reviewer")):
                missing_reviewers.append(cid)
                issues.append(f"{cid}: verified claim missing reviewer")
        elif status == "hedged" and material and category in REGULATED_CLAIM_CATEGORIES and not source_url:
            issues.append(f"{cid}: hedged regulated claim should cite official guidance URL")

    link_filter = filter_competitor_urls(raw_urls, competitor_domains)
    for bad_url in link_filter["excluded"]:
        issues.append(f"competitor URL excluded from evidence: {bad_url}")
        _add_hard_stop(hard_stops, "HS06", f"Competitor URL cannot be used as editorial evidence: {bad_url}.")

    return {
        "entry_count": len(entries),
        "issues": issues,
        "hard_stops": hard_stops,
        "unverified_material_claims": unverified_material,
        "missing_reviewers": missing_reviewers,
        "competitor_filter": link_filter,
        "valid": not issues and not hard_stops,
    }


def _check_ruumi_links(urls_by_locale, expected_ruumi_links=()):
    all_urls = []
    for urls in urls_by_locale.values():
        for u in urls:
            if u not in all_urls:
                all_urls.append(u)
    ruumi_found = [u for u in all_urls if _normalize_host(u) == "ruumi.com.my" or _normalize_host(u).endswith(".ruumi.com.my")]
    verified = [u for u in ruumi_found if RUUMI_LINK_REGISTRY.get(u, {}).get("verified_in_baseline")]
    unregistered = [u for u in ruumi_found if u not in RUUMI_LINK_REGISTRY]
    missing_expected = [u for u in expected_ruumi_links if u not in ruumi_found]
    return {
        "ruumi_links_found": ruumi_found,
        "verified_in_baseline": verified,
        "unregistered_ruumi_links": unregistered,
        "missing_expected_ruumi_links": missing_expected,
    }


def inspect_editorial_draft(
    article,
    *,
    evidence_ledger=(),
    primary_keyword=None,
    locales=DEFAULT_LOCALES,
    body_format="markdown",
    allowlist=(),
    require_disclaimer=True,
    expected_ruumi_links=(),
    competitor_domains=(),
    strict_humanizer=False,
    require_ledger_reviewer=False,
    reject_mock_stubs=False,
):
    """Run reproducible offline editorial & cross-locale checks (not factual truth proof)."""
    hard_stops = []
    warnings = []
    locale_checks = {loc: {"issues": [], "warnings": [], "urls": [], "steps": 0, "numbers": []} for loc in locales}
    engine_contract_valid = False
    engine_contract_error = None

    if primary_keyword and allowlist:
        try:
            validate_article(article, primary_keyword, locales, allowlist, body_format, strict_humanizer=strict_humanizer)
            engine_contract_valid = True
        except ValueError as exc:
            engine_contract_error = str(exc)
            if "placeholder" in engine_contract_error.lower():
                _add_hard_stop(hard_stops, "HS04", engine_contract_error)

    body = article.get("body") if isinstance(article, dict) else {}
    title = article.get("title") if isinstance(article, dict) else {}
    excerpt = article.get("excerpt") if isinstance(article, dict) else {}
    urls_by_locale = {}

    for loc in locales:
        loc_title = title.get(loc, "") if isinstance(title, dict) else ""
        loc_body = body.get(loc, "") if isinstance(body, dict) else ""
        loc_excerpt = excerpt.get(loc, "") if isinstance(excerpt, dict) else ""
        combined = "\n".join(x for x in (loc_title, loc_excerpt, loc_body) if isinstance(x, str))

        if not isinstance(loc_title, str) or not loc_title.strip() or not isinstance(loc_body, str) or not loc_body.strip():
            msg = f"Required locale '{loc}' is missing or empty."
            locale_checks[loc]["issues"].append(msg)
            _add_hard_stop(hard_stops, "HS04", msg, locale=loc)
            urls_by_locale[loc] = []
            continue

        if "\ufffd" in combined:
            msg = f"Replacement character (U+FFFD) found in locale '{loc}'."
            locale_checks[loc]["issues"].append(msg)
            _add_hard_stop(hard_stops, "HS04", msg, locale=loc)

        if _INTERNAL_LEAK_RE.search(combined) or _PLACEHOLDER_INLINE_RE.search(combined):
            msg = f"Placeholder or internal comment leaked in locale '{loc}'."
            locale_checks[loc]["issues"].append(msg)
            _add_hard_stop(hard_stops, "HS04", msg, locale=loc)

        if reject_mock_stubs and _MOCK_STUB_RE.search(combined):
            msg = f"Mock stub [UNVERIFIED] detected in non-mock output for locale '{loc}'."
            locale_checks[loc]["issues"].append(msg)
            _add_hard_stop(hard_stops, "HS04", msg, locale=loc)

        for lang_key, pattern in _OVERSTATED_PATTERNS:
            if lang_key == loc or loc not in {"en", "bm", "zh"}:
                match = pattern.search(combined)
                if match:
                    msg = f"Overstated claim in '{loc}': '{match.group(0)}'."
                    locale_checks[loc]["issues"].append(msg)
                    _add_hard_stop(hard_stops, "HS02", msg, locale=loc)

        if require_disclaimer and loc in _DISCLAIMER_PATTERNS:
            if not _DISCLAIMER_PATTERNS[loc].search(combined):
                msg = f"Non-legal-advice disclaimer missing in locale '{loc}'."
                locale_checks[loc]["issues"].append(msg)
                _add_hard_stop(hard_stops, "HS09", msg, locale=loc)

        tells = check_anti_ai_tells(combined)
        if tells:
            msg = f"Anti-AI style warning in '{loc}': {', '.join(tells)}"
            locale_checks[loc]["warnings"].append(msg)
            warnings.append(msg)

        if loc == "zh":
            lowered = combined.lower()
            switched = [term for term in _ZH_CODE_SWITCH_TERMS if term in lowered]
            if switched:
                msg = f"English code-switching in ZH-MY: {', '.join(switched)}."
                locale_checks[loc]["warnings"].append(msg)
                warnings.append(msg)
            if "房东" in combined and "屋主" in combined:
                msg = "Inconsistent ZH-MY terminology: mixing '房东' and '屋主'."
                locale_checks[loc]["warnings"].append(msg)
                warnings.append(msg)
            if "租客" in combined and re.search(r"(?i)\btenant\b", combined):
                msg = "Inconsistent ZH-MY terminology: mixing '租客' and 'tenant'."
                locale_checks[loc]["warnings"].append(msg)
                warnings.append(msg)

        if loc == "bm":
            informal = sorted({m.group(0).lower() for m in _BM_INFORMAL_RE.finditer(combined)})
            if informal:
                msg = f"Informal BM register detected: {', '.join(informal)}."
                locale_checks[loc]["warnings"].append(msg)
                warnings.append(msg)

        urls = _extract_urls(loc_body)
        urls_by_locale[loc] = urls
        locale_checks[loc]["urls"] = urls
        locale_checks[loc]["steps"] = len(_STEP_LINE_RE.findall(loc_body))
        locale_checks[loc]["numbers"] = _extract_numbers(loc_body)

    # Cross-locale parity checks (step count, numbers, URLs).
    present_locales = [loc for loc in locales if not any(i.startswith("Required locale") for i in locale_checks[loc]["issues"])]
    has_cross_locale_conflict = False
    if len(present_locales) > 1:
        step_counts = {loc: locale_checks[loc]["steps"] for loc in present_locales}
        if len(set(step_counts.values())) > 1:
            has_cross_locale_conflict = True
            _add_hard_stop(hard_stops, "HS03", f"Numbered step count differs across locales: {step_counts}.")
        url_sets = {loc: sorted(set(locale_checks[loc]["urls"])) for loc in present_locales}
        if len({tuple(v) for v in url_sets.values()}) > 1:
            has_cross_locale_conflict = True
            _add_hard_stop(hard_stops, "HS03", f"Link list differs across locales: {url_sets}.")
        number_sets = {loc: sorted(set(locale_checks[loc]["numbers"])) for loc in present_locales}
        if len({tuple(v) for v in number_sets.values()}) > 1:
            has_cross_locale_conflict = True
            _add_hard_stop(hard_stops, "HS03", f"Numbers/amounts differ across locales: {number_sets}.")

    all_body_urls = [u for urls in urls_by_locale.values() for u in urls]
    competitor_audit = filter_competitor_urls(all_body_urls, competitor_domains)
    for bad_url in competitor_audit["excluded"]:
        _add_hard_stop(hard_stops, "HS06", f"Competitor link appears in article body: {bad_url}.")

    ruumi_audit = _check_ruumi_links(urls_by_locale, expected_ruumi_links)
    for missing in ruumi_audit["missing_expected_ruumi_links"]:
        warnings.append(f"Expected Ruumi link not found: {missing}")

    evidence_audit = validate_evidence_ledger(
        evidence_ledger,
        competitor_domains=competitor_domains,
        require_reviewer=require_ledger_reviewer,
    )
    hard_stops.extend(evidence_audit["hard_stops"])

    return {
        "engine_contract_valid": engine_contract_valid,
        "engine_contract_error": engine_contract_error,
        "locale_checks": locale_checks,
        "has_cross_locale_conflict": has_cross_locale_conflict,
        "has_unverified_material_claim": bool(evidence_audit["unverified_material_claims"]),
        "ruumi_links": ruumi_audit,
        "competitor_filter": competitor_audit,
        "evidence_audit": evidence_audit,
        "hard_stops": hard_stops,
        "warnings": warnings,
        "automated_checks_clean": not hard_stops,
    }


def _normalize_reviewer_token(value):
    if not isinstance(value, str):
        return ""
    normalized = unicodedata.normalize("NFKC", value)
    return re.sub(r"\s+", " ", normalized).strip().casefold()


def _is_valid_ledger_reviewer_input(value):
    """Offline input check rejecting blank/placeholder reviewer names (not identity verification)."""
    norm = _normalize_reviewer_token(value)
    if not norm:
        return False
    if re.fullmatch(r"[\W_]+", norm, flags=re.UNICODE):
        return False
    if norm in _INVALID_LEDGER_REVIEWER_NAMES:
        return False
    unwrapped = norm.strip("[]<>(){}").strip()
    if not unwrapped or unwrapped in _INVALID_LEDGER_REVIEWER_NAMES:
        return False
    return True


def _resolve_alias_map(reviewer_aliases):
    if reviewer_aliases is None:
        return {}
    if not isinstance(reviewer_aliases, dict):
        raise ValueError("reviewer_aliases must be a mapping of alias -> canonical identity")
    raw_map = {}
    for alias, target in reviewer_aliases.items():
        alias_norm = _normalize_reviewer_token(alias)
        target_norm = _normalize_reviewer_token(target)
        if not alias_norm or not target_norm or target_norm in _INVALID_REVIEWER_NAMES:
            raise ValueError(f"invalid reviewer alias entry: {alias!r} -> {target!r}")
        raw_map[alias_norm] = target_norm
    resolved = {}
    for alias_norm in raw_map:
        current = alias_norm
        seen = set()
        while current in raw_map and current not in seen:
            seen.add(current)
            nxt = raw_map[current]
            if nxt == current:
                break
            current = nxt
        resolved[alias_norm] = current
    return resolved


def _extract_vote_identity_tokens(vote):
    """Extract normalized identity tokens and preferred label from a vote record."""
    primary = _normalize_reviewer_token(vote.get("reviewer"))
    strong_ids = []
    for field_name in ("canonical_id", "reviewer_id", "user_id", "email"):
        tok = _normalize_reviewer_token(vote.get(field_name))
        if tok and tok not in _INVALID_REVIEWER_NAMES:
            strong_ids.append(tok)
    alias_tokens = []
    raw_aliases = vote.get("aliases")
    if isinstance(raw_aliases, (list, tuple, set)):
        for item in raw_aliases:
            tok = _normalize_reviewer_token(item)
            if tok and tok not in _INVALID_REVIEWER_NAMES:
                alias_tokens.append(tok)
    all_tokens = []
    for tok in ([primary] if primary and primary not in _INVALID_REVIEWER_NAMES else []) + strong_ids + alias_tokens:
        if tok not in all_tokens:
            all_tokens.append(tok)
    return primary, strong_ids, all_tokens


def _canonicalize_vote_identities(votes, reviewer_aliases=None):
    """Assign each vote a stable canonical reviewer ID merging case, whitespace, NFKC, and aliases."""
    resolved_aliases = _resolve_alias_map(reviewer_aliases)
    alias_targets = set(resolved_aliases.values())

    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    parsed_votes = []
    strong_token_set = set()
    for idx, vote in enumerate(votes):
        if not isinstance(vote, dict):
            parsed_votes.append((idx, vote, "", [], []))
            continue
        primary, strong_ids, all_tokens = _extract_vote_identity_tokens(vote)
        strong_token_set.update(strong_ids)
        expanded = []
        for tok in all_tokens:
            if tok not in expanded:
                expanded.append(tok)
            if tok in resolved_aliases:
                target = resolved_aliases[tok]
                union(tok, target)
                if target not in expanded:
                    expanded.append(target)
        if expanded:
            find(expanded[0])
            for tok in expanded[1:]:
                union(expanded[0], tok)
        parsed_votes.append((idx, vote, primary, strong_ids, expanded))

    # Build canonical label per equivalence component deterministically.
    comp_members = {}
    for node in list(parent):
        root = find(node)
        comp_members.setdefault(root, set()).add(node)

    def pick_label(root):
        members = comp_members[root]
        targets = sorted(m for m in members if m in alias_targets)
        if targets:
            return targets[0]
        strongs = sorted(m for m in members if m in strong_token_set)
        if strongs:
            return strongs[0]
        return sorted(members)[0]

    root_labels = {root: pick_label(root) for root in comp_members}
    results = []
    for idx, vote, primary, strong_ids, expanded in parsed_votes:
        if not expanded:
            results.append((idx, vote, ""))
        else:
            root = find(expanded[0])
            results.append((idx, vote, root_labels[root]))
    return results


def evaluate_release_votes(
    votes,
    package_digest,
    *,
    mandatory_checks_complete=False,
    has_unverified_material_claim=False,
    has_cross_locale_conflict=False,
    deadline_reached=False,
    quorum=RELEASE_VOTE_QUORUM,
    expected_reviewers=RELEASE_VOTE_EXPECTED_REVIEWERS,
    reviewer_aliases=None,
    package_digest_mismatch=False,
):
    """Evaluate fixed 2-of-3 independent release voting pinned to one recomputed package digest."""
    if not isinstance(package_digest, str) or not package_digest.strip():
        raise ValueError("package_digest must be a non-empty string")
    if isinstance(quorum, bool) or isinstance(expected_reviewers, bool):
        raise ValueError("quorum and expected_reviewers must be integers")
    if quorum != RELEASE_VOTE_QUORUM or expected_reviewers != RELEASE_VOTE_EXPECTED_REVIEWERS:
        raise ValueError(
            f"release voting policy is fixed at {RELEASE_VOTE_QUORUM} of {RELEASE_VOTE_EXPECTED_REVIEWERS}"
        )

    valid_approvals = []
    valid_rejections = []
    stale_votes = []
    duplicate_votes = []
    conflicting_votes = []
    invalid_votes = []
    seen_decisions = {}
    raw_votes = list(votes or ())
    canonical_votes = _canonicalize_vote_identities(raw_votes, reviewer_aliases=reviewer_aliases)

    for idx, vote, canonical_reviewer in canonical_votes:
        if not isinstance(vote, dict):
            invalid_votes.append({"index": idx, "reason": "vote_not_object"})
            continue
        raw_reviewer = vote.get("reviewer")
        decision = _normalize_reviewer_token(vote.get("decision"))
        digest = str(vote.get("package_digest") or "").strip()
        if not canonical_reviewer:
            invalid_votes.append({"index": idx, "reviewer": raw_reviewer, "reason": "missing_or_invalid_reviewer"})
            continue
        if decision not in {"approve", "reject", "hold", "request_changes"}:
            invalid_votes.append({"index": idx, "reviewer": raw_reviewer, "canonical_reviewer": canonical_reviewer, "reason": "invalid_decision"})
            continue
        if digest != package_digest:
            stale_votes.append({
                "reviewer": raw_reviewer,
                "canonical_reviewer": canonical_reviewer,
                "decision": decision,
                "package_digest": digest,
            })
            continue
        if canonical_reviewer in seen_decisions:
            prev_decision = seen_decisions[canonical_reviewer]
            dup_entry = {
                "reviewer": raw_reviewer,
                "canonical_reviewer": canonical_reviewer,
                "decision": decision,
                "previous_decision": prev_decision,
            }
            duplicate_votes.append(dup_entry)
            if decision != prev_decision:
                conflicting_votes.append(dup_entry)
                if canonical_reviewer in valid_approvals:
                    valid_approvals.remove(canonical_reviewer)
                if canonical_reviewer not in valid_rejections:
                    valid_rejections.append(canonical_reviewer)
            continue
        seen_decisions[canonical_reviewer] = decision
        if decision == "approve":
            valid_approvals.append(canonical_reviewer)
        else:
            valid_rejections.append(canonical_reviewer)

    total_valid = len(valid_approvals) + len(valid_rejections)
    blockers = []
    if has_unverified_material_claim:
        blockers.append("unverified_material_claim")
    if has_cross_locale_conflict:
        blockers.append("cross_locale_fact_conflict")
    if not mandatory_checks_complete:
        blockers.append("mandatory_checks_incomplete")
    if package_digest_mismatch:
        blockers.append("package_digest_mismatch_content_modified")
    if stale_votes:
        blockers.append("stale_votes_invalidated_by_package_change")
    if conflicting_votes:
        blockers.append("duplicate_reviewer_conflicting_vote")

    if (
        has_unverified_material_claim
        or has_cross_locale_conflict
        or not mandatory_checks_complete
        or package_digest_mismatch
        or conflicting_votes
    ):
        status = "blocked"
        passed = False
    elif total_valid < expected_reviewers and not deadline_reached:
        status = "pending_votes"
        passed = False
    elif len(valid_approvals) >= quorum:
        status = "approved"
        passed = True
    else:
        status = "rejected"
        passed = False

    return {
        "status": status,
        "passed": passed,
        "policy": {"quorum": RELEASE_VOTE_QUORUM, "expected_reviewers": RELEASE_VOTE_EXPECTED_REVIEWERS},
        "package_digest": package_digest,
        "expected_reviewers": expected_reviewers,
        "quorum": quorum,
        "deadline_reached": deadline_reached,
        "approvals": valid_approvals,
        "rejections": valid_rejections,
        "stale_votes": stale_votes,
        "duplicate_votes": duplicate_votes,
        "conflicting_votes": conflicting_votes,
        "invalid_votes": invalid_votes,
        "blockers": blockers,
    }


def score_rubric(
    dimension_scores,
    *,
    multilingual=True,
    hard_stops=(),
    dimension_reasons=None,
    native_bm_signoff=None,
    native_zh_signoff=None,
    human_review=None,
    metadata_preview_verified=False,
    evidence_ledger_reviewed=False,
    engine_validation_only=False,
    vote_result=None,
):
    """Score H-1054 rubric and separate calibration_pass from release_ready."""
    required = list(CORE_DIMENSIONS) + (["multilingual"] if multilingual else [])
    for dim in required:
        if dim not in dimension_scores:
            raise ValueError(f"missing rubric dimension: {dim}")
        val = dimension_scores[dim]
        if not isinstance(val, int) or isinstance(val, bool) or not 1 <= val <= 5:
            raise ValueError(f"dimension '{dim}' must be an integer 1..5")

    if multilingual:
        weights = dict(DIMENSION_WEIGHTS)
    else:
        core_total = sum(DIMENSION_WEIGHTS[d] for d in CORE_DIMENSIONS)
        weights = {d: DIMENSION_WEIGHTS[d] / core_total for d in CORE_DIMENSIONS}

    weighted_exact = sum(Decimal(dimension_scores[d]) * weights[d] for d in required)
    weighted_display = weighted_exact.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    all_hard_stops = list(hard_stops)
    if engine_validation_only:
        _add_hard_stop(all_hard_stops, "HS08", "Engine validation does not prove factual accuracy or release readiness.")

    content_hard_stops = [hs for hs in all_hard_stops if hs.get("code") not in RELEASE_ONLY_HARD_STOPS]

    calibration_failures = []
    if weighted_exact < CALIBRATION_MIN_WEIGHTED_SCORE:
        calibration_failures.append(f"weighted_score_below_3.5 ({weighted_display})")
    for dim in CORE_DIMENSIONS:
        if dimension_scores[dim] < CALIBRATION_MIN_CORE_SCORE:
            calibration_failures.append(f"core_dimension_below_3:{dim}={dimension_scores[dim]}")
    if dimension_scores["evidence"] < CALIBRATION_MIN_EVIDENCE_SCORE:
        calibration_failures.append(f"evidence_below_4 ({dimension_scores['evidence']})")
    if multilingual and dimension_scores["multilingual"] < CALIBRATION_MIN_MULTILINGUAL_SCORE:
        calibration_failures.append(f"multilingual_below_3 ({dimension_scores['multilingual']})")
    if content_hard_stops:
        codes = sorted({hs.get("code", "UNKNOWN") for hs in content_hard_stops})
        calibration_failures.append(f"open_content_hard_stops:{','.join(codes)}")

    calibration_pass = not calibration_failures

    release_blockers = []
    if not calibration_pass:
        release_blockers.append("calibration_not_passed")
    if multilingual:
        if not (isinstance(native_bm_signoff, dict) and str(native_bm_signoff.get("reviewer") or "").strip()):
            release_blockers.append("native_bm_signoff_missing")
        if not (isinstance(native_zh_signoff, dict) and str(native_zh_signoff.get("reviewer") or "").strip()):
            release_blockers.append("native_zh_signoff_missing")
    if not (isinstance(human_review, dict) and str(human_review.get("reviewer") or "").strip() and human_review.get("manual_fact_check_completed")):
        release_blockers.append("human_review_and_manual_fact_check_missing")
    if not metadata_preview_verified:
        release_blockers.append("metadata_and_cms_preview_unverified")
    if not evidence_ledger_reviewed:
        release_blockers.append("evidence_ledger_reviewer_missing")
    if engine_validation_only:
        release_blockers.append("engine_validation_only_not_sufficient")
    if vote_result is None or not vote_result.get("passed"):
        release_blockers.append("release_voting_not_passed")

    release_ready = not release_blockers

    return {
        "multilingual": multilingual,
        "weights": {k: float(v.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)) for k, v in weights.items()},
        "dimension_scores": {d: dimension_scores[d] for d in required},
        "dimension_reasons": dict(dimension_reasons or {}),
        "weighted_score": float(weighted_display),
        "weighted_score_exact": str(weighted_exact.normalize()),
        "threshold": float(CALIBRATION_MIN_WEIGHTED_SCORE),
        "calibration_pass": calibration_pass,
        "calibration_failures": calibration_failures,
        "release_ready": release_ready,
        "release_blockers": release_blockers,
        "hard_stops": all_hard_stops,
        "content_hard_stops": content_hard_stops,
        "auto_publish_activated": False,
    }
