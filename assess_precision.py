"""Predeclared secondary development-only precision study; never fits or promotes a model."""

import hashlib
import json
import math
from pathlib import Path
from frozen_documents import read_frozen_bytes
import subprocess

import numpy as np

from analyze_robustness import DRAWS, PRESERVED, SEED, block_sums, wilson_interval

ROOT = Path(__file__).resolve().parent
INPUT = "reset_development_predictions.json"
INPUT_SHA256 = "d243fa99cc4e5d3f644a76fbb5a8e04a1242e7d447d69f8f15bdc8e8b73af05e"
REPLICATES = 2000
INNOVATION_SEED = 20261113
MEANS = (0.0, -0.001, -0.005)
RHOS = (0.0, 0.5)


def sha256(path):
    return hashlib.sha256(read_frozen_bytes(path, root=ROOT)).hexdigest()


def development_design(rows, year):
    if any(r["season"] not in (2023, 2024) for r in rows):
        raise ValueError("Only 2023/2024 development rows are permitted")
    cohort = sorted((r for r in rows if r["season"] == year), key=lambda r: (r["official_date"], r["game_id"]))[:1000]
    if len(cohort) != 1000 or len({r["game_id"] for r in cohort}) != 1000:
        raise ValueError("Each development cohort needs 1000 distinct games")
    days = np.array([r["official_date"] for r in cohort], dtype="datetime64[D]")
    y = np.array([r["home_win"] for r in cohort])
    t1 = np.array([r["reset_probability"] for r in cohort])
    p0 = np.array([r["preseason_probability"] for r in cohort])
    if (not np.isin(y, [0, 1]).all() or not np.isfinite(t1).all() or not np.isfinite(p0).all()
            or ((t1 <= 0) | (t1 >= 1) | (p0 <= 0) | (p0 >= 1)).any()):
        raise ValueError("Expected binary outcomes and interior finite probabilities")
    difference = -y*np.log(t1) - (1-y)*np.log1p(-t1) + y*np.log(p0) + (1-y)*np.log1p(-p0)
    ids = (days-days.min()).astype(int) // 14
    k = int(ids.max()) + 1
    counts = np.bincount(ids, minlength=k)
    occupied = counts > 0
    if occupied.sum() < 2:
        raise ValueError("Block-variance calibration needs at least two occupied blocks")
    means = np.divide(np.bincount(ids, weights=difference, minlength=k), counts,
                      out=np.zeros(k), where=occupied)
    membership = np.eye(k)[ids]
    sums, n_blocks = block_sums(days, np.column_stack([np.ones(len(days)), membership]), 14)
    valid = sums[:, 0] > 0
    weights = sums[valid, 1:] / sums[valid, :1]
    interval = np.quantile(weights @ means, [.025, .975])
    summary = {"season": year, "n": len(cohort), "first_date": str(days.min()), "last_date": str(days.max()),
               "calendar_blocks": n_blocks, "occupied_blocks": int(occupied.sum()), "games_per_block": counts.tolist(),
               "count_concentration_effective_blocks": float(counts.sum()**2 / np.sum(counts**2)),
               "paired_log_loss_difference": float(difference.mean()), "interval_95": interval.tolist(),
               "interval_width": float(interval[1]-interval[0]), "valid_bootstrap_fraction": float(valid.mean()),
               "calibrated_block_mean_sd": float(np.std(means[occupied], ddof=1)),
               "calibration_note": "Sample SD of a few development block means; parameter uncertainty is not simulated"}
    return summary, counts, weights


def simulation_rate(mask):
    successes, n = int(np.sum(mask)), len(mask)
    rate = successes / n
    return {"count": successes, "replicates": n, "rate": rate,
            "monte_carlo_se": math.sqrt(rate*(1-rate)/n), "wilson_95": wilson_interval(successes, n)}


