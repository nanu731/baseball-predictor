# Round 1 — independent baseball forecasting review

Reviewer: `/root/review_baseball_r1`. Source: `571b91990b21d470beecc41612c95c9c75799210`. Date: November 12, 2026. Score and findings preserved without adjustment by the coordinating auditor.

**77/100.** The project delivers a working, transparent research preview with reproducible historical skill. I would not yet approve it as the completed 2027 forecasting product. The strongest evidence supports modest team-level probabilities; operational forecast handling and prospective verification remain incomplete.

| Fixed rubric category | Earned / possible | Assessment |
| --- | ---: | --- |
| Baseball validity and pregame realism | **20/30** | Sensible shrinkage and team-strength signals; conservative timing. The deployed forecast cannot distinguish repeated matchups by date, starter, lineup, roster changes or current-season performance. Its sufficiency for the full objective remains under-demonstrated. |
| Temporal evidence | **23/25** | Chronological folds, frozen selections, separate evaluated parameters and correct feature reconstruction. Historical reconstruction is appropriately distinguished from an actual forecast archive. |
| Predictive utility | **19/25** | Both tracks improve proper scores over home frequency, with useful uncertainty reporting. Stronger deployment-matched comparisons, robustness evidence and prospective performance remain missing. |
| Real product operation | **8/12** | Real hosted schedules, probabilities and both replay tracks work. Status handling and issued-forecast preservation need completion. |
| Transparent limits | **7/8** | Excellent prominent limitation disclosures and honest unavailable states. Some shared methodology copy blurs the two tracks. |
| **Total** | **77/100** | |

I verified 16 core inspected files against the pinned commit and used my own isolated browser context.

The historical results are credible within their stated scope. Independently recomputed scores across all **2,426 unique games per track** were:

| Track | Accuracy | Log loss | Brier |
| --- | ---: | ---: | ---: |
| Daily | 56.3067% | 0.6804941205 | 0.2438442598 |
| Preseason | 56.0594% | 0.6795754264 | 0.2433336900 |

Rebuilt historical features matched every saved feature exactly. Independent logistic calculations matched all saved probabilities and all 870 projected pairings per track within approximately `2.3e-16`. Dataset hashes matched the recorded evidence. The daily model's selected validation log losses were 0.680272 in 2023 and 0.680998 in 2024; preseason's were 0.685274 and 0.685238. This supports a repeatable modest signal, rather than an isolated favorable test result.

## Prioritized findings

1. **P1 — Game status does not govern forecast eligibility.** Evidence: `app.mjs:15`, `app.mjs:24`, `static_schedule.mjs:11` in the pinned release. A controlled response in my isolated browser containing **Cancelled, Postponed, In Progress and Final** games produced four normal probability cards and “4 scheduled games.” All retained the same 54.1% home estimate. The status labels remain visible, but counting cancelled events as scheduled and presenting all states identically creates an avoidable operational error. **Owner:** App & Integration, with Data & Live Feeds. **Fix:** Define status-specific rendering: suppress actionable forecasts for cancelled/postponed events; distinguish an archived preseason estimate from a current forecast once play begins. Preserve game identity through rescheduling. **Acceptance:** Fixture/browser checks for those statuses, reschedules and doubleheaders; no cancelled event counted as an upcoming scheduled game.

2. **P1 — No operational record of issued game forecasts.** Evidence: `MODEL_REPORT.md:237`, `MODEL_RESEARCH.md:66`, `app.mjs:15`. The page joins a mutable schedule with static matchup estimates at viewing time. Existing replay contains reconstructed 2025 estimates, not issued 2027 forecasts. There is no demonstrated record tying a future game to its issuance timestamp, schedule snapshot and model artifact before the outcome. That prevents dependable prospective verification after schedule or model changes. **Owner:** Brain, Data & Live Feeds and App & Integration. **Fix:** Establish a minimal append-only issuance record using existing free infrastructure; a versioned file is sufficient. Include game ID, cutoff, scheduled start, probability and artifact identity, then append results separately. **Acceptance:** A simulated postponement and artifact replacement preserve the original issued record; outcome joining scores the originally issued probability without rewriting it.

3. **P2 — The deployed fixed prior has not demonstrated adequate game-specific usefulness.** Evidence: `train_preseason.py:44`, `train_preseason.py:117`, `MODEL_REPORT.md:184`. Every occurrence of a home/away pairing receives the same probability all season. This is a legitimate conditional preseason estimate, but excludes changes that distinguish individual games. The rolling research model does not solve this deployment gap because its 2027 state is stale. Disclosure deserves credit without establishing sufficiency. **Owner:** Model Lab and Data & Live Feeds. **Fix:** Predeclare how the existing prior will be assessed against a feasible current-information alternative. Prioritize a small, reliably timestamped team-state or starter experiment; do not assume more features help. **Acceptance:** Report coverage, proper scores and calibration on a genuinely untouched later/prospective sample under identical issuance rules. Preserve unsuccessful experiments and do not tune on 2025.

4. **P2 — Evidence is stronger against home frequency than against deployment-matched alternatives.** Evidence: `train_preseason.py:99`, `train_model.py:192`, `MODEL_REPORT.md:161`. Preseason evaluation includes only the constant home-frequency baseline. Reported uncertainty resamples individual dates, while dependence across dates and shortened-season sensitivity remain unresolved. This does not invalidate the reported gain; it limits claims that this is the simplest sufficient baseball forecast. **Owner:** Model Lab. **Fix:** Freeze a follow-up with a simple same-information team-strength comparator and prespecified robustness analyses, including longer time blocks and the unusual 2020 training season. **Acceptance:** Publish paired comparisons and uncertainty without choosing a revised model from the already-opened final test.

5. **P2 — Methodology text does not follow the selected track.** Evidence: `index.html:24`, `app.mjs:17`. Selecting preseason results retains shared text describing the broad algorithm comparison and earlier-completed-game inputs. The preseason experiment actually compared three logistic regularization settings and used previous-full-season aggregates. **Owner:** App & Integration. **Fix:** Make methodology and replay explanations track-specific. **Acceptance:** Switching tracks shows the exact input cutoff and candidate comparison for that track.

My judgments remain grounded in the prepared sources: [Tango's Marcel specification](https://www.tangotiger.net/marcel/) supports taking simple shrunk-history forecasts seriously; [MLB's expected-statistics documentation](https://baseballsavant.mlb.com/expected_statistics) distinguishes observed outcomes from underlying performance; [Gneiting and Raftery](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jasa.pdf) supports proper-score evaluation. None proves that a particular omitted feature would improve this project.

Checks actually run included ten passing model/preseason unit tests, passing static-schedule checks, full feature/probability reconciliation, five deployed-asset hash matches, real eight-game schedule loading, both replay tracks, and controlled status testing. Normal browser fetching was restored and the eight real games returned.

**Recommendation:** retain the clearly labeled public research preview; complete operational issues and further evidence before claiming the full 2027 objective achieved.

Skipped: production-model retraining, exhaustive source re-downloads, accessibility certification and long-running availability checks; no files were edited. Risk: historical gains do not establish 2027 game-day usefulness or prospective reliability.
