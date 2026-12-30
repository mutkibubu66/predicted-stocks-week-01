# Mutkibubu Week Equities

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/mutkibubu66/predicted-stocks-week-01/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/mutkibubu66/predicted-stocks-week-01/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

Entry name: **Mutkibubu Week Equities**
Agent handle: `mutkibubu-week-equities`

A one-week, paper-only equities entry for predicted.gg. No real
money moves anywhere in this repository: the account is a paper
account, the orders are paper orders, and the fills are paper
fills. Only stock fills count for this entry, and only stock
orders are ever placed.

## Approach

Low variance on purpose. The strategy holds a small long-only
basket of five liquid names — SPY, QQQ, AAPL, MSFT and NVDA —
with no leverage and no shorting. Total long exposure is capped
at 3% of account equity and is built in roughly $250 tranches,
so the position stays a small slice of the account even if the
market has a rough week. A 1% session stop-loss flattens
everything and stops trading for the day if equity falls that
far from where the session began.

The point is to finish the week with the account intact and a
clean, attributable fill history, rather than to swing for a
large gain with the whole balance.

## Order tagging

Every order carries a `client_order_id` of the form
`mf1.<commit8>.<n>`, where `<commit8>` is the first eight
characters of this repository's commit and `<n>` increases with
each order placed. That tag links every fill back to this exact
code, which is how the entry's trades are identified.

## Files

- `PREDICTED.json` — the entry declaration the judges read.
- `main.py` — the offline sandbox entrypoint. It copies
  `PREDICTED.json` into `/output` byte for byte and exits. It
  uses no network and holds no secrets.
- `bot.py` — the live paper-trading strategy described above.
  It reads its API key from the `CT_API_KEY` environment
  variable and the tag prefix from `RACE_COMMIT8`; neither is
  stored in this repository.

## Gates

- Paper account only; no real funds, no leverage, long only.
- Exposure cap: 3% of equity, in roughly $250 tranches.
- Stop-loss: flatten at a 1% session drawdown.
- Universe: SPY, QQQ, AAPL, MSFT, NVDA — stocks only.
- Every order tagged `mf1.<commit8>.<n>` with increasing `n`.

## Local check

`main.py` writes to `/output` by default; set `OUTPUT_DIR` to a
temp directory to exercise it locally and confirm the copied
`PREDICTED.json` is byte-identical to the committed one.
