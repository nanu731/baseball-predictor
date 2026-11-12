# Targeted QA — unpublished candidate 2d51d7c

November 12, 2026. Candidate: `2d51d7cd25272877a826ee6f42e8e0dbf9aa71e3`. Preview: `http://127.0.0.1:8914/`. This is bounded independent read-only QA requested by Implementation. It is not a production verification, complete workflow review, fresh audit round or final UX gate. The release hold remains active. No source, model, ledger, deployment or account configuration was changed.

## Observed checks

- The homepage evidence was 168,691 bytes and omitted full P0/T1 archive arrays. Resource inspection showed the selected-date archive loading independently. The April 1 partition's SHA-256 matched the summary manifest exactly: `f6e8318442f1e93544dfe2e6c8dbe7487432ca133dac0c4f8b609ee104ec0242`.
- The actual schedule displayed eight games, five recorded preseason estimates and three unrecorded previews. Coverage was explicitly manual, not an automated daily service. A recorded card distinguished recording time from its original verified-public-membership time.
- Both result tracks displayed evaluation fit through 2024 separately from deployment refit through 2025. Daily deployment state cutoff and preseason 2026 input season remained distinct. Methods and replay downloads followed the selected track.
- Each game card visibly stated that home means designated home, and that neutral-site and venue-specific advantages are not adjusted. Unknown pitchers stayed unannounced.
- The prospective summary retained five actual P0 forecast records, zero T1 records and zero outcome records. Paired scores were null, status was insufficient evidence, promotion was false and missing operational policy locks were disclosed. The UI described T1 as experimental, unpromoted and not ready, with zero real shadow records; reused 2025 results were labeled development evidence.
- At 375px, results had no horizontal document overflow and the evaluation/refit labels and zero-outcome prospective text remained present.
- Controlled cutoff/focus failure: after advancing only the page's test clock just beyond a known game start and making refresh fail, the page showed zero cards and zero probability elements, with explicit schedule-unavailable status. Restoring the real clock/fetch and refreshing recovered eight games and the correct five-record/three-preview summary.
- Controlled date-archive mutation: adding one whitespace byte to the valid archive response caused hash rejection, zero cards and an explicit validated-release mismatch. Restoring the response and refreshing recovered eight games. The real exported archive was never modified.
- The selected-date data retained five per-record memberships, each with the original verification time `2026-11-12T18:54:53.229Z`. This check observes retained identities/timestamps; it does not independently reconstruct the complete historical membership chain.

The candidate's tracked app, HTML, exporter, public contract and schedule source were unchanged from the stated commit when checked. No broad test suite was rerun on unchanged inputs.

## Limits and next boundary

No immutable 18-file rebuild, production publication, workflow execution, permissions/budget verification, full screen-reader/browser matrix or real 2027 settlement was performed by this check. Implementation's separate checks remain separate evidence. Controlled clock/network/response overrides were restored. Integrated workflow freeze and fresh independent review remain outstanding before release; this QA supplies no review score or release approval.
