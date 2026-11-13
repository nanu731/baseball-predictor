"""Single-request MLB season metadata capture and read-only as-of verification."""
import argparse
from datetime import date, datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import re
import urllib.request

from capture_forecasts import ROOT, digest, encoded, event, read_ledger, timestamp
from fetch_data import atomic_write

SOURCE_URL = "https://statsapi.mlb.com/api/v1/seasons/2027?sportId=1"
LEDGER = "season_calendar_witnesses.jsonl"


def season_metadata(content):
    payload = json.loads(content)
    seasons = payload.get("seasons") if isinstance(payload, dict) else None
    if (not isinstance(seasons, list) or len(seasons) != 1 or not isinstance(seasons[0], dict)
            or str(seasons[0].get("seasonId")) != "2027"):
        raise ValueError("Expected exactly one unambiguous 2027 season")
    end = seasons[0].get("regularSeasonEndDate")
    if not isinstance(end, str) or date.fromisoformat(end).isoformat() != end or not end.startswith("2027-"):
        raise ValueError("Missing or invalid 2027 regular-season end date")
    return {"season": 2027, "regular_season_end": end}


def record_calendar_snapshot(content, observed_at, root=ROOT):
    metadata = season_metadata(content)
    root, cache = Path(root), Path(root) / "cache/season_calendar"
    observed = timestamp(observed_at)
    cache.mkdir(parents=True, exist_ok=True)
    with (cache / "capture.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        previous = read_ledger(root / LEDGER, "season_calendar")
        if previous and observed < timestamp(previous[-1]["observed_at"]):
            raise ValueError("Calendar observation precedes the latest recorded observation")
        raw_hash = digest(content)
        raw = cache / (raw_hash + ".json")
        if raw.exists() and raw.read_bytes() != content:
            raise ValueError("Calendar raw cache checksum mismatch")
        if not raw.exists():
            atomic_write(raw, content)
        recorded = datetime.now(timezone.utc)
        if observed > recorded or (previous and recorded < timestamp(previous[-1]["recorded_at"])):
            raise ValueError("Calendar observation or local clock is in the future")
        prior = previous[-1] if previous else None
        old_end = prior["regular_season_end"] if prior else None
        change = ("initial" if prior is None else "unchanged" if old_end == metadata["regular_season_end"]
                  else "extension" if old_end < metadata["regular_season_end"] else "revision")
        row = event("season_calendar", {**metadata, "source_url": SOURCE_URL, "source_sha256": raw_hash,
                    "observed_at": observed.isoformat(), "recorded_at": recorded.isoformat(),
                    "previous_event_id": prior["event_id"] if prior else None,
                    "previous_regular_season_end": old_end, "change": change})
        with (root / LEDGER).open("ab") as output:
            output.write(encoded(row) + b"\n")
            output.flush()
            os.fsync(output.fileno())
    return row


def capture_calendar(root=ROOT):
    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "MLBPredictor/1.0"})
    # One small metadata request; retry scheduling belongs to the operator.
    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read(64_001)
    if len(content) > 64_000:
        raise ValueError("Unexpected season metadata response size")
    return record_calendar_snapshot(content, datetime.now(timezone.utc).isoformat(), root)


def calendar_as_of(root=ROOT, as_of=None, *, require_final=False):
    """Final attestation needs a post-end-date observation, not just a preseason plan."""
    if as_of is None:
        return {"status": "unavailable", "reason": "explicit_as_of_required"}
    try:
        cutoff = timestamp(as_of)
        if cutoff > datetime.now(timezone.utc):
            return {"status": "unavailable", "reason": "future_cutoff_not_observable"}
        root = Path(root)
        rows = read_ledger(root / LEDGER, "season_calendar")
        latest, previous, observed_ends, witness_ids = None, None, {}, []
        for row in rows:
            observed, recorded = timestamp(row["observed_at"]), timestamp(row["recorded_at"])
            if observed > cutoff or recorded > cutoff:
                continue
            if (observed > recorded or row["source_url"] != SOURCE_URL
                    or not re.fullmatch(r"[a-f0-9]{64}", row["source_sha256"])
                    or row["previous_event_id"] != (previous["event_id"] if previous else None)):
                raise ValueError("Invalid calendar witness provenance")
            raw = (root / "cache/season_calendar" / (row["source_sha256"] + ".json")).read_bytes()
            if digest(raw) != row["source_sha256"] or season_metadata(raw) != {k: row[k] for k in ("season", "regular_season_end")}:
                raise ValueError("Calendar witness differs from archived season metadata")
            old_end = previous["regular_season_end"] if previous else None
            change = ("initial" if previous is None else "unchanged" if old_end == row["regular_season_end"]
                      else "extension" if old_end < row["regular_season_end"] else "revision")
            if row["previous_regular_season_end"] != old_end or row["change"] != change:
                raise ValueError("Calendar revision history is inconsistent")
            if observed in observed_ends and observed_ends[observed] != row["regular_season_end"]:
                raise ValueError("Ambiguous calendar dates at the same observation time")
            observed_ends[observed] = row["regular_season_end"]
            if previous and (recorded < timestamp(previous["recorded_at"]) or observed < timestamp(previous["observed_at"])):
                raise ValueError("Calendar history is out of order")
            previous, latest = row, row
            witness_ids.append(row["event_id"])
        if latest is None:
            return {"status": "unavailable", "reason": "no_calendar_witness_by_cutoff"}
        final = timestamp(latest["observed_at"]).date() > date.fromisoformat(latest["regular_season_end"])
        if require_final and not final:
            return {"status": "unavailable", "reason": "no_postseason_calendar_observation", "latest_witness": latest}
        return {"status": "verified", "as_of": cutoff.isoformat(), "final_date_attested": final,
                "witness": latest, "witness_event_ids": witness_ids}
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        return {"status": "unavailable", "reason": "invalid_or_missing_calendar_evidence"}


def verified_calendar(root, as_of):
    """Canonical final-endpoint input for the fixed-cutoff evaluator; unavailable raises."""
    result = calendar_as_of(root, as_of, require_final=True)
    if result["status"] != "verified":
        raise ValueError(result["reason"])
    return {"regular_season_end": result["witness"]["regular_season_end"],
            "witness_event_ids": result["witness_event_ids"], "source_sha256": result["witness"]["source_sha256"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["capture", "verify"])
    parser.add_argument("--as-of")
    parser.add_argument("--require-final", action="store_true")
    args = parser.parse_args()
    result = capture_calendar() if args.action == "capture" else calendar_as_of(as_of=args.as_of, require_final=args.require_final)
    print(json.dumps(result, indent=2))
    raise SystemExit(2 if result.get("status") == "unavailable" else 0)
