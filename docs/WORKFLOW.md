# Production workflow: keyword CSV to delivery ZIP

This is the operator/agent procedure used for editorial batches. Several steps are manual and are not implemented by the engine. Verify actual artifacts before reporting a step as complete.

## 1. Select keywords and approve the brief

1. Read the actual keyword CSV and retain row provenance. Do not invent search volumes.
2. When required by the brief, primary and supporting keywords must exist in that CSV. Remove noise, irrelevant locations and mismatched intent.
3. Inspect search intent. Do not turn a property-listing query into landlord advice just to fill a quota.
4. Check previous articles for duplicate topics and overlapping intent.
5. Present candidates with primary keyword, proposed title, audience, category, format, reader problem and differentiator.
6. Vary formats: checklist, FAQ, communication template, worked example, troubleshooting, scenario or SOP. Label fictional scenarios as hypothetical, not customer stories.
7. Obtain user approval before paid generation. A target article count does not justify filler.

Audience, topic category and article format are separate dimensions. Suggested category concepts include Rental Income Strategy; Marketing and Listings; Property Operations; Tenant Management; Professional Agent Practice. These are proposals, not verified CMS categories.

## 2. Prepare the batch and generate articles

Store private batch data under `runs/<batch>/`:

```text
briefs.json
approved.csv
allowlist.json
output/checkpoint.jsonl
output/articles.json
```

Follow the [CLI guide](CLI.md). Generate articles through the SEO engine; **use Gemini only for illustrations**. Record provider, model and retry limits without credentials. Do not run two workers against the same output directory or browser tab.

Approved `editorial_notes` and `topic_candidate` reach live generation as editorial model input. They are untrusted content, not an enforcement boundary; verify generated scope and all safety constraints explicitly.

When delegating, provide the exact batch directory, scope, output contract and secret-handling restrictions. A subagent's final message or harness `completed` status does not prove engine success. Inspect checkpoints and files. If a worker goes off-task, stop delegation without duplicating work.

## 3. Mandatory editorial review

- Ensure complete, equivalent English, Malay and Chinese versions. Whitespace word counts cannot fairly compare Chinese and English.
- Keep the primary keyword intact in the source-language title and slug; use natural equivalents elsewhere. Avoid keyword stuffing and repeated slug tokens.
- Align title, H1, excerpt and metadata. Write concise meta titles rather than slicing through words. Make descriptions article-specific.
- Remove internal comments such as “the engine draft was wrong” from public copy.
- Recalculate every number independently. Distinguish repair reserves from building service charges and preserve assumptions between scenarios.
- Verify tax, legal and professional-fee claims using current official sources. Check effective dates. Separate contractual terms, mandatory rules and operational advice.
- Safety takes priority over spending approval. Gas/electrical hazards are not routine. Never advise unsafe DIY work or waiting for a landlord during immediate danger.
- Do not assume a particular tribunal handles all tenancy disputes.
- KYC is not a financial or criminal background check. Do not invent product capabilities, testimonials, rankings or guaranteed results.
- Address applicant-data minimization, purpose, appropriate consent, restricted access and retention.
- Review Malay/Chinese phrasing, missing sections and replacement characters such as `�`.

Starting sources: Ruumi `/user-guide`, `/faq`, `/price-estimate`; LHDN for stamp duty; LPPEH for agent practice/fees; PDP for privacy; BOMBA for safety. A homepage URL is not evidence for a specific claim. Record the exact page, review date and supported claim. Place links in relevant sections, not generic footers. Do not invent public URLs for unpublished drafts.

## 4. Gemini illustrations through Orca

