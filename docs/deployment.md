# Static deployment

The website is published as allowlisted Cloudflare static assets. The supported
configuration has no Worker script, server-side training, bindings or dynamic
request proxy. `/api/` paths are generated JSON assets, not compute endpoints.
The public origin is [MLB Match Predictor](https://mlbpredictions.happybuddha1008.workers.dev/).

## Export boundary

`build_static.py` validates model, replay, forecast and publication evidence before
building into a temporary directory. Only its explicit public allowlist may be
uploaded. Raw source responses, full internal model state, credentials, Git
metadata and private cache files remain outside the export. Invalid evidence
fails explicitly rather than producing convincing fallback numbers.

The browser fetches schedules directly from MLB. Source failures or changed
browser-access behavior produce an unavailable state. Production headers include
the required content-security, MIME-sniffing, referrer and permissions policies.
Local preview does not emulate Cloudflare header processing or caching.

## Publication and recovery

Use the durable transaction in [operations](operations.md). The operator preserves
captured evidence and the exact source/export intent before external publication,
then verifies actual provider identity, every served file hash and the complete
header contract. The real receipt is persisted before derived evaluation.
The public verification timestamp is an availability upper bound, not an invented
provider publication time.

Immutable rebuilds use full committed source history, even when extracted code
has no `.git` directory. Externally supplied history/source context still requires
full immutable identity and exact byte validation. [Repair record](immutable-exports.md).
A source commit, later intent commit and later receipt commit can differ; recover
the exact source named by the retained intent/receipt rather than the latest branch.

`deploy_static.py` is the low-level uploader, not a substitute for that transaction.
`deploy_app.py` and `worker.mjs` are legacy inspection/regression tools and are not
the supported preview or production deployment. `node dev_app.mjs` previews a
validated public export on loopback without exposing the repository root.

Recorded dry runs, failures, recovery and small-archive deployments are in
[hosted checks](operations-evidence.md) and [release notes](releases.md).
[Capacity scenarios](capacity.md) preserve successful and over-limit cases.
None proves season-long network completion, uptime or 2027 predictive performance.
The private repository and blocking $0 spending controls remain operational
requirements; no paid fallback is configured by this documentation.