def conditional_simulation(counts, bootstrap_weights, sigma, year, rho, replicates=REPLICATES):
    """Gaussian block-mean scenarios with fixed counts; not a model of future game outcomes."""
    counts = np.asarray(counts)
    if len(counts) < 2 or counts.sum() <= 0 or sigma < 0 or not math.isfinite(sigma) or not 0 <= rho < 1:
        raise ValueError("Invalid conditional simulation inputs")
    innovations = np.random.default_rng(INNOVATION_SEED + year).standard_normal((replicates, len(counts)))
    z = innovations.copy()
    for j in range(1, len(counts)):
        z[:, j] = rho*z[:, j-1] + math.sqrt(1-rho*rho)*innovations[:, j]
    noise = sigma*z
    point = noise @ (counts/counts.sum())
    lower, upper = np.empty(replicates), np.empty(replicates)
    for start in range(0, replicates, 50):
        stop = min(start+50, replicates)
        bootstrap = noise[start:stop] @ bootstrap_weights.T
        lower[start:stop], upper[start:stop] = np.quantile(bootstrap, [.025, .975], axis=1)
    width = np.quantile(upper-lower, [.05, .5, .95]).tolist()
    return [{"season": year, "rho_assumption": rho, "true_mean_assumption": mu,
             "interval_coverage": simulation_rate((lower <= 0) & (upper >= 0)),
             "negative_interval": simulation_rate(upper + mu < 0),
             "both_log_loss_conditions": simulation_rate((point + mu <= -.001) & (upper + mu < 0)),
             "interval_width_p05_median_p95": width}
            for mu in MEANS]


def report_markdown(result):
    lines = ["# Secondary precision assessment — development information only", "",
        "This study follows the committed `PRECISION_STUDY_PLAN.md`. It does not change the primary endpoint,",
        "supply another promotion attempt, or establish 2027 power or real-world interval coverage.", "",
        "## Observed development analogues", "",
        "Each row uses the first 1,000 saved development games, ordered by date and historical string ID.",
        "Differences are T1 minus P0 log loss. Negative values favor T1.", "",
        "| Year | Date span | Calendar / occupied blocks | Count-effective blocks | Difference | 95% interval | Width | Valid draws |",
        "| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |"]
    for d in result["development_designs"]:
        lo, hi = d["interval_95"]
        lines.append(f'| {d["season"]} | {d["first_date"]}–{d["last_date"]} | {d["calendar_blocks"]} / {d["occupied_blocks"]} | '
                     f'{d["count_concentration_effective_blocks"]:.2f} | {d["paired_log_loss_difference"]:.6f} | '
                     f'[{lo:.6f}, {hi:.6f}] | {d["interval_width"]:.6f} | {d["valid_bootstrap_fraction"]:.1%} |')
    lines += ["", "Ten thousand resamples reuse these same few blocks; they do not create new independent information.",
        "Count-effective blocks summarize unequal game counts only and do not estimate independence.", "",
        "## Conditional simulation scenarios", "",
        "Two thousand Gaussian block-mean replicates per year/dependence scenario; fixed observed block counts.",
        "Marginal block-mean SD is calibrated separately from each development year's occupied blocks.",
        "Rho 0.5 is assumed adjacent-block dependence, not an estimated MLB correlation.",
        "The full JSON includes counts, Monte Carlo SEs and Wilson intervals for all proportions.", "",
        "| Calibration year | Assumed rho | Assumed true difference | Interval coverage (MC 95% interval) | Upper bound < 0 | Both loss conditions (MC 95% interval) | Median interval width |",
        "| --- | ---: | ---: | --- | ---: | --- | ---: |"]
    for s in result["scenarios"]:
        c, b = s["interval_coverage"], s["both_log_loss_conditions"]
        lines.append(f'| {s["season"]} | {s["rho_assumption"]:.1f} | {s["true_mean_assumption"]:.3f} | '
                     f'{c["rate"]:.1%} [{c["wilson_95"][0]:.1%}, {c["wilson_95"][1]:.1%}] | '
                     f'{s["negative_interval"]["rate"]:.1%} | {b["rate"]:.1%} [{b["wilson_95"][0]:.1%}, {b["wilson_95"][1]:.1%}] | '
                     f'{s["interval_width_p05_median_p95"][1]:.6f} |')
    lines += ["", "Both loss conditions means point difference <= -0.001 and interval upper bound < 0.",
        "It omits Brier/ECE, forecast coverage and integrity gates; it is not a full promotion probability.",
        "Monte Carlo intervals describe simulation sampling error conditional on this assumed model and fixed bootstrap draws,",
        "not uncertainty in the development SD estimate or the applicability of Gaussian, stationary block errors to 2027.", "",
        "## Reproduction and limits", "",
        f'Predeclaration commit: `{result["plan_commit"]}`. Input SHA-256: `{INPUT_SHA256}`.',
        f'NumPy {result["numpy_version"]}; 14-day blocks, {DRAWS:,} bootstrap draws, bootstrap seed {SEED};',
        f'innovation seed {INNOVATION_SEED} + season, reused across rho assumptions. Run `python assess_precision.py` in the approved environment.',
        "The JSON records script/plan hashes, all settings and all scenarios, including unfavorable results.",
        "Only the 2023/2024 development prediction file was parsed for statistical inputs. Frozen artifacts were byte-hashed for preservation.",
        "No model was refit and no 2025/2026/2027 outcomes were analyzed. These retrospective development analogues cannot certify future precision.",
        "The actual primary result already reports calendar block count and valid-bootstrap fraction when a paired sample exists;",
        "those unavailable quantities are not fabricated before future data arrives.", ""]
    return "\n".join(lines)


