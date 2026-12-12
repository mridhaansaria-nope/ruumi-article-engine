# Ruumi Article Engine

A human-reviewed CLI workflow for importing keyword CSVs, clustering intent, approving article ideas, and generating multilingual drafts in English (`en`), Malay (`bm`), and Chinese (`zh`).

**This is an editorial batch tool, not an autonomous publishing system.** Fact-checking, illustration generation, WebP conversion and visual review remain operator tasks. A separate delivery command checks package and ZIP consistency, but passing validation proves neither accuracy nor publication readiness.

## Documentation

- [Production workflow](docs/WORKFLOW.md): the process used to produce and review article batches.
- [CLI reference and JSON contract](docs/CLI.md).
- [Engineering assessment and known gaps](docs/ENGINEERING-REVIEW.md).
- [Safe sample inputs](examples/).

## Requirements

- Python **3.14+**, as declared in `pyproject.toml`.
- The ingestion, clustering, generation and article-validation core uses only the Python standard library.
- Delivery validation requires Pillow to decode and verify WebP images. Install it with `python -m pip install -e '.[delivery]'` or install Pillow separately.
- Live generation requires an authorized provider account. The default provider is an **offline mock**, not production content.
- Illustrations are created manually through an authorized, signed-in Gemini tab in Orca. The CLI does not automate the browser or generate images.
- Image conversion requires a separate image-processing tool; WebP packaging is not built into the engine. The delivery validator checks an existing package/ZIP, but does not create it.

Run from the repository root:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m ruumi_seo_engine --help
```

## Offline quick start

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
```

Inspect the generated clusters, prepare human approval decisions, and continue with the [CLI guide](docs/CLI.md). Copy actual cluster IDs from the output rather than inventing them.

## Live generation

After reviewing `approved.csv` and the category allowlist:

```bash
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/batch/approved.csv runs/batch/output runs/batch/allowlist.json \
  --provider dahl --api-key-file /secure/path/provider.key \
  --base-url https://YOUR-PROVIDER.example/v1 --model YOUR_MODEL \
  --max-articles 10 --max-retries 2
```

`dahl` is the available CLI adapter name; `--base-url` selects the endpoint. Keep credentials outside the checkout with restricted access. Never put actual keys in arguments, documentation, logs, or Git.

**Live provider pricing is unknown to this engine.** A zero estimate or `--max-cost-usd 0` does not prove requests are free or enforce actual provider spending. Check provider billing and bound batch size and retries.

## Workflow overview

CSV → select relevant keywords → review topics, audience, category and format → user approval → engine generation → factual and translation review → Gemini illustrations through Orca → compressed 1520×640 WebP → article JSON and manifest → ZIP verification → delivery, **without automatic CMS publishing**.

Approved `topic_candidate` and `editorial_notes` are passed to live generation as editorial model input, not enforced policy. See the engineering review for remaining gaps and the CLI guide for delivery validation.

This repository excludes credentials, private keyword datasets, client articles, generated images, and batch logs. Example category UUIDs are synthetic and must not be treated as production CMS categories.
