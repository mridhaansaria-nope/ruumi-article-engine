# H-1054 Two Articles v3: Internal Revision and Review Notes

**Internal only — do not publish.**

- Date: 2026-12-26
- Model label: `opencode/deepseek-v4.1-flash-free` (direct OpenCode session draft; **not** an automated `DahlProvider` / `ruumi-seo marketing` normal Writer run)
- Source notes SHA-256 (bundled with machine paths relativized/sanitized): `2057303b6e6a112f50ef99beb2c5d5a78d6489c0068f16153e1cdbf5698fc25a`

## 0. MAYA AI Calibration-Pass Review Record

MAYA evaluated both exact v3 snapshots using persona `independent_editorial_reviewer`, the H-1054 rubric, and the Planner evidence ledger (Orca request `msg_f17133ce0925`, reply `msg_7ff4b595c177`). All six locale versions achieved **AI calibration pass only** (**not release-ready**):

| Deliverable | Public copy path | SHA-256 | EN | BM Malaysia | ZH-MY Simplified | Status |
|---|---|---|---:|---:|---:|---|
| Move-in inventory PAS v3 | [`move-in-inventory-pas-v3/public-articles.md`](move-in-inventory-pas-v3/public-articles.md) | `d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec` | 4.00 | 3.85 | 4.00 | AI calibration pass; not release-ready |
| Rental total-cost ABT v3 | [`rental-total-cost-abt-v3/public-articles.md`](rental-total-cost-abt-v3/public-articles.md) | `8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b` | 4.15 | 4.00 | 4.00 | AI calibration pass; not release-ready |

- **Move-in inventory PAS v3:** `HS03` closed after aligning toilet flush check instructions, `Rental Agreement` local labels, and the sample inventory row table. Confirmation of receipt is separated from agreement with contents.
- **Rental total-cost ABT v3:** `HS02` closed after replacing generalizations with conditional conclusions. MAYA verified that a `RM80` commute ties under Rapid Bulanan with Unit B utilities at `RM205`, and a `RM25` commute ties under My50 with Unit B utilities at `RM160` (all scenario numbers are hypothetical).
- **Open release gates (not release-ready):** `HS07` manual human fact-check, final source and CMS preview checks, native BM/ZH-MY sign-off, evidence ledger bound to the final digest, fixed 2-of-3 independent voting, and Publisher authorization remain open.

## 1. Purpose and boundary

These notes accompany two versioned v3 deliverables bundled for H-1054 reference:

- [`move-in-inventory-pas-v3/public-articles.md`](move-in-inventory-pas-v3/public-articles.md) (PAS, move-in inventory checklist, EN/BM/ZH-MY Markdown; copied byte-for-byte from `h1054-move-in-inventory-articles-deepseek-v3.md`)
- [`rental-total-cost-abt-v3/public-articles.md`](rental-total-cost-abt-v3/public-articles.md) (ABT, equal-rent total-cost comparison, EN/BM/ZH-MY Markdown; copied byte-for-byte from `h1054-rental-total-cost-articles-deepseek-v3.md`)

The v3 files were authored directly in the configured OpenCode session model (`opencode/deepseek-v4.1-flash-free`) and produced from the external local Planner draft `h1054-two-briefs-planner-output.json` (not bundled in this repository). No live provider or automated `DahlProvider` Writer API call was made. No new web source was checked for v3: the evidence ledgers, official reference URLs, and dated 2026-12-26 source checks are inherited from the local Planner briefs. The official sources support the mechanisms and named pass prices; all other amounts remain explicit hypothetical assumptions.

Old and concurrent deliverables were preserved untouched: the v3 files were created as new versioned paths, not by replacing any earlier version.

This file records editorial calculations, revision checks, and MAYA's AI calibration-pass references. It is not legal or financial advice, human fact-check sign-off, or publication approval.

## 2. Requested revisions applied

### 2.1 Move-in inventory PAS v3

- BM step 3 now asks the reader to press the toilet flush/valve (`tekan pam tandas untuk memastikan ia berfungsi`) instead of the earlier soil-test wording.
- The official product label `Rental Agreement` is retained while explained locally: BM step 1 uses `Rental Agreement (Perjanjian Sewa)` and ZH step 1 uses `Rental Agreement（租房合约）`.
- The BM sofa stain example is polished with `noda` and `penyandang` wording in the scenario, table, and notes.
- The ZH title is polished to `马来西亚租房入住物品清单：十步检查与记录指南`.
- Step 6 in EN, BM, and ZH sends meter readings only if the relevant provider or landlord asks for them.
- A `Sample inventory row` / `Contoh baris inventori` / `物品清单填写示例` table is added in all three locales, with the sofa example, quantity `1`, and photo reference `IMG-A`.
- Step 9, the sample acknowledgment message, and the common-mistakes list in all three locales distinguish confirmation of receipt from agreement with the contents.

### 2.2 Rental total-cost ABT v3