def main():
    plan = ROOT / "PRECISION_STUDY_PLAN.md"
    plan_commit = subprocess.check_output(["git", "log", "--reverse", "--format=%H", "--", plan.name], cwd=ROOT, text=True).splitlines()[0]
    if subprocess.check_output(["git", "show", f"{plan_commit}:{plan.name}"], cwd=ROOT) != read_frozen_bytes(plan, root=ROOT):
        raise ValueError("Predeclared plan differs from its first committed version")
    if sha256(ROOT / INPUT) != INPUT_SHA256:
        raise ValueError("Development input differs from the predeclared hash")
    rows = json.loads((ROOT / INPUT).read_bytes())
    if {r["season"] for r in rows} != {2023, 2024}:
        raise ValueError("Study requires only the two predeclared development years")
    protected = PRESERVED + ["reset_artifact.json", "reset_development.json", INPUT,
                            "reset_exploratory_2025.json", "reset_exploratory_predictions.json"]
    before = {name: sha256(ROOT / name) for name in protected}
    result = {"status": "secondary_development_only_not_primary_evidence", "plan_commit": plan_commit,
              "input_sha256": INPUT_SHA256, "plan_sha256": sha256(plan), "script_sha256": sha256(Path(__file__)),
              "numpy_version": np.__version__, "settings": {"cohort_n":1000, "block_days":14, "bootstrap_draws":DRAWS,
                "bootstrap_seed":SEED, "replicates":REPLICATES, "innovation_seed_base":INNOVATION_SEED,
                "rhos":RHOS, "true_means":MEANS, "batch_size":50}, "development_designs":[], "scenarios":[]}
    for year in (2023, 2024):
        summary, counts, weights = development_design(rows, year)
        result["development_designs"].append(summary)
        for rho in RHOS:
            result["scenarios"].extend(conditional_simulation(counts, weights, summary["calibrated_block_mean_sd"], year, rho))
    if before != {name: sha256(ROOT / name) for name in protected}:
        raise ValueError("Protected evidence changed during the study")
    result["protected_files_unchanged"] = True
    (ROOT / "precision_study.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    (ROOT / "docs/precision-study.md").write_text(report_markdown(result))
    print(json.dumps(result["development_designs"], indent=2))


if __name__ == "__main__":
    main()
