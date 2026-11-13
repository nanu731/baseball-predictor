"""Private bookmaker full-game quotes; capture(root, moment, games) returns dated prices, never picks."""
import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import json
import math
import os
from pathlib import Path
import re
import urllib.error
import urllib.request

from capture_forecasts import ROOT, digest, encoded, event, read_ledger, timestamp
from fetch_data import KNOWN_TEAM_IDS, atomic_write

URL = "https://api.the-odds-api.com/v4/sports/baseball_mlb/odds?regions=us&markets=h2h,spreads,totals&oddsFormat=american&dateFormat=iso"
RULES_URL = "https://sportsbook.draftkings.com/help/sport-rules/baseball"
BOOKMAKERS = {
    "draftkings": ("DraftKings", RULES_URL),
    "fanduel": ("FanDuel", "https://policies.fanduel.com/SB/NY/2026-10-15T13-55-08.html"),
}
MAX_AGE = timedelta(hours=1)
MAX_BYTES = 2_000_000
TEAM_NAMES = dict(zip((
    "Los Angeles Angels", "Arizona Diamondbacks", "Baltimore Orioles", "Boston Red Sox", "Chicago Cubs",
    "Cincinnati Reds", "Cleveland Guardians", "Colorado Rockies", "Detroit Tigers", "Houston Astros",
    "Kansas City Royals", "Los Angeles Dodgers", "Washington Nationals", "New York Mets", "Athletics",
    "Pittsburgh Pirates", "San Diego Padres", "Seattle Mariners", "San Francisco Giants", "St. Louis Cardinals",
    "Tampa Bay Rays", "Texas Rangers", "Toronto Blue Jays", "Minnesota Twins", "Philadelphia Phillies",
    "Atlanta Braves", "Chicago White Sox", "Miami Marlins", "New York Yankees", "Milwaukee Brewers"), (
    "ANA", "ARI", "BAL", "BOS", "CHN", "CIN", "CLE", "COL", "DET", "HOU", "KCA", "LAN", "WAS", "NYN", "ATH",
    "PIT", "SDN", "SEA", "SFN", "SLN", "TBA", "TEX", "TOR", "MIN", "PHI", "ATL", "CHA", "MIA", "NYA", "MIL")))
TEAM_NAMES["Oakland Athletics"] = "ATH"


def decimal_price(price):
    if type(price) not in (int, float) or not math.isfinite(price) or abs(price) < 100:
        raise ValueError("Invalid American price")
    return 1 + (price / 100 if price > 0 else 100 / -price)


