import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from capture_forecasts import (LEDGERS, artifact_probabilities, digest, encoded, load_artifact,
                               read_ledger, record_snapshot, schedule_games)
from fetch_data import MLB_TEAM_IDS


def game(game_id=1001, status="Scheduled", code="S", start="2027-04-01T17:00:00Z"):
    abstract = ("Live" if code in {"I", "M", "T", "U"} or status == "Warmup" else
                "Preview" if code in {"S", "P"} else "Other" if code == "X" else "Final")
    return {"gamePk": game_id, "season": "2027", "officialDate": "2027-04-01", "gameType": "R",
            "gameDate": start, "status": {"detailedState": status, "codedGameState": code,
                                           "abstractGameState": abstract, "statusCode": "PW" if status == "Warmup" else code,
                                           "startTimeTBD": False},
            "teams": {"home": {"team": {"id": 119}}, "away": {"team": {"id": 112}}}}


def payload(*games):
    return encoded({"totalGames": len({g.get("gamePk") for g in games}),
                    "dates": [{"date": "2027-04-01", "games": list(games)}]})


def artifact(probability=0.6, version="fixture-v1"):
    teams = list(MLB_TEAM_IDS.values())
    return {"projection_status": "preseason_prior", "input_season": 2026, "target_season": 2027,
            "model_version": version, "source_fetched_at": "2026-11-12T17:09:56+00:00",
            "source_sha256": "a" * 64,
            "preseason_matchups": [{"home_team_id": h, "away_team_id": a, "home_win_probability": probability}
                                   for h in teams for a in teams if h != a]}


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.model = artifact()

    def capture(self, data, at="2026-11-12T20:00:00+00:00", model=None, selected_date="2027-04-01"):
        model = model or self.model
        identity = {"artifact_sha256": digest(encoded(model)), "artifact_git_commit": "b" * 40,
                    "artifact_git_path": "preseason_artifact.json"}
        return record_snapshot(data, selected_date, model, identity, at,
                               self.root, self.root / "cache")

    def rows(self, kind):
        return read_ledger(self.root / LEDGERS[kind], kind)

    def test_lifecycle_revisions_and_outcomes_never_rewrite_forecasts(self):
        scheduled = game()
        self.capture(payload(scheduled))
        original_bytes = (self.root / LEDGERS["forecast"]).read_bytes()
        original = self.rows("forecast")[0]
        self.assertEqual(original["issued_at"], "2026-11-12T20:00:00+00:00")
        self.assertIsNone(original["input_cutoff_at"])
        self.assertEqual(self.capture(payload(scheduled), "2026-11-13T20:00:00Z")["added"],
                         {"forecast": 0, "schedule_observation": 0, "outcome": 0})
        postponed = game(status="Postponed", code="D")
        self.capture(payload(postponed), "2026-11-14T20:00:00Z")
        self.assertEqual((self.root / LEDGERS["forecast"]).read_bytes(), original_bytes)
        scheduled["gameDate"] = "2027-04-01T19:00:00Z"
        self.capture(payload(scheduled), "2026-11-15T20:00:00Z")
        self.capture(payload(scheduled), "2026-11-16T20:00:00Z", artifact(0.7, "fixture-v2"))
        self.assertEqual(len(self.rows("forecast")), 3)
        self.assertEqual(self.rows("forecast")[0], original)
        self.assertTrue((self.root / LEDGERS["forecast"]).read_bytes().startswith(original_bytes))
        started = game(status="In Progress", code="I", start=scheduled["gameDate"])
        self.capture(payload(started), "2027-04-01T19:05:00Z")
        final = game(status="Final", code="F", start=scheduled["gameDate"])
        final["teams"]["home"]["score"], final["teams"]["away"]["score"] = 5, 3
        self.capture(payload(final), "2027-04-01T22:00:00Z")
        first_outcome = self.rows("outcome")[0]
        final["teams"]["home"]["score"] = 6
        self.capture(payload(final), "2027-04-02T00:00:00Z")
        self.assertEqual(len(self.rows("forecast")), 3)
        self.assertEqual(len(self.rows("outcome")), 2)
        self.assertEqual(self.rows("outcome")[0], first_outcome)
        self.assertEqual(first_outcome["home_win"], 1)

    def test_closed_tbd_unknown_and_past_start_cannot_issue(self):
        variants = [game(1001, "Cancelled", "C"), game(1002, "Postponed", "D"),
                    game(1003, "Suspended: Rain", "I"), game(1004, "In Progress", "I"),
                    game(1005, "Unknown", "X"), game(1006), game(1007)]
        variants[-2]["status"]["startTimeTBD"] = True
        variants[-1]["status"]["startTimeTBD"] = True
        self.capture(payload(*variants))
        self.assertEqual(self.rows("forecast"), [])
        self.assertEqual(len(self.rows("schedule_observation")), 7)
        self.capture(payload(game(1008)), "2027-04-01T17:00:00Z")
        self.assertEqual(self.rows("forecast"), [])
        # Once a game has started, a later erroneous Scheduled state cannot issue it anew.
        self.capture(payload(game(1004, start="2027-04-01T23:00:00Z")), "2027-04-01T18:00:00Z")
        self.assertEqual(self.rows("forecast"), [])

    def test_final_capture_does_not_backfill_a_forecast(self):
        final = game(status="Final", code="F")
        final["teams"]["home"]["score"], final["teams"]["away"]["score"] = 3, 3
        self.capture(payload(final), "2027-04-01T22:00:00Z")
        self.assertEqual(self.rows("forecast"), [])
        self.assertIsNone(self.rows("outcome")[0]["home_win"])

    def test_invalid_identity_and_conflicts_fail_before_append(self):
        self.capture(payload(game()))
        before = {name: (self.root / name).read_bytes() for name in LEDGERS.values()}
        invalid = []
        for key, value in [("gamePk", None), ("gameType", "S"), ("season", "2026"),
                           ("officialDate", "2026-04-01"), ("gameDate", "2027-04-01T17:00:00")]:
            changed = game()
            changed[key] = value
            invalid.append(payload(changed))
        invalid.extend([encoded({"dates": [{}]}), payload(game(), game(start="2027-04-01T18:00:00Z"))])
        for content in invalid:
            with self.subTest(content=content), self.assertRaises((ValueError, KeyError, TypeError)):
                self.capture(content)
            self.assertEqual({name: (self.root / name).read_bytes() for name in LEDGERS.values()}, before)

    def test_exact_duplicates_and_doubleheaders(self):
        games = schedule_games(json.loads(payload(game(), game(), game(1002))), "2027-04-01")
        self.assertEqual([g["game_id"] for g in games], [1001, 1002])

    def test_partial_schedule_counts_fail_before_any_append(self):
        self.capture(payload(game()))
        before = {name: (self.root / name).read_bytes() for name in LEDGERS.values()}
        missing = json.loads(payload(game()))
        missing["totalGames"] = 2
        duplicate_count = json.loads(payload(game(), game()))
        duplicate_count["totalGames"] = 2
        bad_day_count = json.loads(payload(game()))
        bad_day_count["dates"][0]["totalGames"] = 2
        for body in [{"totalGames": 8, "dates": []}, {"dates": []},
                     {"totalGames": True, "dates": []}, {"totalGames": -1, "dates": []},
                     missing, duplicate_count, bad_day_count]:
            with self.subTest(body=body), self.assertRaisesRegex(ValueError, "totalGames"):
                self.capture(encoded(body))
            self.assertEqual({name: (self.root / name).read_bytes() for name in LEDGERS.values()}, before)
        zero = self.capture(encoded({"totalGames": 0, "dates": []}))
        self.assertTrue(all(count == 0 for count in zero["added"].values()))

    def test_unrelated_start_year_and_bad_tbd_timestamp_fail_before_append(self):
        self.capture(payload(game()))
        before = {name: (self.root / name).read_bytes() for name in LEDGERS.values()}
        for start, tbd in [("2028-04-01T17:00:00Z", False), ("2028-04-01T17:00:00Z", True),
                           ("2027-04-05T17:00:00Z", False), (None, True),
                           ("2027-04-01 17:00:00+00:00", False)]:
            changed = game(1002, start=start)
            changed["status"]["startTimeTBD"] = tbd
            with self.subTest(start=start, tbd=tbd), self.assertRaisesRegex(ValueError, "[Ss]cheduled start"):
                self.capture(payload(changed), "2027-04-02T12:00:00Z")
            self.assertEqual({name: (self.root / name).read_bytes() for name in LEDGERS.values()}, before)

    def test_reason_suffixes_warmup_and_resumed_games_do_not_issue(self):
        cases = [game(1010, "Cancelled: Rain", "C"), game(1011, "Postponed: Rain", "D"),
                 game(1012, "Warmup", "P"), game(1013, "Suspended: Rain", "T"),
                 game(1014, "Suspended: About to Resume", "U"), game(1015)]
        cases[-1]["resumedFrom"] = "2027-04-01T17:00:00Z"
        self.capture(payload(*cases))
        self.assertEqual(self.rows("forecast"), [])
        self.assertEqual([row["state"] for row in self.rows("schedule_observation")],
                         ["cancelled", "postponed", "started", "suspended", "suspended", "suspended"])
        final = game(1016, "Completed Early: Rain", "F")
        final["teams"]["home"]["score"], final["teams"]["away"]["score"] = 5, 3
        self.capture(payload(final), "2027-04-01T22:00:00Z")
        self.assertEqual(self.rows("outcome")[0]["state"], "completed")

    def test_official_date_may_precede_utc_night_game_date(self):
        self.capture(payload(game(start="2027-04-02T02:10:00Z")), "2027-04-01T20:00:00Z")
        forecast = self.rows("forecast")[0]
        self.assertEqual(forecast["official_date"], "2027-04-01")
        self.assertEqual(forecast["scheduled_start"], "2027-04-02T02:10:00+00:00")

    def test_new_official_date_and_later_cancellation_preserve_original(self):
        self.capture(payload(game()))
        original = self.rows("forecast")[0]
        changed = game(start="2027-04-02T17:00:00Z")
        changed["officialDate"] = "2027-04-02"
        data = encoded({"totalGames": 1, "dates": [{"date": "2027-04-02", "games": [changed]}]})
        self.capture(data, "2026-11-13T20:00:00Z", selected_date="2027-04-02")
        forecasts = self.rows("forecast")
        self.assertEqual([row["official_date"] for row in forecasts], ["2027-04-01", "2027-04-02"])
        self.assertEqual(forecasts[0], original)
        changed["status"].update(detailedState="Cancelled: Rain", codedGameState="C",
                                 abstractGameState="Final", statusCode="CR")
        data = encoded({"totalGames": 1, "dates": [{"date": "2027-04-02", "games": [changed]}]})
        self.capture(data, "2026-11-14T20:00:00Z", selected_date="2027-04-02")
        self.assertEqual(self.rows("forecast"), forecasts)
        self.assertEqual(self.rows("schedule_observation")[-1]["state"], "cancelled")

    def test_bad_artifact_or_torn_ledger_fails_closed(self):
        bad = copy.deepcopy(self.model)
        bad["preseason_matchups"][0]["home_win_probability"] = float("nan")
        with self.assertRaises(ValueError):
            artifact_probabilities(bad)
        self.capture(payload(game()))
        with (self.root / LEDGERS["forecast"]).open("ab") as ledger:
            ledger.write(b'{"partial":')
        with self.assertRaisesRegex(ValueError, "Incomplete ledger"):
            self.capture(payload(game(1002)))

    def test_local_clock_and_future_outcomes_are_rejected(self):
        self.capture(payload(game()))
        with self.assertRaisesRegex(ValueError, "local clock"):
            self.capture(payload(game(1002)), "2026-11-12T19:00:00Z")
        final = game(status="Final", code="F")
        final["teams"]["home"]["score"], final["teams"]["away"]["score"] = 5, 3
        with self.assertRaisesRegex(ValueError, "future game"):
            self.capture(payload(final))

    def test_artifact_must_match_its_committed_bytes(self):
        content = encoded(self.model)
        (self.root / "preseason_artifact.json").write_bytes(content)
        with patch("capture_forecasts.subprocess.check_output", side_effect=["b" * 40, content]):
            loaded, identity = load_artifact(self.root)
        self.assertEqual(loaded, self.model)
        self.assertEqual(identity["artifact_sha256"], digest(content))
        with patch("capture_forecasts.subprocess.check_output", side_effect=["b" * 40, b"old model"]):
            with self.assertRaisesRegex(ValueError, "unchanged, committed"):
                load_artifact(self.root)

    def test_immutable_artifact_context_pins_source_and_original_artifact_commit(self):
        history, snapshot = self.root / "history", self.root / "snapshot"
        history.mkdir()
        snapshot.mkdir()
        def git(*args):
            return subprocess.check_output(["git", "-c", "user.name=Synthetic Test", "-c",
                "user.email=synthetic@example.invalid", "-c", "commit.gpgsign=false", *args],
                cwd=history, stderr=subprocess.PIPE, text=True).strip()
        git("init", "-q")
        path = "preseason_artifact.json"
        content = encoded(self.model)
        (history / path).write_bytes(content)
        git("add", path)
        git("commit", "-qm", "Record synthetic artifact")
        artifact_commit = git("rev-parse", "HEAD")
        (history / "source-marker").write_text("synthetic source revision")
        git("add", "source-marker")
        git("commit", "-qm", "Record synthetic source revision")
        source = git("rev-parse", "HEAD")
        (history / path).write_bytes(encoded(artifact(.7)))
        git("commit", "-qam", "Change later synthetic artifact")
        (snapshot / path).write_bytes(content)
        context = {"MLB_HISTORY_REPOSITORY": str(history), "MLB_SOURCE_COMMIT": source}
        with patch.dict(os.environ, context):
            loaded, identity = load_artifact(snapshot)
            self.assertEqual(loaded, self.model)
            self.assertEqual(identity["artifact_git_commit"], artifact_commit)
            self.assertNotEqual(identity["artifact_git_commit"], source)
            (snapshot / path).write_bytes((history / path).read_bytes())
            with self.assertRaisesRegex(ValueError, "unchanged, committed"):
                load_artifact(snapshot)
        (snapshot / path).write_bytes(content)
        for overrides in ({"MLB_SOURCE_COMMIT": ""}, {"MLB_HISTORY_REPOSITORY": ""},
                          {"MLB_SOURCE_COMMIT": "HEAD"}, {"MLB_SOURCE_COMMIT": "a" * 41},
                          {"MLB_SOURCE_COMMIT": "0" * 40}, {"MLB_HISTORY_REPOSITORY": str(snapshot)}):
            with self.subTest(overrides=overrides), patch.dict(os.environ, {**context, **overrides}):
                with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                    load_artifact(snapshot)


if __name__ == "__main__":
    unittest.main()
