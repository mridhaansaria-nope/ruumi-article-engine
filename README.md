<div align="center">

![Ruumi Article Engine: from keyword research to reviewed delivery](docs/assets/banner.svg)

# Ruumi Article Engine

**Research. Review. Generate. Deliver.**

Keyword-led article production for a multilingual rental audience.

`English` · `Bahasa Melayu` · `中文` &nbsp; | &nbsp; `Python 3.14+` &nbsp; | &nbsp; `Human-reviewed`

[Quick start](#offline-quick-start) · [Live generation](#live-generation) · [Image workflow](#illustration-example) · [Full workflow](docs/WORKFLOW.md)

</div>

**From keyword research to multilingual article drafts, with an editor in control.**

Ruumi Article Engine is a command-line tool for turning keyword CSVs into reviewed topic candidates and structured drafts in English (`en`), Malay (`bm`), and Chinese (`zh`). It keeps approvals and generation checkpoints visible so a team can see what was selected, what succeeded, and what still needs attention.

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

Run this complete example without an API key or provider request. The included decision approves **one synthetic example cluster**; it is not approval for production content.

```bash
mkdir -p runs/demo
PYTHONPATH=src python3 -m ruumi_seo_engine ingest examples/keywords.csv runs/demo/keywords.normalized.csv
PYTHONPATH=src python3 -m ruumi_seo_engine cluster runs/demo/keywords.normalized.csv runs/demo/clusters
PYTHONPATH=src python3 -m ruumi_seo_engine review-check \
  runs/demo/clusters/clusters.review.csv examples/decisions.json \
  examples/allowlist.json runs/demo/approved.csv
PYTHONPATH=src python3 -m ruumi_seo_engine generate \
  runs/demo/approved.csv runs/demo/output examples/allowlist.json \
  --clustered runs/demo/clusters/keywords.clustered.csv --max-articles 1
PYTHONPATH=src python3 -m ruumi_seo_engine status runs/demo/output/checkpoint.jsonl
```

The example writes `runs/demo/output/articles.json`, `articles.ndjson`, `checkpoint.jsonl` and `run_report.json`. Inspect the `completed` checkpoint event; the mock content is for testing only. For a real batch, review `clusters.review.csv` and create your own decisions using its actual cluster IDs. To rerun an existing output directory, review the [resume instructions](docs/CLI.md#3-generate-and-resume) rather than overwriting its checkpoint.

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

```mermaid
flowchart LR
    A["Keyword CSV"] --> B["Cluster and review"]
    B --> C{"Human approval"}
    C -- "Approved" --> D["Generate drafts with engine"]
    D --> E["Editorial and source review"]
    E --> F["Illustrate and export WebP"]
    F --> G["Assemble and validate delivery"]
    C -- "Revise" --> B
```

### What runs where?

```mermaid
flowchart LR
    subgraph CLI["Ruumi Article Engine CLI"]
        A["Ingest and cluster"] --> B["Apply approvals"]
        B --> C["Generate and validate drafts"]
        C --> D["Validate assembled delivery"]
    end
    subgraph EDITOR["Editor and external tools"]
        E["Research and approve ideas"] --> F["Fact-check and review languages"]
        F --> G["Create images with Gemini in Orca"]
        G --> H["Export WebP and assemble ZIP"]
    end
    E --> B
    C --> F
    H --> D
```

The usual Ruumi illustration workflow uses Gemini through Orca, then exports compressed **1520×640 WebP**. These steps are manual and separate from `ruumi-seo`. Nothing is automatically published to a CMS.

## Illustration example

Use the approved article's subject to prepare a distinct scene. For a room-handover article, an operator could enter this prompt in the authorized Gemini chat inside Orca:

```text
Create a wide editorial illustration of a landlord and tenant checking a room
inventory together in a bright Malaysian home. Show house keys, a blank
document and natural gestures. Origami folded felt paper and painterly
brushwork, orange #F74D17 and teal #1D5852 on warm paper. Keep the people
and key objects in the centre for a 1520×640 crop. No text, logos, fake app
interface, government marks or readable identity details.
```

1. Use the authorized existing Orca browser tab and Gemini chat. Follow the user's instructions about tab reuse.
2. Wait for the actual illustration, download the full-size file through the UI and open it to check the scene.
3. Preserve the original outside the delivery package. Crop proportionally, export compressed 1520×640 WebP with a separate image tool, and inspect the result.
4. Add accurate EN/BM/ZH alt text and root-relative image paths to the article. Record provenance and any rights limitations honestly.
5. Assemble the delivery folder and ZIP, then run `validate-delivery`. The validator confirms image decoding and package consistency; it does not create or visually review the image.

See the [full illustration and delivery procedure](docs/WORKFLOW.md#4-gemini-illustrations-through-orca). The prompt is an example, not a command implemented by `ruumi-seo`.

Approved `topic_candidate` and `editorial_notes` are passed to live generation as editorial model input, not enforced policy. See the engineering review for remaining gaps and the CLI guide for delivery validation.

This repository excludes credentials, private keyword datasets, client articles, generated images, and batch logs. Example category UUIDs are synthetic and must not be treated as production CMS categories.