def half_point(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value * 2 != int(value * 2):
        raise ValueError("Invalid baseball line")
    return value


def market_prices(market, home, away, captured, evaluated):
    if not isinstance(market.get("last_update"), str):
        raise ValueError("Missing market timestamp")
    updated = timestamp(market["last_update"])
    if updated > captured or evaluated - updated > MAX_AGE:
        raise ValueError("Missing, future or stale market time")
    rows = market["outcomes"]
    if not isinstance(rows, list) or len(rows) != 2 or any(not isinstance(row, dict) or row.get("description") for row in rows):
        raise ValueError("Expected two straight full-game selections")
    sides = {row["name"]: row for row in rows}
    key = market["key"]
    names, labels = (("Over", "Under"), ("over", "under")) if key == "totals" else ((home, away), ("home", "away"))
    if set(sides) != set(names):
        raise ValueError("Missing or duplicate selection")
    result = {"last_update": updated.isoformat()}
    for name, label in zip(names, labels):
        result[label + "_american"] = sides[name]["price"]
        result[label + "_decimal"] = decimal_price(sides[name]["price"])
    if key == "spreads":
        result.update(home_point=half_point(sides[home]["point"]), away_point=half_point(sides[away]["point"]))
        if result["home_point"] != -result["away_point"]:
            raise ValueError("Unpaired run lines")
    elif key == "totals":
        result["point"] = half_point(sides["Over"]["point"])
        if result["point"] <= 0 or result["point"] != half_point(sides["Under"]["point"]):
            raise ValueError("Unpaired total lines")
    elif any(row.get("point") is not None for row in rows):
        raise ValueError("Unexpected moneyline handicap")
    return result


def quotes(raw, games, captured_at, evaluated_at, *, schema_version=2):
    """Match exact team/start identities; never guess which doubleheader game a quote describes."""
    if type(schema_version) is not int or schema_version not in (1, 2):
        raise ValueError("Unsupported market schema")
    captured, evaluated = timestamp(captured_at), timestamp(evaluated_at)
    if captured > evaluated or evaluated - captured > MAX_AGE:
        raise ValueError("Future or stale snapshot")
    payload = json.loads(raw)
    if not isinstance(payload, list):
        raise ValueError("Expected league-wide odds list")
    events, ids = {}, set()
    for row in payload:
        identity = row["id"]
        if not isinstance(identity, str) or not identity or len(identity) > 128 or identity in ids:
            raise ValueError("Invalid or duplicate provider event")
        ids.add(identity)
        if row["sport_key"] != "baseball_mlb":
            raise ValueError("Wrong sport")
        if not isinstance(row["commence_time"], str):
            raise ValueError("Missing event start")
        key = TEAM_NAMES.get(row["home_team"]), TEAM_NAMES.get(row["away_team"]), timestamp(row["commence_time"])
        events.setdefault(key, []).append(row)
    keys = [(game["home_team_id"], game["away_team_id"], timestamp(game["scheduled_start"])) for game in games]
    accepted, unavailable = [], []
    for game, key in zip(games, keys):
        if key[2] <= evaluated:
            unavailable.append({"game_id": game["game_id"], "reason": "game_started_before_capture"})
            continue
        matched = events.get(key, [])
        reason = "ambiguous_schedule" if keys.count(key) != 1 else "ambiguous_odds" if len(matched) > 1 else "no_matching_odds"
        if len(matched) != 1 or keys.count(key) != 1:
            unavailable.append({"game_id": game["game_id"], "reason": reason})
            continue
        source = matched[0]
        source_books = source["bookmakers"]
        if schema_version == 2:
            if not isinstance(source_books, list):
                raise ValueError("Invalid bookmaker list")
            source_books = [book for book in source_books if isinstance(book, dict) and "key" in book]
        targets = {"draftkings": BOOKMAKERS["draftkings"]} if schema_version == 1 else BOOKMAKERS
        for book_key, (title, rules_url) in targets.items():
            absent = {"game_id": game["game_id"]}
            if schema_version == 2:
                absent.update(bookmaker_key=book_key, bookmaker=title)
            books = [book for book in source_books if book["key"] == book_key
                     and (schema_version != 1 or book["title"] == title)]
            if len(books) != 1 or books[0].get("title") != title:
                reason = "draftkings_unavailable_or_ambiguous" if schema_version == 1 else "bookmaker_unavailable_or_ambiguous"
                unavailable.append({**absent, "reason": reason})
                continue
            markets, missing = {}, {}
            source_markets = books[0].get("markets") if schema_version == 2 else books[0]["markets"]
            if schema_version == 2:
                source_markets = [market for market in source_markets if isinstance(market, dict) and "key" in market] if isinstance(source_markets, list) else []
            for name in ("h2h", "spreads", "totals"):
                candidates = [market for market in source_markets if market["key"] == name]
                try:
                    if len(candidates) != 1:
                        raise ValueError("Missing or duplicate market")
                    markets[name] = market_prices(candidates[0], source["home_team"], source["away_team"], captured, evaluated)
                except (KeyError, TypeError, ValueError, OverflowError):
                    missing[name] = "missing_invalid_or_stale"
            if not markets:
                unavailable.append({**absent, "reason": "no_valid_markets"})
                continue
            selected = {**{key: game[key] for key in ("game_id", "official_date", "scheduled_start", "home_team_id", "away_team_id")},
                "provider_event_id": source["id"], "bookmaker": title, "bookmaker_key": book_key,
                "last_update": min(market["last_update"] for market in markets.values()), "markets": markets,
                "unavailable_markets": missing}
            if schema_version == 2:
                selected["bookmaker_rules_url"] = rules_url
            accepted.append(selected)
    return accepted, unavailable


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


def fetch_odds(api_key):
    # A fixed host and disabled redirects keep the credential out of URLs and third-party requests.
    request = urllib.request.Request(URL, headers={"x-api-key": api_key, "User-Agent": "MLBPredictor/1.0"})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=20) as response:
        raw = response.read(MAX_BYTES + 1)
        headers = {name: response.headers.get(name) for name in ("x-requests-remaining", "x-requests-used", "x-requests-last")}
    if len(raw) > MAX_BYTES or api_key.encode() in raw:
        raise ValueError("Unsafe response")
    return raw, headers


