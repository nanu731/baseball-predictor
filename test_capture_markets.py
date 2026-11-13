"""Synthetic quotes and clocks only; no provider credentials or network calls."""
import copy
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import urllib.error

import capture_markets as markets
from capture_forecasts import encoded, read_ledger, schedule_games
from test_capture_forecasts import game, payload


class Clock(datetime):
    current = datetime(2027, 4, 1, 12, tzinfo=timezone.utc)

    @classmethod
    def now(cls, tz=None):
        return cls.current.astimezone(tz or timezone.utc)


def odds(identity="synthetic-game", start="2027-04-01T23:59:00Z"):
    updated = Clock.current.isoformat()
    return {"id": identity, "sport_key": "baseball_mlb", "home_team": "Los Angeles Dodgers",
        "away_team": "Chicago Cubs", "commence_time": start,
        "bookmakers": [{"key": "draftkings", "title": "DraftKings", "markets": [
            {"key": "h2h", "last_update": updated, "outcomes": [
                {"name": "Los Angeles Dodgers", "price": -120}, {"name": "Chicago Cubs", "price": 110}]},
            {"key": "spreads", "last_update": updated, "outcomes": [
                {"name": "Los Angeles Dodgers", "point": -1.5, "price": 150},
                {"name": "Chicago Cubs", "point": 1.5, "price": -160}]},
            {"key": "totals", "last_update": updated, "outcomes": [
                {"name": "Over", "point": 8.5, "price": -110}, {"name": "Under", "point": 8.5, "price": -105}]}]}]}