1. Use the Orca executable selected by the session environment. Bare `orca` on Linux may launch a screen reader. Load the current CLI guide and browser reference from the actual executable.
2. List tabs, identify the authorized signed-in Gemini tab and take a snapshot. Never trust stale page IDs or element references from a handoff.
3. Generate one illustration per article, reused across locales. Gemini is for images only.
4. Ruumi art direction: editorial full scene, origami folded felt paper and painterly brushwork; orange `#F74D17`, coral `#FF6D47`, teal `#1D5852`, pale teal `#E7EEED`, warm paper. Check current brand guidelines before production.
5. No headlines, copy, category labels, logos, fake government marks, readable identity data or fabricated app interfaces. Avoid small objects pasted into a cover template.
6. Request landscape composition with faces and important objects safely positioned for a 1520×640 crop.
7. Wait for a real image. Capacity errors, text responses and thinking indicators are not image results.
8. Download full size through the UI. Confirm the file exists, open it and match it to the prompt before naming it.
9. Preserve originals outside delivery. Record prompt, time, article mapping, downloaded file and available origin evidence without exposing private account/session information.
10. Do not switch image providers without user approval, close user tabs or interact with unrelated conversations.

Example prompt:

> Editorial full-scene illustration of a landlord and tenant reviewing a room inventory in a bright Malaysian home. Folded paper and painterly orange and teal on warm paper. Wide landscape, faces and key objects safely centred for a panoramic crop. No text, logos or fake app interface.

## 5. WebP compression and visual checks

Use a separate image-processing tool; this is not an engine CLI feature. The delivery validator requires the optional Pillow extra (`python -m pip install -e '.[delivery]'`) to decode WebP files.

- Crop proportionally to **1520×640** without stretching. Inspect faces and important objects individually.
- Export compressed WebP; quality around 80 is a starting point, not a universal setting. Inspect artifacts and avoid unnecessary repeated lossy encoding.
- Decode every final image and verify format, dimensions and frame count. Remove sensitive metadata and record SHA-256 hashes.
- Match the scene to the article and write accurate localized alt text.
- Compare original/final sizes. State whether savings include resizing as well as compression.
- Decoder and visual checks do not prove copyright clearance, Gemini origin or absolute safety. Never fabricate provenance.

## 6. Delivery structure

```text
delivery/
  articles.json          # full article array, not summary metadata
  articles/12.json       # one full article per file
  images/12.webp
  manifest.json
  image-review.json
  README.md
```

Article image extension:

```json
{
  "image": {
    "path": "images/12.webp",
    "paths": {"en": "images/12.webp", "bm": "images/12.webp", "zh": "images/12.webp"},
    "alt": {"en": "Describe the actual scene", "bm": "Describe the actual scene in Malay", "zh": "Describe the actual scene in Chinese"},
    "width": 1520,
    "height": 640
  }
}
```

Resolve all image paths from the package root, including references inside individual JSON files. If the actual file is `12-1520x640.webp`, use that filename everywhere.

The manifest records article IDs, CSV keyword provenance, category/draft status, source URLs and verification results, engine/local-edit provenance, image provenance, editorial limits and hashes. Do not leave sources `null` while claiming verification. Extracting a URL from text is not the same as visiting it.

Describe local edits honestly. Passing local validation is **not** a successful generation event. Never manufacture a `completed` checkpoint to conceal provider failure.

## 7. Final delivery gates

- Article count matches the approved brief; IDs are unique and ordered; failed events are excluded.
- Primary/supporting keywords match the CSV, including Chinese phrases.
- Each article has three complete locales and correct contract fields; individual files match the combined array.
- Run engine validation on copies without the image extension.
- Metadata is meaningful and untruncated; remove broken characters and internal editorial comments.
- Verify every image path, decode each image and inspect its crop.
- Build the ZIP from an explicit final-file allowlist, not an unrestricted recursive folder inclusion.
- Run `PYTHONPATH=src python3 -m ruumi_seo_engine validate-delivery PACKAGE_DIR DELIVERY.zip ALLOWLIST.json EXPECTED_FILES.json --expected-count N` to check package/ZIP consistency, contracts, paths and decoded images. It runs `ZipFile.testzip()` and reads archive members. It does not verify source claims, copyright, image origin or visual quality.
- Exclude keys, tokens, checkpoints, failed outputs, identity data and private files from the ZIP and repository.
- Map synthetic categories before production CMS import. Never publish automatically.

Deliver concrete evidence: ZIP path, article/locale/image counts, file sizes, checks actually performed and remaining limits. Never say “everything is safe” solely because the archive opens.
