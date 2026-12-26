import argparse
import json
from pathlib import Path
from .config import EngineConfig
from .engine import CheckpointStore, DahlProvider, generate_batch, load_api_keys, validate_article
from .pipeline import cluster_keywords, ingest_keywords, read_csv, review_clusters
from .delivery import validate_delivery
from .editorial import FORBIDDEN_RELEASE_CONTEXT_POLICY_KEYS, RELEASE_VOTE_EXPECTED_REVIEWERS, RELEASE_VOTE_QUORUM
from .marketing import run_marketing_skill


def _build_dahl_provider(args, parser, model=None):
    if args.key_offset < 0 or args.max_key_rotations < 0:
        parser.error("--key-offset and --max-key-rotations must be non-negative")
    keys = load_api_keys(args.api_key_file, offset=args.key_offset, limit=args.max_key_rotations + 1)
    return DahlProvider(api_keys=keys, base_url=args.base_url, model=model, max_key_rotations=args.max_key_rotations)


def main():
    parser = argparse.ArgumentParser()
    subs = parser.add_subparsers(dest="command", required=True)
    p = subs.add_parser("ingest"); p.add_argument("input"); p.add_argument("output")
    p = subs.add_parser("cluster"); p.add_argument("input"); p.add_argument("output")
    p = subs.add_parser("review-check"); p.add_argument("review"); p.add_argument("decisions"); p.add_argument("allowlist"); p.add_argument("output")
    gen = subs.add_parser("generate"); gen.add_argument("input"); gen.add_argument("output"); gen.add_argument("allowlist"); gen.add_argument("--clustered"); gen.add_argument("--resume", action="store_true"); gen.add_argument("--max-articles", type=int, default=100); gen.add_argument("--max-retries", type=int, default=2); gen.add_argument("--max-cost-usd", type=float, default=0)
    gen.add_argument("--provider", choices=("mock", "dahl"), default="mock"); gen.add_argument("--api-key-file"); gen.add_argument("--base-url", default="https://inference.dahl.global/v1"); gen.add_argument("--model"); gen.add_argument("--humanize", action="store_true")
    for p in (gen, subs.add_parser("validate")):
        p.add_argument("--locales", default="en,bm,zh"); p.add_argument("--body-format", choices=("markdown", "plain", "html"), default="markdown"); p.add_argument("--strict-humanizer", action="store_true")
    p.add_argument("article"); p.add_argument("keyword"); p.add_argument("allowlist")
    p = subs.add_parser("status"); p.add_argument("checkpoint")
    delivery = subs.add_parser("validate-delivery"); delivery.add_argument("package_dir"); delivery.add_argument("zip_file"); delivery.add_argument("allowlist"); delivery.add_argument("expected_files"); delivery.add_argument("--expected-count", type=int, required=True)
    models_p = subs.add_parser("dahl-models"); models_p.add_argument("--api-key-file", required=True); models_p.add_argument("--base-url", default="https://inference.dahl.global/v1")
    mkt = subs.add_parser("marketing"); mkt.add_argument("--request", required=True); mkt.add_argument("--output")
    mkt.add_argument("--provider", choices=("mock", "dahl"), default="mock"); mkt.add_argument("--api-key-file"); mkt.add_argument("--base-url", default="https://inference.dahl.global/v1"); mkt.add_argument("--model"); mkt.add_argument("--humanize", action="store_true"); mkt.add_argument("--strict-humanizer", action="store_true")
    for p in (gen, models_p, mkt):
        p.add_argument("--max-key-rotations", type=int, default=0); p.add_argument("--key-offset", type=int, default=0)
    args = parser.parse_args()
    if args.command == "ingest": ingest_keywords(args.input, args.output)
    elif args.command == "cluster": cluster_keywords(args.input, args.output)
    elif args.command == "review-check": review_clusters(args.review, args.decisions, args.allowlist, args.output)
    elif args.command == "generate":
        if args.provider == "dahl" and not args.api_key_file:
            parser.error("--provider dahl requires --api-key-file")
        provider = _build_dahl_provider(args, parser, model=args.model) if args.provider == "dahl" else None
        allow = json.loads(Path(args.allowlist).read_text(encoding="utf-8"))
        config = EngineConfig(category_allowlist=allow, locales=tuple(s.strip() for s in args.locales.split(",")), body_format=args.body_format, max_articles=args.max_articles, max_retries=args.max_retries, max_cost_usd=args.max_cost_usd, humanizer_enabled=args.humanize, humanizer_authorized=args.humanize, strict_humanizer=args.strict_humanizer)
        rows = list(read_csv(args.input))
        if args.clustered:
            by_id = {r["cluster_id"]: r for r in rows}
            for keyword in read_csv(args.clustered):
                row = by_id.get(keyword["cluster_id"])
                if row is not None and keyword["normalized_keyword"] != row["representative_keyword"]:
                    row.setdefault("supporting_keywords", []).append(keyword["normalized_keyword"])
        print(json.dumps(generate_batch(rows, args.output, config, provider=provider, resume=args.resume)))
    elif args.command == "validate":
        validate_article(json.loads(Path(args.article).read_text(encoding="utf-8")), args.keyword, tuple(s.strip() for s in args.locales.split(",")), json.loads(Path(args.allowlist).read_text(encoding="utf-8")), args.body_format, strict_humanizer=args.strict_humanizer)
        print("valid")
    elif args.command == "validate-delivery":
        print(json.dumps(validate_delivery(args.package_dir, args.zip_file, args.allowlist, args.expected_count, args.expected_files)))
    elif args.command == "dahl-models": print(json.dumps(_build_dahl_provider(args, parser).list_models()))
    elif args.command == "marketing":
        payload = json.loads(Path(args.request).read_text(encoding="utf-8"))
        release_context = payload.get("release_context")
        if isinstance(release_context, dict):
            forbidden = sorted(FORBIDDEN_RELEASE_CONTEXT_POLICY_KEYS.intersection(release_context))
            if forbidden:
                parser.error(
                    f"voting/release policy is fixed at {RELEASE_VOTE_QUORUM} of {RELEASE_VOTE_EXPECTED_REVIEWERS} "
                    f"and cannot be overridden in release_context: {', '.join(forbidden)}"
                )
        if args.provider == "dahl":
            if not args.api_key_file:
                parser.error("--provider dahl requires --api-key-file")
            if payload.get("article_override") is not None:
                parser.error("--provider dahl cannot be combined with article_override")
            provider = _build_dahl_provider(args, parser, model=args.model)
        else:
            provider = None
        intent_request = payload["intent_request"]
        category_id = intent_request.get("categoryId")
        locales = tuple(intent_request.get("locales") or ("en", "bm", "zh"))
        allowlist = (category_id,) if category_id else ()
        engine_cfg = EngineConfig(
            locales=locales,
            body_format=intent_request.get("body_format", "markdown"),
            category_allowlist=allowlist,
            humanizer_enabled=args.humanize,
            humanizer_authorized=args.humanize,
            strict_humanizer=args.strict_humanizer,
        )
        result = run_marketing_skill(
            intent_request,
            article_override=payload.get("article_override"),
            config=engine_cfg,
            provider=provider,
            dimension_scores=payload.get("dimension_scores"),
            release_context=release_context,
            competitor_domains=tuple(payload.get("competitor_domains") or ()),
            reviewer_aliases=payload.get("reviewer_aliases"),
        )
        rendered = json.dumps(result, ensure_ascii=False, indent=2)
        if args.output:
            Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
    else: print(json.dumps(CheckpointStore(args.checkpoint).load()))