def append(path, row):
    with path.open("ab") as output:
        os.fchmod(output.fileno(), 0o600)
        output.write(encoded(row) + b"\n")
        output.flush()
        os.fsync(output.fileno())


def empty_result(at, *, schema_version=2):
    if type(schema_version) is not int or schema_version not in (1, 2):
        raise ValueError("Unsupported market schema")
    result = {"schema_version": schema_version, "status": "unavailable", "reason": "no_eligible_games", "source": "the_odds_api",
        "captured_at": None, "evaluated_at": at.isoformat(), "snapshot_sha256": None,
        "games": [], "unavailable_games": [], "market_scope": "full_game_including_extra_innings",
        "irregular_game_settlement": "requires_separate_rules_review"}
    if schema_version == 1:
        result.update(bookmaker="DraftKings", bookmaker_rules_url=RULES_URL)
    else:
        result["bookmakers"] = [book[0] for book in BOOKMAKERS.values()]
    return result


def eligible_games(games, at):
    eligible, unavailable, identities = [], [], set()
    for game in games:
        identity = game["game_id"]
        day = game["official_date"]
        if (type(identity) is not int or identity <= 0 or identity in identities or not day.startswith("2027-")
                or datetime.fromisoformat(day).date().isoformat() != day
                or game["home_team_id"] not in KNOWN_TEAM_IDS or game["away_team_id"] not in KNOWN_TEAM_IDS
                or game["home_team_id"] == game["away_team_id"]):
            raise ValueError("Invalid normalized MLB schedule identity")
        identities.add(identity)
        if (game["state"] != "upcoming" or not game["scheduled_start"] or game.get("start_time_tbd")
                or timestamp(game["scheduled_start"]) <= at):
            unavailable.append({"game_id": identity, "reason": "game_not_pregame_or_start_unknown"})
        else:
            eligible.append(game)
    return eligible, unavailable


