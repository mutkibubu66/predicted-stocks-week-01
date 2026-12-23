# Mutkibubu Week Equities

Entry for make.fun `predicted-stocks-week-01`: a live US equities paper
trading bot on predicted.gg across five NYSE sessions (2026-12-23, 24,
28, 29 and 30; Dec 24 closes early), ranked by MPPM(gamma=10).

- Agent: `mutkibubu-week-equities` on predicted.gg, a fresh paper agent
  created after the Genesis Lock cutoff. Paper money only.
- `PREDICTED.json` binds this entry to that agent by signed receipt: a
  far-below-touch resting limit order carrying the deterministic bind
  nonce, which never fills, so stock-only fill purity is preserved.
- `main.py` is the sandbox entrypoint. It copies `PREDICTED.json` to
  `/output/PREDICTED.json` and reads no secrets and no network.
- `bot.py` is the live strategy run on the entrant's machine during NYSE
  sessions. Gamma=10 heavily penalises variance, so exposure stays at or
  below 3% of equity, spread in about $250 tranches over SPY, QQQ, AAPL,
  MSFT and NVDA. Long only, no leverage, stock fills only, every race
  order tagged `mf1.<commit8>.<n>`, with a 1% equity stop-loss flatten.
  Tranches are added across sessions rather than all at once, which also
  clears the minimum ten window fills.
