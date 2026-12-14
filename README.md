# Ruumi Article Engine

**From keyword research to multilingual article drafts, with an editor in control.**

Ruumi Article Engine is a command-line tool for turning keyword CSVs into reviewed topic candidates and structured drafts in English (`en`), Malay (`bm`), and Chinese (`zh`). It keeps approvals and generation checkpoints visible so a team can see what was selected, what succeeded, and what still needs attention.

`Keyword CSV` → `Cluster & review` → `Approve` → `Generate` → `Editorial QA` → `Images & delivery`

> **Human review is required.** The engine does not verify facts or publish to a CMS. Illustrations, source checks, translation review, WebP conversion and ZIP creation remain operator tasks. Delivery validation checks consistency, not factual accuracy or publication readiness.

**Jump to:** [Install](#requirements-and-installation) · [Try offline](#offline-quick-start) · [Generate live](#live-generation) · [Workflow](#workflow-overview) · [Documentation](#documentation)

## At a glance

| For the team | What it means |
| --- | --- |
| **Keyword-led** | Start from a CSV and review clustered search-intent candidates. |
| **Approval-gated** | Approve topics and category IDs before generation. |
| **Three-language drafts** | Generate structured English, Malay and Chinese content. |
| **Recoverable batches** | Check completed and failed events and resume an existing batch. |
| **Delivery checks** | Validate an assembled package, ZIP and decoded WebP images. |

## Documentation

| Guide | Start here when you need to… |
| --- | --- |
| [Production workflow](docs/WORKFLOW.md) | Plan, review, illustrate and deliver a batch. |
| [CLI reference & JSON contract](docs/CLI.md) | Prepare approvals, run commands and understand output fields. |
| [Engineering assessment](docs/ENGINEERING-REVIEW.md) | Review known limitations and engineering priorities. |
| [Sample inputs](examples/) | Try the workflow without private keyword data. |

## What the CLI does

| Command | Purpose |
| --- | --- |
| `ingest` | Normalize and deduplicate keyword CSV input. |
| `cluster` | Group keywords and produce candidates for human review. |
| `review-check` | Apply review decisions and the category allowlist. |
| `generate` | Generate approved article drafts with the offline mock or a configured live provider. |
| `status` | Display checkpoint events for a batch. |
| `validate` | Check one article against the engine contract. |
| `validate-delivery` | Validate an already-built delivery folder and ZIP, including WebP images. |
| `dahl-models` | List models available through the configured provider endpoint. |

The CLI does **not** generate illustrations, fact-check claims, create a delivery ZIP, upload to Drive, or publish articles. See [Production workflow](docs/WORKFLOW.md) for the manual steps and editorial gates.

## Requirements and installation

- Python **3.14+**, as declared in `pyproject.toml`.
- The ingestion, clustering, generation and article-validation core uses only the Python standard library.
- Delivery validation requires Pillow to decode and verify WebP images.
- Live generation requires an authorized provider account. The default provider is an **offline mock**, not production content.
- Illustrations are created manually through an authorized, signed-in Gemini tab in Orca. The CLI does not automate the browser or generate images.
- Image conversion requires a separate image-processing tool; WebP packaging is not built into the engine. The delivery validator checks an existing package/ZIP, but does not create it.

Install from the repository root in a virtual environment:

```bash
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
# Optional: install image decoding support for validate-delivery.
python -m pip install -e '.[delivery]'
ruumi-seo --help
```

On Windows, activate the environment using `.venv\Scripts\activate` instead. The editable install makes the `ruumi-seo` command available in the active environment. A non-editable local install is also possible with `python -m pip install .`.

Alternatively, run from the source tree without installing the CLI:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m ruumi_seo_engine --help
```

The rest of the documented commands use the source-tree form. If installed, replace `PYTHONPATH=src python3 -m ruumi_seo_engine` with `ruumi-seo`.

## Offline quick start

Run the first two steps without an API key or provider request:

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
```

Inspect the generated `runs/demo/clusters/clusters.review.csv`, prepare human approval decisions, then use `review-check` and offline/mock `generate` as described in the [CLI guide](docs/CLI.md). Copy actual cluster IDs from the output rather than inventing them. The mock output is suitable for exercising the workflow only.

## Live generation

> **Paid-provider caution:** live pricing is unknown to the engine. Limit batch size and retries, and check the provider's billing controls before running.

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

### Operational checklist

1. Review candidate topics and obtain approval before invoking the live provider.
2. Use a real category allowlist from the authorized CMS owner; label synthetic category UUIDs as drafts.
3. Verify the run's `completed` checkpoint events and errors, even when the command exits normally. Resume only after checking for an existing writer and lock.
4. Review facts, calculations, translated content and links; retain raw checkpoints separately from editorial edits.
5. Produce and inspect images separately, assemble a package, then run `validate-delivery`. It checks package consistency, not factual accuracy or image rights.
6. Deliver drafts with their limitations. Do not publish or upload without the requested authorization.

## Workflow overview

```text
  01  RESEARCH       Select relevant keywords and check search intent
          ↓
  02  APPROVE        Review topic, audience, category and format
          ↓
  03  GENERATE       Create multilingual drafts and inspect checkpoints
          ↓
  04  REVIEW         Verify facts, calculations, links and translations
          ↓
  05  ILLUSTRATE     Create and inspect images outside the engine
          ↓
  06  DELIVER        Assemble and validate JSON, WebP and ZIP
```

The usual Ruumi illustration workflow uses Gemini through Orca, then exports compressed **1520×640 WebP**. These steps are manual and separate from `ruumi-seo`. Nothing is automatically published to a CMS.

Approved `topic_candidate` and `editorial_notes` are passed to live generation as editorial model input, not enforced policy. See the engineering review for remaining gaps and the CLI guide for delivery validation.

This repository excludes credentials, private keyword datasets, client articles, generated images, and batch logs. Example category UUIDs are synthetic and must not be treated as production CMS categories.
