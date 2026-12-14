# CLI reference and data contract

Run all commands from the repository root with `PYTHONPATH=src python3 -m ruumi_seo_engine`.

## 1. Import and cluster

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
```

Review `clusters.review.csv` and `keywords.clustered.csv`. Clustering is heuristic, not a search-volume ranking. Transactional listing queries are not automatically suitable for informational articles.

## 2. Human approval

`allowlist.json` is an array of allowed category UUIDs. `decisions.json` is an object keyed by **actual cluster IDs**:

```json
{
  "COPY_ACTUAL_CLUSTER_ID": {
    "review_status": "approved",
    "reviewed_by": "editor-name",
    "category_id": "550e8400-e29b-41d4-a716-446655440000",
    "editorial_notes": "Worked example; hypothetical values; verify calculations."
  }
}
```

The UUID above is synthetic. Use real CMS UUIDs only when supplied by an authorized owner; label proposed categories as drafts in the delivery manifest.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine review-check \
  runs/demo/clusters/clusters.review.csv runs/demo/decisions.json \
  examples/allowlist.json runs/demo/approved.csv
```

Do not relabel transactional intent simply to force a cluster into the article queue. Approved `topic_candidate` and `editorial_notes` are passed to live generation and its optional humanizer pass as editorial data. They are untrusted model input, not an enforcement boundary; review generated output as usual. Older CSVs without these columns remain supported.

## 3. Generate and resume

Offline/mock generation:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/demo/approved.csv runs/demo/output examples/allowlist.json \
  --clustered runs/demo/clusters/keywords.clustered.csv --max-articles 3
```

For live generation, add `--provider dahl --api-key-file /secure/path/provider.key --model YOUR_MODEL` and optionally `--base-url https://YOUR-PROVIDER.example/v1`.

Resume with the same inputs, allowlist, output directory and live-provider options:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/batch/approved.csv runs/batch/output runs/batch/allowlist.json \
  --provider dahl --api-key-file /secure/path/provider.key \
  --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL \
  --max-articles 10 --max-retries 2 --resume
```

Previous attempts count toward the retry limit. `--resume` alone does not restart exhausted attempts. Diagnose the failure before deliberately increasing the limit or using a new retry directory. Preserve checkpoints.

Outputs: `articles.json`, `articles.ndjson`, `checkpoint.jsonl`, `run_report.json`.

Generation takes an exclusive `.batch.lock` in the output directory. A concurrent run fails without changing the existing lock. Normal exits remove their own lock; a crash or forced termination can leave it behind, and the engine deliberately does not remove stale locks automatically. An operator must verify no writer is active before manually removing one. Final JSON/NDJSON/report files are written to same-directory temporary files and replaced atomically; the append-only checkpoint remains the recovery source if a run is interrupted.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine status runs/batch/output/checkpoint.jsonl
```

`status` prints checkpoint events, not a success guarantee. Evidence of successful generation is a `completed` event containing an `article`. Merge by `cluster_id`, not line count. A normally exiting process may still produce zero articles.

## 3a. Validate a delivery package and ZIP

`validate-delivery` checks an explicit file list, expected count, manifest metadata, article contracts/locales, per-article versus combined JSON consistency, localized image references, decoded WebP format and dimensions, and exact ZIP/package content including archive integrity. Pillow must be installed to decode images; absence or decode failure is an error. Prepare `expected-files.json` as a JSON array of every allowed relative package path, `allowlist.json` as the category UUID array, and a manifest with top-level nonempty `limitations` and `articles`; each manifest article needs `id`, `primary_keyword`, `category_status`, `provenance`, and nonempty `sources`.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine validate-delivery \
  runs/batch/delivery runs/batch/delivery.zip runs/batch/allowlist.json \
  runs/batch/expected-files.json --expected-count 3
```

The check establishes package consistency and image decodability, not source truth, legal compliance, copyright, origin, visual suitability, or publication readiness. Category status/provenance/source presence are asserted from manifest declarations, not independently verified. ZIP entries over 20 MB are rejected.

## 4. Article contract

The validator accepts exactly these fields:

```text
slug, title, body, excerpt, categoryId, metaTitle, metaDesc, schemaType
```

- `title`, `body`, `excerpt`: objects containing exactly `en`, `bm`, `zh` by default.
- `metaTitle`, `metaDesc`: individual strings, not multilingual objects.
- `schemaType`: `ARTICLE`.
- `categoryId`: a UUID accepted by the allowlist.
- `body`: Markdown by default; `plain` and `html` are available.
- The slug must be normalized and contain the normalized primary keyword. Unicode, including Chinese, is supported. Do not force transliteration when the approved keyword is Chinese.

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine validate \
  runs/batch/article.json "primary keyword" runs/batch/allowlist.json
```

Delivery adds an `image` field. The engine rejects extra fields: validate a **copy** without `image`, retaining image metadata in the delivered article. Put source verification, category status and provenance in the manifest rather than adding arbitrary fields to the engine contract.

## 5. Humanization and operational limits

- `--humanize` authorizes a second provider rewrite and can add requests and cost.
- `--strict-humanizer` rejects selected style patterns, not factual errors or mistranslations.
- `--key-offset` and `--max-key-rotations` bound authorized key rotation. Never rotate keys to evade access restrictions.
- `dahl-models --api-key-file /secure/path/provider.key` discovers models on the selected endpoint.
- Failed checkpoints retain sanitized status/error text, not raw provider responses or credentials. Dahl retries network and selected transient HTTP failures with capped exponential delay; non-transient failures stop for that cluster. Dahl pricing is unknown and reported as `null`, so `--max-cost-usd` cannot cap actual spend; use provider billing controls and conservative batch/retry limits.
- Dahl endpoints require HTTPS. HTTP is accepted only for `localhost` or loopback IP development endpoints. Responses are limited to 10 MB.
