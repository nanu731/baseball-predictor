# Independent model and release audit — round 3

**Result: 84.0/100. The requested 95/100 gate is not met. Do not start the final UX acceptance gate or declare the full 2027 forecasting objective complete.**

Reviewed November 12, 2026, America/New_York. Exact source: `d76716fca7a7b529d4f44561808c2213d3090875`; separate publication receipt/evidence commit: `d99dc023e9d23fc264f0993c4db51a9fb6b0c9fe`. Site: https://mlbpredictions.happybuddha1008.workers.dev/ . Recorded deployment `2c9afca1-592c-4363-a37a-ec0e1409d12b`, provider version `99ee3ab8-bb7a-4f46-84f7-9e93ca46a4cb`, publication observed at `2026-11-13T01:29:09.458Z`. Exact publication time remains unknown. The manifest is separately retained in `7371f17`; it is not part of the receipt commit.

Five new agents assessed the full objective using independently declared weighted rubrics. Their reports and scores are preserved without changes. **The round was not fully blinded:** permitted technical documents exposed earlier review numbers to some reviewers after rubric declaration. The exact limitation is recorded below; no low score was removed and no replacement reviewer was commissioned to change the result.

## Preserved scores

| Perspective / reviewer | Score / 100 | Full report |
| --- | ---: | --- |
| Baseball forecasting — `review_baseball_r3` | 78 | [Baseball](AUDIT_R3_BASEBALL.md) |
| Statistical evaluation — `review_statistics_r3` | 85 | [Statistics](AUDIT_R3_STATISTICS.md) |
| ML methodology — `review_ml_r3` | 90 | [ML](AUDIT_R3_ML.md) |
| Data and live inference — `review_data_r3` | 81 | [Data](../../AUDIT_R3_DATA.md) |
| Technical release — `review_release_r3` | 86 | [Release](AUDIT_R3_RELEASE.md) |
| **Arithmetic mean** | **84.0** | **420 / 5** |

The coordinator independently checked each category sum, all rubric totals and the unrounded arithmetic mean. All five reports match their reviewer-authored originals byte for byte. All twelve earlier individual reports and round aggregates remain byte-identical to the completed second-round archive. Their original means remain 82.6 and 82.8. Different fresh reviewers chose different weights; numerical differences between rounds are not calibrated measurements of improvement. Scores concern project quality, not prediction accuracy.

Every reviewer recommends continued access to the honestly limited preseason research product and prospective collection, while withholding full-objective completion and T1 promotion. This is not a request to invent future outcomes or add model complexity merely to obtain a higher score.

## Independence and research limits

All reviewer contexts were fresh. Each sent its own strict rubric before release inspection. Prompts supplied neither prior grades nor the target score, and supplied no other reviewer's findings. Reviewers performed primary-source research using the requested workflows; unavailable Exa/Firecrawl tools were replaced with available web, Context7 and first-party sources, as disclosed in the individual reports.

The reading packet was insufficiently isolated from coordination prose:

- **Baseball:** after rubric declaration, permitted `RESET_MODEL_REPORT.md:7,12` and `MODEL_RESET_PLAN.md:138` exposed the 95-point target and earlier 82.6 aggregate. The reviewer explicitly confirmed exposure and cannot guarantee zero subconscious influence.
- **Statistics:** the first methodology read, after rubric declaration, exposed the same target and aggregate in those same passages. The reviewer confirmed that strict blindness cannot be claimed.
- **ML:** after rubric declaration, `README.md:9–12` exposed both earlier means and the target; `MODEL_RESET_PLAN.md:138` also mentioned the target. The reviewer did not follow the linked prior reports.
- **Data:** reports no exposure to numerical earlier grades or the target. It saw nonnumeric references to earlier review and outstanding acceptance in technical data/operation documents.
- **Release:** after rubric declaration and most inspections, `OPERATIONS_RUNBOOK.md:123` exposed the numerical target. It reports no earlier-score exposure or reading of historical audit reports.

All report that the exposed numbers were not used to set their scores. That assertion is preserved, but absence of influence cannot be independently proved. Fresh contexts, fixed independent rubrics and no score negotiation remain demonstrated; complete numerical blindness does not. The coordinator requested exposure clarification only, never score revision. A later review should use a neutral technical reading packet with coordination/score passages excluded while retaining unmodified pinned source for verification. This round is preserved rather than silently replaced.

## What this release now demonstrates