- The generalizations `usually`, `biasanya`, and `通常` are removed. The car bullet now states a conditional conclusion: additional car ownership costs beyond the parking already inside Unit B's RM240 estimate are extra ownership costs, and any positive extra amount raises Unit B's total above RM2,445 and leaves Unit A cheaper unless another assumption offsets it. Parking is not counted twice.
- Scope is stated in EN, BM, and ZH: the comparison covers four monthly costs only (advertised rent, electricity, water, and commute), with the same tenancy term and occupant count and no other verified differences. Internet, insurance, moving costs, tenancy fees, and upfront cash sit outside the table totals.
- The arithmetic section states that annual figures are constant-cost 12-month projections (`RM260 x 12 = RM3,120`; Rapid Bulanan gap `RM160` projects to `RM1,920`), not inflation or price-change forecasts. It also states that travel passes are quoted for 30-day cycles, not calendar months, and that a calendar year of pass renewals does not equal twelve exact monthly cycles.
- The electricity assumption, decision-step 2, and limitations bullets state that the average base tariff is not an effective tariff or a bill.
- The break-even section adds the threshold formula and keeps the v2 break-even arithmetic, including the new hypothetical My50 sensitivity with Unit B utilities of RM160 and a RM25 commute tie.
- The Quick answer, Rapid Bulanan paragraph, and Bottom line in all three locales align with the constant-cost 12-month projection wording.

## 3. Editorial calculations

These are editorial derivations from the hypothetical amounts in the worked example. They are not official statistics, market quotes, legal rules, or financial advice, and no official source states these results.

### 3.1 General threshold formula

Let:

- `NonRent_A` = Unit A's monthly non-rent costs (electricity + water + commute A)
- `Utilities_B` = Unit B's monthly utilities (electricity + water)
- `Commute_B` = Unit B's monthly commute
- Both units have the same advertised rent `R`.

Total A is `R + NonRent_A`; Total B is `R + Utilities_B + Commute_B`. Setting the totals equal gives:

`Commute threshold B = non-rent A - utilities B`

If `Commute_B` is below that threshold, Unit B is cheaper; above it, Unit A is cheaper; at the threshold the totals tie. The formula assumes all other amounts stay unchanged.

### 3.2 Base My50 arithmetic and impossible threshold

Using the v2 amounts:

- Unit A non-rent: `RM50 + RM110 + RM25 = RM185`
- Unit B non-rent: `RM240 + RM170 + RM35 = RM445`
- Monthly gap: `RM445 - RM185 = RM260`, so Unit B must cut more than RM260 a month to win.
- Unit B utilities: `RM170 + RM35 = RM205`
- Threshold with My50: `RM185 - RM205 = -RM20`

Because commuting costs cannot be negative, no commuting cost can make Unit B tie or win under these assumptions. Unit B's utilities alone already exceed Unit A's full non-rent total by RM20. This preserves the v2 conclusion that cutting commuting costs alone cannot bring Unit B below RM185.

### 3.3 Rapid Bulanan sensitivity

Replacing My50 with Rapid Bulanan at RM150 raises Unit A's non-rent costs to `RM150 + RM110 + RM25 = RM285` (RM100 more). With Unit B utilities unchanged at RM205:

- Threshold: `RM285 - RM205 = RM80`
- Check: at a RM80 commute, Unit B non-rent is `RM205 + RM80 = RM285`, so both totals are `RM2,000 + RM285 = RM2,285`.
- From the assumed RM240 commute, Unit B needs a cut of more than `RM240 - RM80 = RM160`.

This preserves the v2 break-even arithmetic and direction.

### 3.4 New hypothetical My50 sensitivity with Unit B utilities of RM160

This is a separate what-if replacing Unit B's assumed utilities with RM160 while keeping Unit A on My50:

- Unit A non-rent stays `RM185`.
- Threshold: `RM185 - RM160 = RM25`
- At a RM25 commute, Unit B non-rent is `RM160 + RM25 = RM185`, so both totals are `RM2,000 + RM185 = RM2,185` and tie.
- Above RM25, Unit A is cheaper; below RM25, Unit B is cheaper.

The RM160 utility amount is a hypothetical sensitivity, not a quote or a replacement for the main RM170 electricity and RM35 water assumptions.

### 3.5 Conditional extra-car-cost reasoning

Unit B's RM240 commute estimate already contains fuel, tolls, and parking. Buying a car for Unit B therefore adds non-parking ownership costs such as loan repayments, insurance, maintenance, road tax, and depreciation on top of the existing RM2,445 total. Parking is already inside RM240 and must not be added again. Under the main My50 assumptions, any positive additional ownership cost raises Unit B's total above RM2,445 while Unit A remains at RM2,185; the result can change only if another assumption offsets the change. This replaces the earlier unsupported `usually` generalization.

### 3.6 Constant-cost projection and 30-day pass cycle