def add_book(source, key, title):
    book = copy.deepcopy(source["bookmakers"][0])
    book.update(key=key, title=title)
    source["bookmakers"].append(book)
    return book


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.cache = self.root / "cache/markets"
        Clock.current = datetime(2027, 4, 1, 12, tzinfo=timezone.utc)
        self.games = schedule_games(json.loads(payload(game(start="2027-04-01T23:59:00Z"))), "2027-04-01")
        self.secret = "SYNTHETIC_KEY_NOT_VALID_AT_PROVIDER"
        env = patch.dict(os.environ, {"ODDS_API_KEY": self.secret, "MLB_ODDS_FREE_PLAN_VERIFIED": "true"})
        env.start()
        self.addCleanup(env.stop)
        clock = patch("capture_markets.datetime", Clock)
        clock.start()
        self.addCleanup(clock.stop)
        fetcher = patch("capture_markets.fetch_odds", side_effect=lambda key: (
            encoded([odds(start=self.games[0]["scheduled_start"])]),
            {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"}))
        self.fetch = fetcher.start()
        self.addCleanup(fetcher.stop)

    def capture(self):
        return markets.capture(self.root, Clock.current, self.games)

    def test_no_key_and_unverified_plan_never_fetch_or_reserve_credits(self):
        with patch.dict(os.environ, {"ODDS_API_KEY": ""}):
            result = self.capture()
        self.assertEqual((result["status"], result["reason"]), ("unavailable", "api_key_not_configured"))
        with patch.dict(os.environ, {"MLB_ODDS_FREE_PLAN_VERIFIED": "false"}):
            self.assertEqual(self.capture()["reason"], "free_plan_not_verified")
        self.fetch.assert_not_called()
        self.assertFalse((self.cache / "attempts.jsonl").exists())

    def test_full_market_contract_private_archive_and_same_slot_cache(self):
        first = self.capture()
        self.assertEqual(first["status"], "available")
        selected = first["games"][0]
        self.assertEqual((selected["game_id"], selected["bookmaker"]), (1001, "DraftKings"))
        self.assertAlmostEqual(selected["markets"]["h2h"]["home_decimal"], 1 + 100 / 120)
        self.assertEqual(selected["markets"]["h2h"]["away_decimal"], 2.1)
        self.assertEqual(selected["markets"]["spreads"]["home_point"], -1.5)
        self.assertEqual(selected["markets"]["spreads"]["away_point"], 1.5)
        self.assertEqual(selected["markets"]["totals"]["point"], 8.5)
        self.assertEqual(first["market_scope"], "full_game_including_extra_innings")
        raw = self.cache / (first["snapshot_sha256"] + ".json")
        self.assertEqual(raw.stat().st_mode & 0o777, 0o600)
        attempts = read_ledger(self.cache / "attempts.jsonl", "market_attempt")
        self.assertEqual(len(attempts), 1)
        self.assertEqual(attempts[0]["reserved_credits"], 3)
        self.assertNotIn(self.secret, "".join(path.read_text() for path in self.cache.iterdir()))
        Clock.current += timedelta(minutes=30)
        second = self.capture()
        self.assertTrue(second["cached"])
        self.assertEqual(second["captured_at"], first["captured_at"])
        self.fetch.assert_called_once()
        Clock.current += timedelta(hours=1)
        self.assertEqual(self.capture()["reason"], "snapshot_invalid_or_stale")
        self.fetch.assert_called_once()

    def test_started_tbd_and_unknown_schedule_fail_before_network(self):
        self.games[0]["state"] = "started"
        self.assertEqual(self.capture()["reason"], "no_eligible_games")
        self.games[0]["state"] = "upcoming"
        self.games[0]["start_time_tbd"] = True
        self.assertEqual(self.capture()["games"], [])
        self.games[0]["home_team_id"] = "ZZZ"
        with self.assertRaises(ValueError):
            self.capture()
        self.fetch.assert_not_called()

    def test_doubleheaders_need_exact_one_to_one_start_identity(self):
        games = self.games + [{**self.games[0], "game_id": 1002, "scheduled_start": "2027-04-01T22:00:00+00:00"}]
        raw = encoded([odds(), odds("synthetic-second", games[1]["scheduled_start"])])
        selected, missing = markets.quotes(raw, games, Clock.current.isoformat(), Clock.current.isoformat())
        self.assertEqual([row["provider_event_id"] for row in selected], ["synthetic-game", "synthetic-second"])
        self.assertEqual([(row["game_id"], row["bookmaker_key"]) for row in missing],
                         [(1001, "fanduel"), (1002, "fanduel")])
        games[1]["scheduled_start"] = games[0]["scheduled_start"]
        selected, missing = markets.quotes(raw, games, Clock.current.isoformat(), Clock.current.isoformat())
        self.assertFalse(selected)
        self.assertTrue(all(row["reason"] == "ambiguous_schedule" for row in missing))
        raw = encoded([odds(), odds("synthetic-conflict")])
        selected, missing = markets.quotes(raw, self.games, Clock.current.isoformat(), Clock.current.isoformat())
        self.assertFalse(selected)
        self.assertEqual(missing[0]["reason"], "ambiguous_odds")

    def test_missing_wrong_book_stale_and_malformed_markets_never_get_fallback_prices(self):
        source = odds()
        source["bookmakers"][0]["markets"][2]["last_update"] = "2027-04-01T10:00:00Z"
        selected, _ = markets.quotes(encoded([source]), self.games, Clock.current.isoformat(), Clock.current.isoformat())
        self.assertNotIn("totals", selected[0]["markets"])
        source["bookmakers"][0]["key"] = "fanduel"
        self.assertFalse(markets.quotes(encoded([source]), self.games, Clock.current.isoformat(), Clock.current.isoformat())[0])
        for key in ("h2h", "spreads", "totals"):
            market = next(row for row in odds()["bookmakers"][0]["markets"] if row["key"] == key)
            for change in ({"price": 0}, {"price": float("nan")}, {"name": "Unknown"}, {"description": "Player prop"}):
                changed = copy.deepcopy(market)
                changed["outcomes"][0].update(change)
                with self.subTest(key=key, change=change), self.assertRaises((ValueError, KeyError)):
                    markets.market_prices(changed, "Los Angeles Dodgers", "Chicago Cubs", Clock.current, Clock.current)
        for change in (None, "2027-04-01T12:00:01Z", "2027-04-01T09:00:00Z"):
            market = odds()["bookmakers"][0]["markets"][0]
            market["last_update"] = change
            with self.assertRaises((ValueError, AttributeError)):
                markets.market_prices(market, "Los Angeles Dodgers", "Chicago Cubs", Clock.current, Clock.current)

    def test_network_failures_are_reserved_once_without_secret_logs(self):
        def fail_after_reservation(key):
            attempts = read_ledger(self.cache / "attempts.jsonl", "market_attempt")
            self.assertEqual(len(attempts), 1)
            self.assertEqual(attempts[0]["reserved_credits"], 3)
            raise urllib.error.HTTPError(markets.URL, 401, self.secret, None, io.BytesIO(self.secret.encode()))
        self.fetch.side_effect = fail_after_reservation
        result = self.capture()
        self.assertEqual(result["reason"], "provider_http_401")
        self.assertNotIn(self.secret, json.dumps(result))
        self.assertEqual(self.capture()["reason"], "slot_already_attempted_without_snapshot")
        self.fetch.assert_called_once()
        self.assertEqual(len(read_ledger(self.cache / "attempts.jsonl", "market_attempt")), 1)

    def test_four_utc_slots_per_day_and_monthly_reservations_never_exceed_372(self):
        self.games[0].update(scheduled_start="2027-06-01T23:00:00+00:00", official_date="2027-06-01")
        for day in range(1, 32):
            for hour in (0, 6, 12, 18):
                Clock.current = datetime(2027, 5, day, hour, tzinfo=timezone.utc)
                self.assertEqual(self.capture()["status"], "available")
                self.capture()
        attempts = read_ledger(self.cache / "attempts.jsonl", "market_attempt")
        self.assertEqual(sum(row["reserved_credits"] for row in attempts), 372)
        self.assertEqual(self.fetch.call_count, 124)
        self.assertTrue(all(sum(row["slot"].startswith(f"2027-05-{day:02}") for row in attempts) == 4 for day in range(1, 32)))

    def test_quota_and_archive_corruption_fail_closed(self):
        self.capture()
        snapshots = read_ledger(self.cache / "snapshots.jsonl", "market_snapshot")
        raw = self.cache / (snapshots[0]["raw_sha256"] + ".json")
        raw.write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "integrity"):
            self.capture()
        with (self.cache / "attempts.jsonl").open("ab") as output:
            output.write(b'{"partial":')
        with self.assertRaisesRegex(ValueError, "Incomplete ledger"):
            self.capture()
        self.fetch.assert_called_once()

    def test_fetch_crossing_game_start_cannot_be_used_for_pregame_picks(self):
        self.games[0]["scheduled_start"] = "2027-04-01T12:00:10+00:00"
        def delayed(key):
            raw = encoded([odds(start=self.games[0]["scheduled_start"])])
            Clock.current += timedelta(seconds=20)
            return raw, {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"}
        self.fetch.side_effect = delayed
        result = self.capture()
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["unavailable_games"][0]["reason"], "game_started_before_capture")

    def test_two_prices_must_describe_the_same_runline_or_total(self):
        for index in (1, 2):
            market = odds()["bookmakers"][0]["markets"][index]
            market["outcomes"][1]["point"] += 1
            with self.subTest(market=market["key"]), self.assertRaises(ValueError):
                markets.market_prices(market, "Los Angeles Dodgers", "Chicago Cubs", Clock.current, Clock.current)

    def test_low_provider_quota_blocks_next_slot_and_offseason_empty_is_unavailable(self):
        self.fetch.side_effect = None
        self.fetch.return_value = (b"[]", {"x-requests-remaining": "2", "x-requests-used": "498", "x-requests-last": "0"})
        self.assertEqual(self.capture()["reason"], "no_valid_quotes")
        Clock.current += timedelta(hours=6)
        self.assertEqual(self.capture()["reason"], "provider_quota_limit")
        self.fetch.assert_called_once()

    def test_verify_is_read_only_and_old_quotes_survive_later_legitimate_appends(self):
        result = self.capture()
        issued = Clock.current + timedelta(minutes=1)
        before = {path: path.read_bytes() for path in self.cache.iterdir()}
        with patch.dict(os.environ, {"ODDS_API_KEY": "", "MLB_ODDS_FREE_PLAN_VERIFIED": "false"}):
            self.assertIs(markets.verify_capture(self.root, result, self.games, issued), result)
        self.assertEqual(before, {path: path.read_bytes() for path in self.cache.iterdir()})
        Clock.current += timedelta(hours=6)
        self.capture()
        self.assertIs(markets.verify_capture(self.root, result, self.games, issued), result)
        self.assertEqual(self.fetch.call_count, 2)

    def test_verify_rejects_changed_prices_id_times_book_quota_or_private_fields(self):
        original = self.capture()
        for field in ("price", "identity", "timestamp", "book", "quota", "captured", "private", "missing"):
            altered = copy.deepcopy(original)
            if field == "price":
                altered["games"][0]["markets"]["h2h"]["home_decimal"] += .01
            elif field == "identity":
                altered["games"][0]["provider_event_id"] = "another-provider-event"
            elif field == "timestamp":
                altered["games"][0]["markets"]["h2h"]["last_update"] = "2027-04-01T11:59:00+00:00"
            elif field == "book":
                altered["bookmakers"] = ["Vegas consensus"]
            elif field == "quota":
                altered["quota"]["x-requests-used"] += 1
            elif field == "captured":
                altered["captured_at"] = "2027-04-01T12:00:01+00:00"
            elif field == "private":
                altered["private_content"] = self.secret
            else:
                altered["unavailable_games"] = [{"game_id": 1001, "reason": "no_matching_odds"}]
            with self.subTest(field=field), self.assertRaises(ValueError):
                markets.verify_capture(self.root, altered, self.games, Clock.current + timedelta(minutes=1))
        self.fetch.assert_called_once()

    def test_verify_rejects_raw_or_ledger_tampering_and_unbound_schedule(self):
        result = self.capture()
        issued = Clock.current + timedelta(minutes=1)
        changed = [{**self.games[0], "game_id": 1002}]
        with self.assertRaises(ValueError):
            markets.verify_capture(self.root, result, changed, issued)
        raw = self.cache / (result["snapshot_sha256"] + ".json")
        original = raw.read_bytes()
        raw.write_bytes(b"[]")
        with self.assertRaisesRegex(ValueError, "checksum"):
            markets.verify_capture(self.root, result, self.games, issued)
        raw.write_bytes(original)
        with (self.cache / "attempts.jsonl").open("ab") as output:
            output.write(b'{"partial":')
        with self.assertRaisesRegex(ValueError, "Incomplete ledger"):
            markets.verify_capture(self.root, result, self.games, issued)
        self.fetch.assert_called_once()

    def test_cached_league_snapshot_can_match_another_verified_schedule(self):
        second = {**self.games[0], "game_id": 1002, "scheduled_start": "2027-04-01T22:00:00+00:00"}
        self.fetch.side_effect = None
        self.fetch.return_value = (encoded([odds(), odds("synthetic-second", second["scheduled_start"])]),
            {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"})
        self.capture()
        Clock.current += timedelta(minutes=30)
        result = markets.capture(self.root, Clock.current, [second])
        self.assertTrue(result["cached"])
        self.assertIs(markets.verify_capture(self.root, result, [second], Clock.current), result)
        altered = {**result, "cached": False}
        with self.assertRaises(ValueError):
            markets.verify_capture(self.root, altered, [second], Clock.current)
        self.fetch.assert_called_once()

    def test_verify_unavailable_states_never_accept_arbitrary_games_or_text(self):
        with patch.dict(os.environ, {"ODDS_API_KEY": ""}):
            result = self.capture()
        self.assertIs(markets.verify_capture(self.root, result, self.games, Clock.current), result)
        for malformed in (None, [], {}, {"evaluated_at": None}):
            with self.subTest(malformed=malformed), self.assertRaises(ValueError):
                markets.verify_capture(self.root, malformed, self.games, Clock.current)
        for override in ({"reason": self.secret}, {"games": [{"private": self.secret}]}, {"captured_at": Clock.current.isoformat()}):
            with self.subTest(override=override), self.assertRaises(ValueError):
                markets.verify_capture(self.root, {**result, **override}, self.games, Clock.current)
        self.fetch.assert_not_called()
        self.fetch.side_effect = None
        self.fetch.return_value = (b"[]", {"x-requests-remaining": "500", "x-requests-used": "0", "x-requests-last": "0"})
        result = self.capture()
        self.assertIs(markets.verify_capture(self.root, result, self.games, Clock.current), result)
        Clock.current += timedelta(hours=1, minutes=1)
        result = self.capture()
        self.assertEqual(result["reason"], "snapshot_invalid_or_stale")
        self.assertIs(markets.verify_capture(self.root, result, self.games, Clock.current), result)

    def test_verify_rejects_post_start_or_stale_issuance(self):
        self.games[0]["scheduled_start"] = "2027-04-01T12:30:00+00:00"
        result = self.capture()
        for issued in (Clock.current - timedelta(seconds=1), Clock.current + timedelta(minutes=30), Clock.current + timedelta(hours=2)):
            with self.subTest(issued=issued), self.assertRaises(ValueError):
                markets.verify_capture(self.root, result, self.games, issued)

    def test_schema2_keeps_prices_lines_and_timestamps_separate_by_book(self):
        source = odds()
        book = add_book(source, "fanduel", "FanDuel")
        book["markets"][0]["outcomes"][0]["price"] = -135
        book["markets"][0]["outcomes"][1]["price"] = 125
        book["markets"][1]["outcomes"][0]["point"] = -2.5
        book["markets"][1]["outcomes"][1]["point"] = 2.5
        for row in book["markets"][2]["outcomes"]:
            row["point"] = 9
        for market in book["markets"]:
            market["last_update"] = "2027-04-01T11:55:00Z"
        add_book(source, "unselected-book", "Unselected book")
        self.fetch.side_effect = None
        self.fetch.return_value = (encoded([source]), {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"})
        result = self.capture()
        self.assertEqual(result["schema_version"], 2)
        self.assertEqual(result["bookmakers"], ["DraftKings", "FanDuel"])
        self.assertNotIn("bookmaker", result)
        self.assertNotIn("bookmaker_rules_url", result)
        self.assertEqual([(row["game_id"], row["bookmaker_key"]) for row in result["games"]], [(1001, "draftkings"), (1001, "fanduel")])
        dk, fd = result["games"]
        self.assertEqual((dk["markets"]["h2h"]["home_american"], fd["markets"]["h2h"]["home_american"]), (-120, -135))
        self.assertEqual((dk["markets"]["spreads"]["home_point"], fd["markets"]["spreads"]["home_point"]), (-1.5, -2.5))
        self.assertEqual((dk["markets"]["totals"]["point"], fd["markets"]["totals"]["point"]), (8.5, 9))
        self.assertEqual(fd["last_update"], "2027-04-01T11:55:00+00:00")
        self.assertIn("fanduel.com", fd["bookmaker_rules_url"])
        self.assertFalse(result["unavailable_games"])
        self.assertIs(markets.verify_capture(self.root, result, self.games, Clock.current), result)
        altered = copy.deepcopy(result)
        altered["games"][1]["markets"]["h2h"] = copy.deepcopy(dk["markets"]["h2h"])
        with self.assertRaises(ValueError):
            markets.verify_capture(self.root, altered, self.games, Clock.current)
        self.fetch.assert_called_once()

    def test_malformed_or_duplicate_one_book_does_not_discard_another(self):
        for kind in ("missing_markets", "null_markets", "invalid_market", "invalid_outcome", "duplicate", "wrong_title"):
            source = odds()
            fd = add_book(source, "fanduel", "FanDuel")
            if kind == "missing_markets":
                del fd["markets"]
            elif kind == "null_markets":
                fd["markets"] = None
            elif kind == "invalid_market":
                fd["markets"] = [None, {"unrecognized": "market"}]
            elif kind == "invalid_outcome":
                fd["markets"] = [fd["markets"][0]]
                fd["markets"][0]["outcomes"] = [None, None]
            elif kind == "duplicate":
                source["bookmakers"].append(copy.deepcopy(fd))
            else:
                fd["title"] = "DraftKings"
            with self.subTest(kind=kind):
                selected, missing = markets.quotes(encoded([source]), self.games, Clock.current.isoformat(), Clock.current.isoformat())
                self.assertEqual([row["bookmaker_key"] for row in selected], ["draftkings"])
                self.assertTrue(any(row.get("bookmaker_key") == "fanduel" for row in missing))

    def test_stale_one_book_cannot_hide_or_borrow_from_fresh_book(self):
        for stale_key in ("draftkings", "fanduel"):
            source = odds()
            add_book(source, "fanduel", "FanDuel")
            for book in source["bookmakers"]:
                if book["key"] == stale_key:
                    for market in book["markets"]:
                        market["last_update"] = "2027-04-01T10:00:00Z"
            selected, missing = markets.quotes(encoded([source]), self.games, Clock.current.isoformat(), Clock.current.isoformat())
            self.assertEqual([row["bookmaker_key"] for row in selected], ["fanduel" if stale_key == "draftkings" else "draftkings"])
            self.assertTrue(any(row.get("bookmaker_key") == stale_key and row["reason"] == "no_valid_markets" for row in missing))
        source = odds()
        fd = add_book(source, "fanduel", "FanDuel")
        source["bookmakers"][0]["markets"] = [source["bookmakers"][0]["markets"][0]]
        fd["markets"] = [fd["markets"][0]]
        source["bookmakers"][0]["markets"][0]["outcomes"] = source["bookmakers"][0]["markets"][0]["outcomes"][:1]
        fd["markets"][0]["outcomes"] = fd["markets"][0]["outcomes"][1:]
        selected, missing = markets.quotes(encoded([source]), self.games, Clock.current.isoformat(), Clock.current.isoformat())
        self.assertFalse(selected)
        self.assertEqual({row["bookmaker_key"] for row in missing}, {"draftkings", "fanduel"})

    def test_schema1_saved_capture_replays_original_draftkings_only_shape(self):
        source = odds()
        add_book(source, "fanduel", "FanDuel")
        self.fetch.side_effect = None
        self.fetch.return_value = (encoded([source]), {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"})
        result = self.capture()
        legacy = copy.deepcopy(result)
        legacy.update(schema_version=1, bookmaker="DraftKings", bookmaker_rules_url=markets.RULES_URL,
                      games=[legacy["games"][0]], unavailable_games=[])
        del legacy["bookmakers"]
        del legacy["games"][0]["bookmaker_rules_url"]
        before = {path: path.read_bytes() for path in self.cache.iterdir()}
        self.assertIs(markets.verify_capture(self.root, legacy, self.games, Clock.current), legacy)
        self.assertEqual(before, {path: path.read_bytes() for path in self.cache.iterdir()})
        for version in (3, True, 1.0):
            with self.subTest(version=version), self.assertRaises(ValueError):
                markets.verify_capture(self.root, {**legacy, "schema_version": version}, self.games, Clock.current)
        Clock.current += timedelta(minutes=10)
        self.assertEqual(self.capture()["schema_version"], 2)
        self.fetch.assert_called_once()

    def test_schema1_missing_draftkings_does_not_inherit_new_fanduel_quotes(self):
        source = odds()
        source["bookmakers"][0].update(key="fanduel", title="FanDuel")
        self.fetch.side_effect = None
        self.fetch.return_value = (encoded([source]), {"x-requests-remaining": "497", "x-requests-used": "3", "x-requests-last": "3"})
        result = self.capture()
        self.assertEqual([row["bookmaker_key"] for row in result["games"]], ["fanduel"])
        legacy = copy.deepcopy(result)
        legacy.update(schema_version=1, bookmaker="DraftKings", bookmaker_rules_url=markets.RULES_URL,
                      status="unavailable", reason="no_valid_quotes", games=[],
                      unavailable_games=[{"game_id": 1001, "reason": "draftkings_unavailable_or_ambiguous"}])
        del legacy["bookmakers"]
        self.assertIs(markets.verify_capture(self.root, legacy, self.games, Clock.current), legacy)


class TransportTests(unittest.TestCase):
    def test_auth_header_never_url_and_redirects_and_echoes_are_rejected(self):
        response = MagicMock()
        response.read.return_value = b"[]"
        response.headers = {"x-requests-remaining": "500", "x-requests-used": "0", "x-requests-last": "0"}
        opener = MagicMock()
        opener.open.return_value.__enter__.return_value = response
        with patch("capture_markets.urllib.request.build_opener", return_value=opener) as build:
            markets.fetch_odds("SYNTHETIC_SECRET")
            request = opener.open.call_args.args[0]
            self.assertNotIn("SYNTHETIC_SECRET", request.full_url)
            self.assertEqual(dict((key.lower(), value) for key, value in request.header_items())["x-api-key"], "SYNTHETIC_SECRET")
            self.assertIsInstance(build.call_args.args[0], markets.NoRedirect)
            self.assertIsNone(build.call_args.args[0].redirect_request(None, None, 302, None, None, "https://example.invalid"))
            response.read.return_value = b'{"echo":"SYNTHETIC_SECRET"}'
            with self.assertRaises(ValueError):
                markets.fetch_odds("SYNTHETIC_SECRET")


if __name__ == "__main__":
    unittest.main()