def read_archive(cache):
    attempts = read_ledger(cache / "attempts.jsonl", "market_attempt")
    snapshots = read_ledger(cache / "snapshots.jsonl", "market_snapshot")
    slots = set()
    for attempt in attempts:
        requested = timestamp(attempt["requested_at"])
        if (attempt["slot"] in slots or attempt["reserved_credits"] != 3
                or attempt["slot"] != requested.date().isoformat() + ":" + str(requested.hour // 6)
                or attempt["source_url"] != URL or not isinstance(attempt["schedule_games_sha256"], str)
                or not re.fullmatch(r"[a-f0-9]{64}", attempt["schedule_games_sha256"])):
            raise ValueError("Invalid market quota archive")
        slots.add(attempt["slot"])
    by_id = {row["event_id"]: row for row in attempts}
    recorded = set()
    for snapshot in snapshots:
        attempt = by_id.get(snapshot["attempt_id"])
        captured = timestamp(snapshot["captured_at"])
        quota = snapshot["quota"]
        if (attempt is None or snapshot["attempt_id"] in recorded or snapshot["source_url"] != URL
                or not isinstance(snapshot["raw_sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", snapshot["raw_sha256"])
                or captured < timestamp(attempt["requested_at"])
                or captured - timestamp(attempt["requested_at"]) > timedelta(minutes=5)
                or set(quota) != {"x-requests-remaining", "x-requests-used", "x-requests-last"}
                or any(type(value) is not int or value < 0 for value in quota.values()) or quota["x-requests-last"] > 3):
            raise ValueError("Invalid market snapshot archive")
        recorded.add(snapshot["attempt_id"])
    return attempts, snapshots


def capture(root, moment, games):
    """Use one private cache per project. At most four UTC slots/day and 372 reserved credits/month."""
    at = timestamp(moment if isinstance(moment, str) else moment.isoformat())
    result = empty_result(at)
    eligible, result["unavailable_games"] = eligible_games(games, at)
    if not eligible:
        return result
    cache = Path(root) / "cache/markets"
    cache.mkdir(parents=True, exist_ok=True, mode=0o700)
    cache.chmod(0o700)
    with (cache / "capture.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        attempts, snapshots = read_archive(cache)
        slot = at.date().isoformat() + ":" + str(at.hour // 6)
        if any(timestamp(row["requested_at"]) > at for row in attempts) or any(timestamp(row["captured_at"]) > at for row in snapshots):
            raise ValueError("Market archive is ahead of the capture clock")
        previous = next((row for row in attempts if row["slot"] == slot), None)
        snapshot = next((row for row in snapshots if previous and row["attempt_id"] == previous["event_id"]), None)
        if previous and not snapshot:
            return {**result, "reason": "slot_already_attempted_without_snapshot"}
        if snapshot is None:
            key = os.environ.get("ODDS_API_KEY", "").strip()
            if not key:
                return {**result, "reason": "api_key_not_configured"}
            if os.environ.get("MLB_ODDS_FREE_PLAN_VERIFIED") != "true":
                return {**result, "reason": "free_plan_not_verified"}
            month = [row for row in attempts if timestamp(row["requested_at"]).strftime("%Y-%m") == at.strftime("%Y-%m")]
            today = [row for row in month if row["slot"].startswith(at.date().isoformat())]
            if len(today) >= 4 or (len(month) + 1) * 3 > 372:
                return {**result, "reason": "local_quota_limit"}
            recent = [row for row in snapshots if timestamp(row["captured_at"]).strftime("%Y-%m") == at.strftime("%Y-%m")]
            if recent and (recent[-1]["quota"]["x-requests-remaining"] < 3 or recent[-1]["quota"]["x-requests-last"] > 3):
                return {**result, "reason": "provider_quota_limit"}
            attempt = event("market_attempt", {"requested_at": at.isoformat(), "slot": slot, "reserved_credits": 3,
                "source_url": URL, "schedule_games_sha256": digest(encoded(games))})
            append(cache / "attempts.jsonl", attempt)
            try:
                raw, headers = fetch_odds(key)
                captured_at = datetime.now(timezone.utc).isoformat()
                quota = {name: int(value) for name, value in headers.items()}
                if (set(quota) != {"x-requests-remaining", "x-requests-used", "x-requests-last"}
                        or any(value < 0 for value in quota.values()) or quota["x-requests-last"] > 3
                        or timestamp(captured_at) < at or timestamp(captured_at) - at > timedelta(minutes=5)
                        or not isinstance(json.loads(raw), list)):
                    raise ValueError("Invalid provider metadata")
            except urllib.error.HTTPError as error:
                return {**result, "reason": "provider_http_" + str(error.code)}
            except (OSError, ValueError, TypeError, OverflowError):
                return {**result, "reason": "fetch_or_response_invalid"}
            sha = digest(raw)
            path = cache / (sha + ".json")
            if path.exists() and path.read_bytes() != raw:
                raise ValueError("Market raw archive changed")
            if not path.exists():
                atomic_write(path, raw)
                path.chmod(0o600)
            snapshot = event("market_snapshot", {"attempt_id": attempt["event_id"], "captured_at": captured_at,
                "source_url": URL, "raw_sha256": sha, "quota": quota})
            append(cache / "snapshots.jsonl", snapshot)
            at = timestamp(captured_at)
        raw = (cache / (snapshot["raw_sha256"] + ".json")).read_bytes()
        if digest(raw) != snapshot["raw_sha256"] or snapshot["source_url"] != URL:
            raise ValueError("Market snapshot integrity check failed")
        result.update(captured_at=snapshot["captured_at"], evaluated_at=at.isoformat(), snapshot_sha256=snapshot["raw_sha256"],
            quota=snapshot["quota"], cached=previous is not None)
        try:
            accepted, missing = quotes(raw, eligible, snapshot["captured_at"], at.isoformat())
        except (KeyError, TypeError, ValueError, OverflowError):
            return {**result, "reason": "snapshot_invalid_or_stale"}
        result["games"] = accepted
        result["unavailable_games"].extend(missing)
        result.update(status="available" if accepted else "unavailable", reason="quotes_available" if accepted else "no_valid_quotes")
        return result


def verify_capture(root, result, games, issued_at):
    """Reconstruct saved quotes from private evidence without fetching, reserving credits or writing."""
    if not isinstance(result, dict) or not isinstance(result.get("evaluated_at"), str):
        raise ValueError("Invalid saved market result")
    issued = timestamp(issued_at if isinstance(issued_at, str) else issued_at.isoformat())
    evaluated = timestamp(result["evaluated_at"])
    version = result["schema_version"]
    expected = empty_result(evaluated, schema_version=version)
    has_snapshot = result["snapshot_sha256"] is not None
    keys = set(expected) | ({"quota", "cached"} if has_snapshot else set())
    if set(result) != keys or evaluated > issued:
        raise ValueError("Invalid saved market fields or evaluation time")
    constants = ("schema_version", "source", "market_scope", "irregular_game_settlement", "evaluated_at")
    constants += ("bookmaker", "bookmaker_rules_url") if version == 1 else ("bookmakers",)
    if encoded({key: result[key] for key in constants}) != encoded({key: expected[key] for key in constants}):
        raise ValueError("Invalid saved market source or rules")
    if not has_snapshot:
        eligible, expected["unavailable_games"] = eligible_games(games, evaluated)
        reasons = {"no_eligible_games", "api_key_not_configured", "free_plan_not_verified", "slot_already_attempted_without_snapshot",
                   "local_quota_limit", "provider_quota_limit", "fetch_or_response_invalid"}
        reason = result["reason"]
        if (not isinstance(reason, str) or (reason not in reasons and not re.fullmatch(r"provider_http_[3-5][0-9]{2}", reason))
                or (not eligible and reason != "no_eligible_games") or (eligible and reason == "no_eligible_games")):
            raise ValueError("Unknown or inconsistent market unavailable reason")
        expected["reason"] = reason
    else:
        if not isinstance(result["snapshot_sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", result["snapshot_sha256"]):
            raise ValueError("Invalid saved market digest")
        cache = Path(root) / "cache/markets"
        attempts, snapshots = read_archive(cache)
        matched = [row for row in snapshots if row["raw_sha256"] == result["snapshot_sha256"] and row["captured_at"] == result["captured_at"]]
        if len(matched) != 1 or type(result["cached"]) is not bool:
            raise ValueError("Saved market snapshot is not uniquely archived")
        snapshot = matched[0]
        captured = timestamp(snapshot["captured_at"])
        attempt = next(row for row in attempts if row["event_id"] == snapshot["attempt_id"])
        if (captured > evaluated or captured > issued or encoded(result["quota"]) != encoded(snapshot["quota"])
                or (not result["cached"] and (captured != evaluated or attempt["schedule_games_sha256"] != digest(encoded(games))))):
            raise ValueError("Saved market observation or schedule differs from evidence")
        raw = (cache / (snapshot["raw_sha256"] + ".json")).read_bytes()
        if digest(raw) != snapshot["raw_sha256"]:
            raise ValueError("Saved market raw checksum mismatch")
        eligibility_at = evaluated if result["cached"] else timestamp(attempt["requested_at"])
        eligible, expected["unavailable_games"] = eligible_games(games, eligibility_at)
        expected.update(captured_at=snapshot["captured_at"], snapshot_sha256=snapshot["raw_sha256"],
                        quota=snapshot["quota"], cached=result["cached"])
        try:
            accepted, missing = quotes(raw, eligible, snapshot["captured_at"], result["evaluated_at"], schema_version=version)
        except (KeyError, TypeError, ValueError, OverflowError):
            expected["reason"] = "snapshot_invalid_or_stale"
        else:
            expected["games"] = accepted
            expected["unavailable_games"].extend(missing)
            expected.update(status="available" if accepted else "unavailable", reason="quotes_available" if accepted else "no_valid_quotes")
            for game in accepted:
                if timestamp(game["scheduled_start"]) <= issued or any(issued - timestamp(market["last_update"]) > MAX_AGE for market in game["markets"].values()):
                    raise ValueError("Saved market was stale or game had started at issuance")
    if encoded(result) != encoded(expected):
        raise ValueError("Saved market quotes or unavailable state differ from evidence")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path, help="JSON array from capture_forecasts.schedule_games")
    args = parser.parse_args()
    print(json.dumps(capture(ROOT, datetime.now(timezone.utc), json.loads(args.schedule.read_text())), indent=2))
