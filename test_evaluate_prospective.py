"""Synthetic lifecycle fixtures only; these records never enter the actual archive."""

import copy
import math
import unittest

from capture_forecasts import event
from evaluate_prospective import P0, T1, evaluate, scores


class ProspectiveTests(unittest.TestCase):
    def setUp(self):
        self.game = {"game_id": "1001", "season": 2027, "official_date": "2027-04-01",
                     "scheduled_start": "2027-04-01T19:00:00Z", "home_team_id": "LAN", "away_team_id": "CHN",
                     "state": "upcoming", "coded_game_state": "S", "start_time_tbd": False,
                     "observed_at": "2027-04-01T12:00:00Z", "source_sha256": "synthetic"}
        self.manifest = {"coverage_scope": "selected_observed_dates", "covered_dates": ["2027-04-01"],
                         "complete_result_dates": [], "source_snapshots": [], "expected_games": [self.game]}
        self.identities = {P0: {"artifact_sha256": "p0", "model_version": "p0"},
                           T1: {"artifact_sha256": "t1", "model_version": "t1"}}
        self.forecasts, self.shadows, self.outcomes, self.observations, self.members = [], [], [], [], []

    def forecast(self, game=None, track=P0, at="2027-04-01T17:00:00Z", p=.6, **changes):
        row = event("forecast", {**(game or self.game), **self.identities[track], "issued_at": at,
                                "recorded_at": at, "source_fetched_at": "2026-11-12T12:00:00Z",
                                "forecast_type": track, "home_win_probability": p, "input_cutoff_at": None,
                                **changes})
        (self.forecasts if track == P0 else self.shadows).append(row)
        return row

    def publish(self, row, at="2027-04-01T17:30:00Z"):
        self.members.append({"forecast_event_id": row["event_id"], "forecast_type": row["forecast_type"],
                             "artifact_sha256": row["artifact_sha256"], "verified_at": at})

    def outcome(self, game=None, home=5, away=3, at="2027-04-01T23:00:00Z"):
        row = event("outcome", {**(game or self.game), "state": "completed", "coded_game_state": "F",
                               "observed_at": at, "recorded_at": at, "home_score": home, "away_score": away,
                               "home_win": None if home == away else int(home > away)})
        self.outcomes.append(row)
        return row

    def run_evaluation(self, at="2027-04-03T12:00:00Z"):
        return evaluate(self.manifest, self.observations, self.outcomes, self.forecasts,
                        self.shadows, self.members, self.identities, at)

    def test_empty_actual_style_archive_has_no_manufactured_scores(self):
        self.publish(self.forecast())
        result = self.run_evaluation("2027-04-01T17:45:00Z")
        self.assertEqual(result["status"], "insufficient_evidence")
        self.assertIsNone(result["p0_available_completed_scores"])
        self.assertEqual(result["paired_scores"], {P0: None, T1: None})
        self.assertIsNone(result["completed_eligible_coverage"][P0]["fraction"])
        self.assertEqual(result["cutoff_passed_coverage"]["eligible_games"], 0)
        self.assertEqual(result["full_season_coverage"], "unknown")

    def test_latest_valid_reschedule_and_corrected_outcome(self):
        old = self.forecast()
        self.publish(old)
        revised = {**self.game, "scheduled_start": "2027-04-01T22:00:00Z",
                   "observed_at": "2027-04-01T18:00:00Z"}
        self.manifest["expected_games"].append(revised)
        new = self.forecast(revised, at="2027-04-01T19:00:00Z", p=.7)
        self.publish(new, "2027-04-01T19:30:00Z")
        self.outcome(revised, at="2027-04-02T01:00:00Z")
        correction = self.outcome(revised, home=2, away=3, at="2027-04-02T03:00:00Z")
        before = copy.deepcopy((self.manifest, self.forecasts, self.outcomes))
        result = self.run_evaluation()
        self.assertEqual(result["games"][0]["selected"][P0]["event_id"], new["event_id"])
        self.assertEqual(result["games"][0]["outcome_event_id"], correction["event_id"])
        self.assertAlmostEqual(result["p0_available_completed_scores"]["log_loss"], -math.log(.3))
        earlier = self.run_evaluation("2027-04-02T02:00:00Z")
        self.assertEqual(earlier["games"][0]["home_win"], 1)
        self.assertEqual(before, (self.manifest, self.forecasts, self.outcomes))

    def test_late_issuance_and_publication_do_not_replace_timely_revision(self):
        first = self.forecast()
        self.publish(first)
        late_public = self.forecast(at="2027-04-01T17:45:00Z")
        self.publish(late_public, "2027-04-01T18:01:00Z")
        late_issue = self.forecast(at="2027-04-01T18:01:00Z")
        self.publish(late_issue, "2027-04-01T18:02:00Z")
        self.outcome()
        result = self.run_evaluation()
        self.assertEqual(result["games"][0]["selected"][P0]["event_id"], first["event_id"])
        self.assertEqual({r["reason"] for r in result["rejected_forecasts"]},
                         {"late_publication", "late_issuance_or_recording"})

    def test_missing_forecast_and_doubleheader_stay_in_denominator(self):
        second = {**self.game, "game_id": "1002"}
        self.manifest["expected_games"].append(second)
        self.outcome()
        self.outcome(second)
        self.publish(self.forecast())
        result = self.run_evaluation()
        self.assertEqual(result["completed_eligible_coverage"]["eligible_games"], 2)
        self.assertEqual(result["completed_eligible_coverage"][P0]["fraction"], .5)
        self.assertEqual(result["p0_available_completed_scores"]["n"], 1)
        self.assertEqual(result["coverage_by"]["team"]["LAN"][P0]["missing_forecasts"], 1)

    def test_paired_scores_require_both_actual_public_records(self):
        baseline = self.forecast()
        self.forecasts.clear()  # The P0 is embedded, not a standalone ledger row.
        shadow = self.forecast(track=T1, p=.8, paired_p0=baseline, input_cutoff_at="2027-04-01T17:00:00Z",
                               intended_cutoff_at="2027-04-01T18:00:00Z", processed_through_date="2027-03-31")
        self.publish(shadow)
        self.outcome()
        self.assertIsNone(self.run_evaluation()["paired_scores"][T1])
        self.publish(baseline)
        result = self.run_evaluation()
        self.assertEqual(result["matched_game_ids"], ["1001"])
        self.assertAlmostEqual(result["paired_scores"][P0]["log_loss"], -math.log(.6))
        self.assertAlmostEqual(result["paired_scores"][T1]["log_loss"], -math.log(.8))

    def test_cancellation_suspension_tie_and_unknown_start_are_explicit(self):
        for state, reason in [("cancelled", "cancelled"), ("postponed", "postponed"),
                              ("suspended", "suspended_or_resumed")]:
            with self.subTest(state=state):
                self.manifest["expected_games"] = [{**self.game, "state": state}]
                result = self.run_evaluation()
                self.assertEqual(result["excluded_games"], {reason: 1})
                self.assertEqual(result["completed_eligible_coverage"]["eligible_games"], 0)
        self.manifest["expected_games"] = [self.game]
        self.outcome(home=3, away=3)
        self.assertEqual(self.run_evaluation()["excluded_games"], {"tie": 1})
        self.outcomes.clear()
        self.manifest["expected_games"] = [{**self.game, "scheduled_start": None}]
        self.assertEqual(self.run_evaluation()["excluded_games"], {"unknown_start": 1})

    def test_identity_future_inputs_and_after_start_are_rejected(self):
        self.publish(self.forecast(source_fetched_at="2027-04-01T17:01:00Z"))
        self.publish(self.forecast(model_version="other"))
        result = self.run_evaluation()
        self.assertEqual({r["reason"] for r in result["rejected_forecasts"]},
                         {"future_input_or_invalid_clock", "wrong_model_identity"})
        self.forecasts.clear()
        self.publish(self.forecast())
        self.observations.append(event("schedule_observation", {**self.game, "state": "started",
                                                                 "recorded_at": "2027-04-01T16:00:00Z"}))
        self.assertEqual(self.run_evaluation()["rejected_forecasts"][0]["reason"], "issued_after_observed_start")

    def test_tampered_event_and_invalid_outcome_fail_closed(self):
        row = self.forecast()
        row["home_win_probability"] = .99
        with self.assertRaisesRegex(ValueError, "identity"):
            self.run_evaluation()
        self.forecasts.clear()
        bad = self.outcome()
        bad["home_win"] = 0
        self.outcomes[:] = [event("outcome", {k: v for k, v in bad.items() if k != "event_id"})]
        with self.assertRaisesRegex(ValueError, "outcome"):
            self.run_evaluation()

    def test_fixed_bin_scores(self):
        result = scores([(1, .8), (0, .2)])
        self.assertAlmostEqual(result["log_loss"], -math.log(.8))
        self.assertAlmostEqual(result["brier"], .04)
        self.assertAlmostEqual(result["ece"], .2)
        self.assertEqual(sum(b["n"] for b in result["calibration_bins"]), 2)
        self.assertEqual(len(result["calibration_bins"]), 10)

    def test_missing_snapshot_game_is_unknown_and_cannot_receive_credit(self):
        self.manifest["expected_games"] = [{**self.game, "missing_from_latest_snapshot": True}]
        self.publish(self.forecast())
        result = self.run_evaluation()
        self.assertEqual(result["unknown_eligibility_game_ids"], ["1001"])
        self.assertEqual(result["archive"]["expected_games"], 1)
        self.assertEqual(result["observed_cohort"]["p0_timely_public_records"], 0)

    def test_rescheduled_id_is_not_permanently_excluded_by_postponement(self):
        self.observations.append(event("schedule_observation", {**self.game, "state": "postponed",
                                                                 "recorded_at": "2027-04-01T14:00:00Z"}))
        self.publish(self.forecast())
        self.outcome()
        self.assertEqual(self.run_evaluation()["completed_eligible_coverage"][P0]["fraction"], 1)


if __name__ == "__main__":
    unittest.main()
