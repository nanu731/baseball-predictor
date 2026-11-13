"""Post-evaluation diagnostics from frozen predictions; never fits a model."""
import hashlib
import json
import math
from pathlib import Path
from frozen_documents import read_frozen_bytes

import numpy as np

DRAWS = 10000
SEED = 20261112
TRACK_FILES = {"daily": "holdout_predictions.json", "preseason": "preseason_holdout_predictions.json"}
PRESERVED = ["MODEL_PLAN.md", "MODEL_PRESEASON_PLAN.md", "model_selection.json", "preseason_selection.json",
             "model_metrics.json", "preseason_metrics.json", "model_artifact.json", "preseason_artifact.json",
             "holdout_predictions.csv", *TRACK_FILES.values()]


def sha256(path):
    return hashlib.sha256(read_frozen_bytes(path)).hexdigest()


def wilson_interval(wins, n):
    if n <= 0 or not 0 <= wins <= n:
        raise ValueError("Wilson interval requires valid success and sample counts")
    z = 1.959963984540054
    proportion = wins / n
    denominator = 1 + z * z / n
    center = (proportion + z * z / (2 * n)) / denominator
    half_width = z * math.sqrt(proportion * (1 - proportion) / n + z * z / (4 * n * n)) / denominator
    return [max(0.0, center - half_width), min(1.0, center + half_width)]


def block_sums(dates, values, block_days, draws=DRAWS):
    """Resample complete calendar blocks, preserving paired row contributions."""
    days = np.asarray(dates, dtype="datetime64[D]")
    values = np.asarray(values, dtype=float)
    if len(days) == 0 or values.ndim != 2 or len(days) != len(values) or not np.isfinite(values).all() or np.isnat(days).any():
        raise ValueError("Expected nonempty finite rows with valid dates")
    if block_days <= 0 or draws <= 0:
        raise ValueError("Block length and draw count must be positive")
    ids = (days - days.min()).astype(int) // block_days
    n_blocks = int(ids.max()) + 1
    grouped = np.vstack([np.bincount(ids, weights=column, minlength=n_blocks) for column in values.T]).T
    weights = np.random.default_rng(SEED).multinomial(n_blocks, np.full(n_blocks, 1 / n_blocks), size=draws)
    return weights @ grouped, n_blocks


def analyze_track(rows):
    if not rows or len({row["game_id"] for row in rows}) != len(rows):
        raise ValueError("Replay must have unique nonempty games")
    y = np.array([row["home_win"] for row in rows], dtype=float)
    p = np.array([row["home_win_probability"] for row in rows], dtype=float)
    baseline = np.array([row["baseline_home_probability"] for row in rows], dtype=float)
    if not np.isfinite(np.concatenate([y, p, baseline])).all() or not np.isin(y, [0, 1]).all() or ((p <= 0) | (p >= 1) | (baseline <= 0) | (baseline >= 1)).any():
        raise ValueError("Expected binary outcomes and finite interior probabilities")
    dates = np.array([row["official_date"] for row in rows])
    loss = -(y * np.log(p) + (1 - y) * np.log1p(-p))
    base_loss = -(y * np.log(baseline) + (1 - y) * np.log1p(-baseline))
    brier, base_brier = (y - p) ** 2, (y - baseline) ** 2
    names = ["log_loss", "brier", "accuracy", "log_loss_difference_vs_baseline", "brier_difference_vs_baseline"]
    values = np.column_stack([np.ones(len(y)), loss, brier, (p >= .5) == y, loss - base_loss, brier - base_brier])
    bin_ids = np.minimum((p * 10).astype(int), 9)
    occupied = sorted(set(bin_ids))
    for bin_id in occupied:
        member = bin_ids == bin_id
        values = np.column_stack([values, member, y * member, p * member])
    result = dict(n=len(y), first_date=str(min(dates)), last_date=str(max(dates)),
                  point_estimates=dict(zip(names, values[:, 1:6].mean(axis=0).tolist())), blocks={}, monthly=[],
                  leave_one_month_out=[], calibration=[])
    for block_days in [7, 14]:
        sums, count = block_sums(dates, values, block_days)
        valid = sums[:, 0] > 0
        limits = np.quantile(sums[valid, 1:6] / sums[valid, :1], [.025, .975], axis=0)
        result["blocks"][str(block_days)] = dict(n_blocks=count, interval_method="percentile block bootstrap",
                         valid_bootstrap_fraction=float(valid.mean()),
                         intervals_95={name: limits[:, i].tolist() for i, name in enumerate(names)})
        if block_days == 14:
            for index, bin_id in enumerate(occupied):
                mask = bin_ids == bin_id
                n, wins = int(mask.sum()), int(y[mask].sum())
                start = 6 + 3 * index
                nonempty = sums[:, start] > 0
                gaps = (sums[nonempty, start + 1] - sums[nonempty, start + 2]) / sums[nonempty, start]
                result["calibration"].append(dict(lower=int(bin_id) / 10, upper=(int(bin_id) + 1) / 10,
                    n=n, mean_probability=float(p[mask].mean()), observed_home_win_rate=wins / n,
                    wilson_95=wilson_interval(wins, n), block_gap_95=np.quantile(gaps, [.025, .975]).tolist() if len(gaps) else None,
                    valid_bootstrap_fraction=float(nonempty.mean()), sparse=n < 100))
    months = np.array([day[:7] for day in dates])
    for month in sorted(set(months)):
        for target, mask in [("monthly", months == month), ("leave_one_month_out", months != month)]:
            if mask.any():
                result[target].append(dict(month=str(month), n=int(mask.sum()),
                    log_loss_difference_vs_baseline=float((loss - base_loss)[mask].mean()),
                    brier_difference_vs_baseline=float((brier - base_brier)[mask].mean())))
    return result


