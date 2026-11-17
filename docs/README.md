# Documentation

[Project overview and setup](../README.md) · [Codebase map](../CODEBASE.md)

## Start here

| Guide | Contents |
| --- | --- |
| [Models](model.md) | P0, historical daily model and experimental T1; inputs and inference |
| [Evaluation](evaluation.md) | Original 2025 results, development reuse and prospective endpoint |
| [Betting methodology](betting-research.md) | MLB price value, uncertainty, qualification and proposed paper evaluation |
| [Data](data.md) | Source provenance, availability, private inputs and attribution |
| [Operations](operations.md) | Capture, durable publication, recovery and spending controls |
| [Releases](releases.md) | Recorded model, runtime and documentation changes |
| [Design](design.md) | Palette, typography, interaction and accessibility conventions |

## Detailed evidence

- Models: [original results](model-results.md), [daily challenger](daily-challenger-results.md),
  [pitcher/workload research](pitcher-results.md), [input sources](input-research.md),
  [block uncertainty](uncertainty.md), [precision assessment](precision-study.md).
- Sources: [data contract](data-contract.md), [source research](data-research.md),
  [modeling research](modeling-research.md), [pitcher availability](pitcher-data.md),
  [proposed historical transport study](historical-study.md).
- Operation: [deployment boundary](deployment.md), [checkpoint contract](checkpoint.md),
  [recorded hosted checks](operations-evidence.md), [immutable exports](immutable-exports.md).
- Measurement: [benchmark fixtures](benchmark-fixtures.md),
  [transaction rehearsal](transaction-benchmark.md), [hosted results](transaction-results.md),
  [capacity scenarios](capacity.md), [witness profile](witness-validation.md),
  [data rehearsal](data-rehearsal.md).
- [Product scope](product.md) and [season calendar evidence](season-calendar.md).
- Score distributions: [Poisson specification](../RUN_DISTRIBUTION_PLAN.md), [results](../RUN_DISTRIBUTION_REPORT.md),
  [negative-binomial follow-up](../RUN_DISTRIBUTION_R1_PLAN.md), [results](../RUN_DISTRIBUTION_R1_REPORT.md).

Numerical artifacts and append-only ledgers remain in the repository root.
Private source inputs stay in `data/` and `cache/`; they are not website assets.
Historical plan hashes refer to their original committed bytes. A documentation
relocation does not change an experiment or make previously used data untouched.