- The coordinator rebuilt all **19 export files** and matched the manifest. All **18 served assets** matched live bytes and exact required security headers at entry and again after all five reports, at **2026-11-13T01:54:52.773Z**, with no failures. API cache headers also matched. Sample private paths returned 404. The release reviewer independently rebuilt the export and checked all live assets; the data reviewer checked four live assets. See [release evidence](AUDIT_RELEASE_R3.md).
- The protocol lock is genuinely published. Its hash is `59fadc23f6941efb3c8f2c7a9b8011f609e283694972756ab9ff0fd29d84259a`; all 25 bound file hashes match recorded source `53329a24c704058e79ce3de0e17aaf03399ce9d3`. The first retained qualifying observation is `2026-11-13T01:24:39.545Z`. Its existence does not establish future endpoint success.
- GitHub job logs independently corroborate actual final publication, a staged retained-intent recovery and an actual outside-window refusal with no durable state change. Unit-test copies of similar messages were kept separate from actual operator-step observations. These are short hosted trials, not a real production outage or an operating season.
- Original predictions and metrics reproduce. Original 2025 P0/daily log losses remain **0.679575/0.680494** versus constant-home-frequency **0.689776**, on **2,426 games**. The ML reviewer independently reproduced both original fits/refits, all T1 saved development predictions and exported initialization vectors. Data independently rehashed/reparsed all eleven retained historical archives and verified the 30-team set. No demonstrated original-model leakage or numerical inference mismatch was found in inspected scope.
- All eleven original plans, selections, model artifacts, metrics and replay files still match `76963ac` byte for byte. T1 remains unpromoted and its reused-year evidence is correctly exploratory. The hypothetical benefit cannot be converted into fresh validation by another review.
- Actual public evidence remains **five P0 forecasts, zero T1 forecasts and zero outcomes**. The prospective report says `insufficient_evidence` / `awaiting_fixed_cutoff`. This is honest and appropriate before actual collection/outcomes.
- Exact-pin regression result is **124 passed / 126 Python tests, two failures**, plus **all five JavaScript test scripts passing**. Earlier all-tests-pass claims do not apply to this operational pin. Initial archive-only test errors were resolved by using an actual detached Git checkout; the two remaining failures are reproducible on that checkout.

The baseball, statistics and ML reviewers could not independently access the live site with their chosen HTTP tools and correctly limited their claims to source/export/receipt evidence. The coordinator, data reviewer and release reviewer used isolated browsers successfully. HTTP-client access failures were not presented as a site outage.

## Executable acceptance checklist

References below use the reviewed source. Owners should reproduce the stated trigger, make the smallest complete change and preserve original evidence. Audit made no implementation edits. Changes to files bound by the actual protocol lock require explicit protocol-aware review; do not silently invalidate or rewrite the lock.

### 1. P2 — Reject unknown historical franchise identifiers

**Owners:** Data and Model Lab. **Evidence:** data F2; `fetch_data.py:123–126`, `train_model.py:69–102`.

`parse_season` accepts a syntactically valid unknown identifier such as `ZZZ`, and feature construction creates default team state for it. The actual frozen dataset passes its hash and expected-team checks; this is a future-ingestion boundary defect, not evidence that published scores are corrupted.

**Acceptance:** a targeted fixture rejects `ZZZ` after explicit alias handling; approved OAK→ATH normalization and raw game identities remain valid. Check the shared training boundary. Existing historical archive hashes, retained counts and frozen model outputs remain unchanged; do not silently rebuild the opened evaluation.

### 2. P2 — Repair the two exact-pin regression failures and validate the release candidate fully

**Owner:** Technical release. **Evidence:** release F1 and coordinator checks; `test_build_static.py:56`, `test_shadow_export.py:77`.

The export allowlist test omits the published `api/prospective-lock.json`. The empty-shadow fixture assumes a Git archive has no data directory, but the actual operational source includes seeded private input data.

**Acceptance:** retain the intended privacy/allowlist assertions while distinguishing source-only and operational fixtures; explicitly cover the authorized public lock. Run the complete applicable Python suite and five JavaScript scripts against the exact candidate and record its SHA. The hosted operator's sixteen checks alone do not establish a green full release suite. Expensive validation need not run on every collection attempt.

### 3. P2 — Measure the real season-scale validation/operation path

**Owners:** Technical release and Data. **Evidence:** release F2; `test_export_size.py:13–34`, `capture_shadow.py:96–130,233–295`, workflow ten-minute limit.

The 2,400-record size fixture mocks ledger reading and shadow validation. It proves serialized size, not execution of the nonempty integrity/state/evaluation path within the hosted time and free-minute limits. No actual timeout was observed.

**Acceptance:** an explicitly synthetic isolated late-season archive includes valid prior-date witnesses, revisions and receipts and exercises real integrity checks without mocking them. Measure the transaction's non-network stages on comparable hosted hardware: duration, peak memory, output size and projected scheduled runner minutes. Exercise a near-timeout failure and durable-intent recovery. Show adequate margin or make only a measured necessary correction. Never publish fixture forecasts or count them as actual history.

