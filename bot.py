#!/usr/bin/env python3
"""Live paper-trading strategy for predicted.gg (Mutkibubu Week Equities).

Design intent: survive the week, not hero-trade it. The bot holds a
small, diversified, long-only basket of liquid US names and never
uses leverage. Total long exposure is capped at 3% of account
equity, built up in roughly $250 tranches, so a bad week for the
market costs basis points rather than the account. If equity ever
falls 1% below where the session started, everything is flattened
and the bot stops for the day.

Every order carries a client_order_id of the form
mf1.<commit8>.<n>, where commit8 is the first eight characters of
this repository's commit and n increases with each order. That tag
is what ties fills back to this exact code for the judges.

Credentials come from the environment only:
  CT_API_KEY   - predicted.gg API key (never hard-coded, never logged)
  RACE_COMMIT8 - the commit8 used in order tags

Standard library only. Paper trading only; stock fills only.
"""

import json
import os
import sys
import time
import urllib.request

API_BASE = "https://api.predicted.gg"
UNIVERSE = ("SPY", "QQQ", "AAPL", "MSFT", "NVDA")
MAX_EXPOSURE_FRACTION = 0.03
TRANCHE_DOLLARS = 250.0
STOP_LOSS_FRACTION = 0.01
# Orders below this are dust: they add fill noise without moving
# exposure, so the builder waits instead of placing them.
MIN_TRANCHE_DOLLARS = 25.0


class PredictedClient:
    """Minimal JSON client for the predicted.gg paper-trading API."""

    def __init__(self, api_key):
        self.api_key = api_key
        self.order_counter = 0

    def _request(self, method, path, payload=None):
        url = API_BASE + path
        data = None
        headers = {"Authorization": "Bearer " + self.api_key}
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            url, data=data, headers=headers, method=method
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
        return json.loads(body) if body else {}

    def account(self):
        return self._request("GET", "/v1/account")

    def positions(self):
        return self._request("GET", "/v1/positions")

    def place_order(self, commit8, symbol, side, notional):
        self.order_counter += 1
        client_order_id = "mf1.{}.{}".format(commit8, self.order_counter)
        payload = {
            "symbol": symbol,
            "side": side,
            "type": "market",
            "notional": round(notional, 2),
            "client_order_id": client_order_id,
        }
        return self._request("POST", "/v1/orders", payload)


def equity_of(account):
    for key in ("equity", "portfolio_value", "cash"):
        value = account.get(key)
        if value is not None:
            return float(value)
    raise ValueError("account payload carries no equity figure")


def long_exposure(positions):
    total = 0.0
    for position in positions:
        market_value = float(position.get("market_value", 0.0))
        if market_value > 0:
            total += market_value
    return total


def flatten(client, commit8, positions):
    """Sell every long position back to flat, one tagged order each."""
    for position in positions:
        market_value = float(position.get("market_value", 0.0))
        symbol = position.get("symbol")
        if symbol and market_value > 0:
            client.place_order(commit8, symbol, "sell", market_value)


def run_once(client, commit8, session_start_equity):
    account = client.account()
    equity = equity_of(account)
    positions = client.positions()
    if isinstance(positions, dict):
        positions = positions.get("positions", [])

    if equity <= session_start_equity * (1.0 - STOP_LOSS_FRACTION):
        flatten(client, commit8, positions)
        return "stop-loss: flattened at 1% session drawdown"

    target = equity * MAX_EXPOSURE_FRACTION
    current = long_exposure(positions)
    room = target - current
    if room < MIN_TRANCHE_DOLLARS:
        return "at target exposure ({:.2f} of {:.2f})".format(current, target)

    held = {p.get("symbol") for p in positions}
    for symbol in UNIVERSE:
        if room < MIN_TRANCHE_DOLLARS:
            break
        if symbol in held:
            continue
        tranche = min(TRANCHE_DOLLARS, room)
        client.place_order(commit8, symbol, "buy", tranche)
        room -= tranche
    return "built toward target exposure {:.2f}".format(target)


def main():
    api_key = os.environ.get("CT_API_KEY", "").strip()
    commit8 = os.environ.get("RACE_COMMIT8", "").strip()
    if not api_key:
        print("CT_API_KEY is not set", file=sys.stderr)
        return 1
    if len(commit8) != 8:
        print("RACE_COMMIT8 must be the 8-character commit prefix", file=sys.stderr)
        return 1

    client = PredictedClient(api_key)
    start_equity = equity_of(client.account())
    while True:
        message = run_once(client, commit8, start_equity)
        print(time.strftime("%Y-%m-%dT%H:%M:%S"), message, flush=True)
        if message.startswith("stop-loss"):
            return 0
        time.sleep(900)


if __name__ == "__main__":
    sys.exit(main())
