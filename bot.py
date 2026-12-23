"""Mutkibubu Week Equities: live paper bot for predicted-stocks-week-01.

MPPM(gamma=10) punishes variance hard, so the book is deliberately tiny
next to the $100k paper equity:

* total long exposure cap 3% of equity, per-symbol cap 1.2%
* entries in ~$250 tranches across SPY/QQQ/AAPL/MSFT/NVDA, added across
  the five NYSE sessions (diversification, and the >=10 window-fill gate)
* long only, no leverage, no shorting, no options: stock fills only, so
  out_of_class_fills stays 0
* market orders only inside the regular NYSE session (09:30-16:00 New
  York; the Dec 24 session ends 13:00); outside it, wait
* hard stop: equity 1% below starting equity flattens the book
* every race order is tagged mf1.<commit8>.<n>

The predicted.gg API key is read from the PREDICTED_API_KEY environment
variable on the entrant's machine and is never committed. Paper trading
only: no real money moves.
"""
from __future__ import annotations

import json
import os
import urllib.request
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
SYMBOLS = ["SPY", "QQQ", "AAPL", "MSFT", "NVDA"]
TOTAL_CAP_FRAC = 0.03
PER_SYMBOL_CAP_FRAC = 0.012
TRANCHE_USD = 250.0
STOP_FRAC = 0.01
EARLY_CLOSE = {date(2026, 12, 24): time(13, 0)}


def api(path: str, key: str, payload: dict | None = None) -> dict:
    req = urllib.request.Request(
        API.rstrip("/") + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        method="POST" if payload is not None else "GET",
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "mutkibubu-week-equities/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def session_close(now: datetime) -> time:
    return EARLY_CLOSE.get(now.date(), time(16, 0))


def market_open(now: datetime | None = None) -> bool:
    now = now or datetime.now(ZoneInfo("America/New_York"))
    return now.weekday() < 5 and time(9, 30) <= now.time() < session_close(now)


def main() -> int:
    key = os.environ["PREDICTED_API_KEY"]
    commit8 = os.environ["RACE_COMMIT8"].lower()
    seq = int(os.environ.get("SEQ_START", "1"))
    if not market_open() and os.environ.get("FORCE") != "1":
        print("NYSE regular session closed; waiting")
        return 0

    account = api("/v1/account", key)
    equity = float(account["equity"]) if "equity" in account else float(account["cash"])
    start = float(account.get("starting_cash") or 100000.0)
    positions = {p["symbol"]: p for p in api("/v1/positions", key).get("items", [])}
    held = sum(float(p.get("market_value") or 0) for p in positions.values())

    def order(symbol: str, side: str, **kw) -> None:
        nonlocal seq
        payload = {
            "client_order_id": f"mf1.{commit8}.{seq}",
            "symbol": symbol,
            "asset_class": "stock",
            "side": side,
            "type": "market",
            "time_in_force": "gtc",
            **kw,
        }
        out = api("/v1/orders", key, payload)
        print(symbol, side, out.get("order", {}).get("status"))
        seq += 1

    if equity < start * (1 - STOP_FRAC):
        for sym, pos in positions.items():
            qty = float(pos.get("qty") or 0)
            if qty > 0:
                order(sym, "sell", qty=f"{qty:.8f}")
        print("stop-loss: flattened; next seq", seq)
        return 0

    budget = equity * TOTAL_CAP_FRAC - held
    per_symbol = min(equity * PER_SYMBOL_CAP_FRAC, equity * TOTAL_CAP_FRAC / len(SYMBOLS))
    for sym in SYMBOLS:
        have = float(positions.get(sym, {}).get("market_value") or 0)
        while have + TRANCHE_USD <= per_symbol + 1 and budget >= TRANCHE_USD:
            order(sym, "buy", notional=f"{TRANCHE_USD:.2f}")
            have += TRANCHE_USD
            budget -= TRANCHE_USD
    print("done; next seq", seq)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