The annual figures in the article are monthly-difference projections, not measured annual bills:

- Base monthly gap `RM260 x 12 = RM3,120`.
- Rapid Bulanan gap `RM160 x 12 = RM1,920`.
- These hold only if every monthly amount stays constant for 12 months; inflation, rent revisions, and pass price changes are not modelled.
- My50 is quoted for 30 days, so pass renewals are on 30-day cycles rather than calendar months. A full calendar year is 365 days, or `365 / 30 = 12.1667` 30-day cycles, not exactly 12 cycles. The article therefore labels the annual figures as constant-cost monthly x 12 projections and does not claim an exact annual pass-cycle total.

## 4. Deliverable hashes and package metadata

### 4.1 New v3 deliverables

| Source filename | Bundled public path | Bytes | SHA-256 |
|---|---|---:|---|
| `h1054-move-in-inventory-articles-deepseek-v3.md` | [`move-in-inventory-pas-v3/public-articles.md`](move-in-inventory-pas-v3/public-articles.md) | 23677 | `d0c49e9b0d0190a42395a1835f64f31b5856667f2c122f40d3486692a03ec0ec` |
| `h1054-rental-total-cost-articles-deepseek-v3.md` | [`rental-total-cost-abt-v3/public-articles.md`](rental-total-cost-abt-v3/public-articles.md) | 35165 | `8cd71ee7db5c10a70394c799b2accf99018b7ff4ec53db7402636953f7e0853b` |

- Move-in v3 package: `pkg-251b2a225432`, package digest `251b2a2254320c1831a39ff8787a3c2bc0760f89a384a87a484f2321bcb29582`, formula `PAS`.
- Rental v3 package: `pkg-a976ae439587`, package digest `a976ae43958736b4d0b20f57c574f63dda99e38352a632a2a5df87c048f30ef2`, formula `ABT`.
- Both packages recorded generation metadata `provider: article_override`, `model: null`, `origin: article_override`, `estimated_cost_usd: 0.0` because they were validated with `write_marketing_package(brief, article_override=...)`; they are not claimed as automated provider generations.

### 4.2 Earlier external files observed unchanged at authoring time

| External draft file (not bundled unless listed separately) | SHA-256 |
|---|---|
| `h1054-move-in-inventory-articles-deepseek.md` | `0a4bea24eb61ec3d471f4b3d3797463ee0a7b3288b00bea76d4f6685d620380f` |
| `h1054-rental-total-cost-articles-deepseek.md` | `8bc91e9451026f23bef1f007e00b6518c40e7db6e544ab5da64c9a29d9794f47` |
| `h1054-rental-total-cost-articles-deepseek-v2.md` | `805f29c76fd5cfacfb94d220031796c38f8baf013963b11cc5a069b0d9816289` |
| `h1054-two-briefs-planner-output.json` | `ba004bc22ba08a5a2af242e4e5c882090bd8febac4bfdb2b1ba918c09153cfe0` |
| `h1054-two-briefs-writer-test-report.md` | `ffa1f44dd17df6f40fa832ee82df791a3e50cd021ffb2dfcc51c34f6a9337c08` |
| `h1054-two-articles-summary.md` | `a2da8cf658ec0d3b8b69175bf549e34f915f4fd2c52d4c2189020ec78ef766a6` |

## 5. Automated validation results

Validation ran via external temporary offline scripts and JSON outputs (not bundled in this repository) against the exact v3 file bytes above:

- Move-in v3: `validate_article` passed (`engine_contract_valid: True`, error `None`); `inspect_editorial_draft` `automated_checks_clean: True`, `hard_stops: []`, `warnings: []`, `has_cross_locale_conflict: False`, `has_unverified_material_claim: False`; evidence ledger valid with 4 entries and no issues; EN/BM/ZH each have 10 numbered steps, 2 URLs, identical URL sets, and identical numeric token sets (`1`), and both expected Ruumi links (`https://ruumi.com.my/user-guide`, `https://ruumi.com.my/property`) are verified with no missing or unregistered Ruumi links.
- Rental v3: `validate_article` passed (`engine_contract_valid: True`, error `None`); `inspect_editorial_draft` `automated_checks_clean: True`, `hard_stops: []`, `warnings: []`, `has_cross_locale_conflict: False`, `has_unverified_material_claim: False`; evidence ledger valid with 8 entries and no issues; EN/BM/ZH each have 5 numbered steps, 6 unique URLs, identical URL sets, and identical numeric token sets (30 distinct tokens), and the expected Ruumi link (`https://ruumi.com.my/property`) is verified with no missing or unregistered Ruumi links.
- Grep check confirmed no `usually`, `biasanya`, or `通常` remains in the rental v3 file, and no em/en dash characters are present in either v3 article.

These automated preliminary checks and MAYA's AI calibration-pass reassessment do **not** constitute native-language sign-off, human factual sign-off (`HS07`), independent 2-of-3 release voting, publication approval, or deployment.
