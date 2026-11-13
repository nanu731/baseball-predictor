# Unpublished R2 remediation candidate

Checked November 12, 2026. Production publication remains on hold. These checks do not replace independent review or change the retained R2 scores.

## Integrated behavior

- Schedule totals must reconcile to unique game IDs. Start-time expiration and tab activation remove current pregame claims after the cutoff, including when refresh fails.
- Each forecast retains its earliest independently reconstructed public membership when unrelated observations or outcomes change later archives.
- Export validation recomputes inference and historical metrics from the preserved inputs. Browser evidence and selected-date archive bytes must match the validated release hashes.
- Publication verification reconstructs the supplied immutable source, checks every public asset and exact required headers, and distinguishes the active provider deployment ID from its version ID. It uses Node's built-in HTTP client; browser installation is unnecessary for scheduled publication.
- `publish_assets(assets, wrangler, dry_run=False)` publishes the already validated supplied directory using static assets only and returns publisher output. It does not rebuild between publication intent and upload.
- Empty T1 remains explicitly unpromoted and not ready. Public export includes the actual read-only prospective report: five P0 forecasts, zero T1 forecasts, zero outcomes, null prospective scores, and unresolved operational policy locks.

## Size and privacy

The homepage contains summaries and hashes for date archives. Full P0, T1, membership, publication and prospective reports remain separate downloads. T1 exposes witness-ledger identity and count, never repeated private witness lists or raw state. Receipts add only newly verified forecast memberships.

Clearly synthetic serialization tests cover 2,400 shadow forecasts with 200 witnesses each, and 2,400 P0 games with five observations per game and an outcome. Full JSON stays below the 20 MB guard; the 162 selected-date partitions stay below 512 KB. These are size/privacy fixtures, not real issuance or settlement evidence. The current homepage evidence is approximately 169 KB and has a 512 KB export guard. No synthetic fixture enters a real ledger.

## Verification

- 18 Python export, empty-shadow, size/privacy, membership and numerical validation checks passed.
- Node schedule, app, public-contract and publication-verifier checks passed, including wrong source/version/traffic/headers and unavailable or changed HTTP responses.
- Full static browser and adversarial browser suites passed against the unpublished local export: direct MLB schedule with eight games, both 2,426-game replay tracks, both held-out result views, request races, failed refresh, empty schedules, team filtering and mobile overflow.
- Focused browser checks passed for clock expiration, activation failure, incomplete schedule rejection, evidence mutations, and preservation of original forecast membership after an unrelated observation changes.
- Original frozen plans, model selections, artifacts, metrics and replay files remain byte-identical to the original evidence. The input validator also checks all 11 preserved hashes.

No production deployment or receipt was appended by this remediation. No new model was fitted, no T1 forecast was invented, and no future uptime or real 2027 settlement is established. Independent integrated review and the existing release gates remain outstanding.

## Optional public lock integration

After the approved Council decision, the exporter accepts an optional committed `prospective_lock.json`. Model Lab's shared policy/source validator checks it before its exact bytes are copied to `/api/prospective-lock.json`; an absent lock creates no file. The public receipt retains that route's hash and requires recorded time no later than first public verification, before `2027-01-01T00:00:00Z`. Later releases may retain the unchanged lock only when the shared validator independently establishes its pre-deadline receipt from the reconstructed source. The existing immutable release reconstruction binds those bytes to the publication source and active deployment. Temporary synthetic tests cover absence, exact copying, changed source rejection, altered bytes and both timing boundaries. No real lock or private primary checkpoint was created or exported.
