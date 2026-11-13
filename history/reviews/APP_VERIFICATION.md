# App verification — 2026-11-12

Public site: https://mlbpredictions.happybuddha1008.workers.dev/

App & Integration independently loaded the published static site after the Implementation chat's deployment. No Worker script was published by App & Integration. The supported static publishing path is documented in STATIC_DEPLOYMENT.md.

## Observed live behavior

- At 1440px desktop and 390px phone widths, April 1, 2027 displayed eight real MLB scheduled games with derived preseason probabilities. The 2026 input-season notice and missing game-day factors were prominent.
- Unannounced game times displayed “Time to be announced.” Source retrieval time and direct MLB schedule provenance were visible.
- All visible buttons, date input and team selector measured at least 44px in both dimensions at 390px. No horizontal document overflow at 1440px or 390px.
- Preseason Model & results rendered 2,426 evaluated 2025 games, accuracy 56.1%, log loss 0.6796 and Brier score 0.2433, alongside the home-frequency baseline and accuracy interval. These are the rounded published measurements, not future-season promises.
- Daily historical replay loaded March 18, 2025, showing Dodgers at Cubs, the stored pregame probabilities and the 4–1 final result, explicitly labeled retrospective replay. No document overflow at 1024px, 768px or 375px.
- Local app checks passed for date validity, noncurrent forecast gating, team mapping, unknown pitchers, unannounced times, method restrictions, upstream errors and security headers. Browser script syntax check passed.

## Scoped independent craft review

A fresh reviewer inspected the actual desktop/mobile schedule captures in `.impeccable/review/desktop.png` and `mobile.png` and the app source. Disposition: **ship for the supplied schedule craft pass**; no material visual fixes. The selected-tab underline detector warning was judged a false positive. Minor observation: horizontal section navigation partly clips the final tab on narrow phones, although scrolling is supported.

The reviewer did not exercise keyboard/screen-reader behavior or render expanded details, replay, results, errors, loading and empty states. App & Integration's separate checks above do not convert the screenshot review into a broader audit. Implementation records additional functional browser tests in STATIC_DEPLOYMENT.md.

This record does not satisfy or claim completion of the user's five-agent model audit or final three-agent UX gate. Daily game forecasts remain unavailable; preseason estimates omit pitchers, lineups, roster changes and 2027 results. Future MLB feed or CORS changes may make schedules unavailable, with an explicit failure state.