def markdown_report(result):
    text = """# Post-evaluation robustness supplement

These are descriptive analyses of the already-opened 2025 predictions. No model
was trained, selected, recalibrated or replaced. Original metrics and artifacts
remain unchanged. Negative paired loss differences favor the model over the
training home-frequency baseline. Both tracks contain the same 2,426 games.

## Weekly and fortnightly uncertainty

Nonoverlapping calendar blocks begin on the first eligible date, 2025-03-18.
The last partial block is retained. Resample complete blocks with replacement,
10,000 draws, seed 20261112, and divide summed losses by summed game counts.
Intervals are percentile 95% bootstrap intervals, not future-season guarantees.

| Track | Calendar days/block | Blocks | Paired log-loss difference 95% | Paired Brier difference 95% |
| --- | ---: | ---: | --- | --- |
"""
    for name, track in result["tracks"].items():
        for days, block in track["blocks"].items():
            ll = block["intervals_95"]["log_loss_difference_vs_baseline"]
            br = block["intervals_95"]["brier_difference_vs_baseline"]
            text += f"| {name} | {days} | {block['n_blocks']} | [{ll[0]:.6f}, {ll[1]:.6f}] | [{br[0]:.6f}, {br[1]:.6f}] |\n"
    text += """
These broader blocks preserve more schedule dependence than individual-date
resampling. The small number of fortnightly blocks limits precision; neither
method estimates year-to-year, roster-change or model-selection uncertainty.
No model promotion is decided from these intervals.

## Monthly baseline comparisons

| Track | Month | Games | Model-minus-baseline log loss | Model-minus-baseline Brier | Log-loss difference excluding month |
| --- | --- | ---: | ---: | ---: | ---: |
"""
    for name, track in result["tracks"].items():
        omitted = {row["month"]: row for row in track["leave_one_month_out"]}
        for month in track["monthly"]:
            text += f"| {name} | {month['month']} | {month['n']} | {month['log_loss_difference_vs_baseline']:.6f} | {month['brier_difference_vs_baseline']:.6f} | {omitted[month['month']]['log_loss_difference_vs_baseline']:.6f} |\n"
    text += """
## Calibration uncertainty

Wilson intervals approximate independent binomial outcomes within each fixed
probability bin. Baseball outcomes are dependent, so these are reference
intervals, not dependence-adjusted guarantees. The accompanying fortnightly
bootstrap interval describes the observed-minus-mean-predicted gap; resamples
with no games in that bin are excluded and their valid fraction is reported.
A gap above zero indicates underprediction of home wins within that bin.
Sparse bins (<100 games) cannot support precise calibration conclusions.

| Track | Bin | Games | Predicted | Observed | Observed Wilson 95% | Gap block 95% | Valid draws | Sparse |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: | --- |
"""
    for name, track in result["tracks"].items():
        for b in track["calibration"]:
            lo, hi = b["wilson_95"]
            gap = b["block_gap_95"]
            gap_text = f"[{gap[0]:.1%}, {gap[1]:.1%}]" if gap else "unavailable"
            text += f"| {name} | {b['lower']:.0%}–{b['upper']:.0%} | {b['n']} | {b['mean_probability']:.1%} | {b['observed_home_win_rate']:.1%} | [{lo:.1%}, {hi:.1%}] | {gap_text} | {b['valid_bootstrap_fraction']:.1%} | {'yes' if b['sparse'] else 'no'} |\n"
    text += """
The original fixed bins and forecasts were retained. No reliability curve was
used to adjust probabilities. JSON also includes log-loss, Brier and accuracy
block intervals, exact point estimates, source hashes and the preserved-artifact
checksums. Run `.venv/bin/python analyze_robustness.py` to reproduce these files.

Checks cover hand-computable calendar grouping, paired-identical forecasts,
determinism, interval/count validity and rejection of malformed replay rows.
This supplement does not perform 2020 training sensitivity, fit challengers,
validate pitcher availability or establish prospective 2027 performance.
"""
    return text


def main():
    before = {path: sha256(path) for path in PRESERVED}
    result = dict(analysis_type="post_evaluation_descriptive", evaluated_season=2025,
                  settings=dict(draws=DRAWS, seed=SEED, calendar_block_days=[7, 14],
                                anchoring="first eligible game date", interval="percentile 95%",
                                wilson_assumption="independent binomial approximation",
                                calibration_gap="observed minus mean predicted", sparse_bin_threshold=100),
                  source_hashes={path: before[path] for path in TRACK_FILES.values()},
                  preserved_artifact_hashes=before, code_sha256=sha256(__file__),
                  tracks={name: analyze_track(json.loads(Path(path).read_text())) for name, path in TRACK_FILES.items()})
    if {path: sha256(path) for path in PRESERVED} != before:
        raise RuntimeError("Frozen source artifacts changed during analysis")
    Path("robustness_metrics.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    Path("docs/uncertainty.md").write_text(markdown_report(result))
    print("Wrote supplementary diagnostics; all frozen artifacts unchanged.")


if __name__ == "__main__":
    main()