### 4. P2 — Define and rehearse discovery of older source corrections

**Owners:** Operations and Data. **Evidence:** data F3; `operate.py:129–146`, `OPERATIONS_RUNBOOK.md:75–79`.

Routine collection retries missing/incomplete dates and yesterday; older already-complete dates are not revisited. Append-only correction support does not itself discover a new source correction. This limitation is disclosed; no actual missed correction was demonstrated.

**Acceptance:** assign and exercise a bounded $0 reconciliation process, manual if sufficient. An older-date synthetic correction is discovered through that process, appends evidence, affects only later as-observed state and preserves original issued forecasts. State the remaining discovery window. Preserve the fixed primary cutoff/checkpoint and audit later changes without granting another primary analysis attempt.

### 5. P2 — Document endpoint precision separately from mechanical gate conformance

**Owner:** Model Lab and independent statistical reviewers. **Evidence:** statistics and ML; `prospective_endpoint.py:139–182`, `analyze_robustness.py:32–44`.

The analogous first 1,000 games in already-used 2025 data occupy seven fortnightly blocks. This is not a forecast of the 2027 block count. Ten thousand bootstrap draws do not create additional independent information; power or nominal interval coverage for the proposed small improvement is not established.

**Acceptance:** preserve the locked primary analysis. Record actual block count, valid draws, paired sample, sparse calibration bins and assumptions at the endpoint. A prespecified precision/simulation assessment may use development information, with secondary sensitivity analysis clearly separate. Do not change thresholds, choose a favorable later cohort or rerun the primary endpoint after seeing outcomes. A numerical pass remains eligibility for independent review, never automatic promotion.

### 6. P2/P3 — Align model evidence, operating labels and lock documentation

**Owners:** App and Operations. **Evidence:** baseball evidence-view finding; release F3; statistics stale-contract finding.

- Current cards use P0, while `index.html:24` defaults evidence to the historical daily model. **Acceptance:** first evidence navigation from P0 shows P0's evaluation and input years, while retaining explicit access to daily research evidence.
- Capture-mode/UI descriptions are permanently manual despite configured future scheduling (`build_static.py:89`, `capture_shadow.py:303`, `app.mjs:145,150,183`). **Acceptance:** distinguish configured scheduling from actual observed attempts, successful publication and stopped/unavailable status. A synthetic scheduled attempt exercises truthful mode/time metadata; the real pre-2027 site still discloses that actual 2027 operation has not occurred. Do not expose the private journal or infer health from configuration alone.
- `PROSPECTIVE_CHECKPOINT_CONTRACT.md:4` says no actual lock exists. **Acceptance:** distinguish the genuinely published lock from the still-future checkpoint and reference the recorded lock/receipt without inventing exact publication time.

## Evidence limits that cannot be closed by immediate code edits

The historical baseline demonstrates modest probability skill in its original test season. It does not demonstrate reliable future calibration or 2027 game-day coverage. P0 is fixed by prior-season pairing; roster/pitcher/current-season changes do not update it. This limitation earns differing independent reviewer deductions but is not permission to add unsupported factors or retune the opened holdout.

Actual timely public P0/T1 pairs, independent expected-game denominators, outcomes, corrections and missingness must accumulate through genuine 2027 operation. Apply the frozen endpoint once at its fixed cutoff, retain unfavorable or insufficient-evidence results, and keep T1 unpromoted unless supported by the specified evidence and independent review. Historical date-granular source reconstruction cannot be retroactively turned into timestamp-perfect live observations.

The credential-free audit did not independently inspect current billing controls or token permissions. Existing operating documentation and observed short runs are useful but do not establish sustained free-capacity sufficiency. No quota was exhausted and no real production outage was forced. Full assistive-technology, cross-browser and penetration testing also remain outside these bounded reviews.

## Preservation and handoff

All five individual reports were committed before this consolidation. Audit changed reports only; it did not edit runtime, train/promote models, deploy, dispatch workflows, alter billing or start UX scoring. The live release stayed byte-identical through final verification.

Owners may address the executable checks and provide exact commits plus controlled acceptance evidence. Preserve all three rounds and the actual protocol lock. Rechecking fixes is distinct from commissioning another full scored round; no further round has been launched. Remaining future-performance evidence cannot be supplied by repeatedly reviewing unchanged artifacts.

Direct outgoing chat routing remains unavailable under the earlier approval rejection pending direct authorization; this local report is the coordinator-readable handoff and does not claim external messages were delivered.
