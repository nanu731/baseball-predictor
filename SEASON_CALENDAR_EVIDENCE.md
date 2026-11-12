# 2027 calendar evidence

MLB announced March 24 opening night and a September 26 regular-season finale.
[Official announcement](https://www.mlb.com/news/mlb-2027-schedule-released).

A single [MLB season-metadata request](https://statsapi.mlb.com/api/v1/seasons/2027?sportId=1)
was observed at `2026-11-12T23:09:52.025912+00:00`. Its raw response is retained
locally at `cache/season2027.json`, SHA-256
`a50a4d83610de9092dc6fb56efbd9ed907ae00d254d05cb3803041d366071c27`.
It identifies season 2027 and `regularSeasonEndDate: 2027-09-26`.
Its `regularSeasonStartDate: 2027-03-25` omits the announced opening-night date;
do not use that metadata field to exclude an otherwise eligible regular-season
game. This request collected calendar metadata, not game outcomes.

The existing prospective plan's calendar endpoint can therefore be made
concrete as **September 26, 2027** before play begins. This evidence does not
change the frozen first-1,000-eligible-game rule, model choices, promotion
criteria or missing-coverage rules. Any calendar revision must be recorded
explicitly; never extend an endpoint in response to observed model performance.

This is calendar evidence, not a completed operational lock or full-season
game manifest. Final runtime/model identities still need a reproducible lock,
and complete date witnesses must establish the actual eligible-game universe.
Unknown dates and absent observations remain unknown coverage. No 2027 result,
forecast, accuracy estimate or promotion decision is created by this record.
