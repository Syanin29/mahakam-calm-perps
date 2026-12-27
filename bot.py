"""Mahakam Calm Perps: volatility-aware momentum slices on crypto perps.

Gamma-10 rewards steady return over lottery variance: gross is capped at
60% of equity across the five strongest 24h+72h trends, rebalanced daily,
with a -1.5% daily brake, +2.5% profit lock and flatten before the close.
Paper only on predicted.gg. Orders are tagged mf1.<commit8>.<n>.
"""
import json, os, time, urllib.request, urllib.error
API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ.get("RACE_COMMIT8", "dev00000")
SEQ = int(os.environ.get("SEQ_START", "1"))
UNIVERSE = ["BTC", "ETH", "SOL", "XRP", "DOGE", "HYPE", "AVAX", "LINK", "SUI", "NEAR"]
GROSS = 0.60
CLOSE_TS = 1798933680  # 2027-01-02T23:48Z approx guard, flatten 2h before

def call(method, path, body=None):
    req = urllib.request.Request(API + path,
        data=json.dumps(body).encode() if body else None, method=method,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def hl(body):
    req = urllib.request.Request("https://api.hyperliquid.xyz/info",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))

def momentum():
    now = int(time.time() * 1000); scores = []
    for coin in UNIVERSE:
        try:
            c = hl({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h",
                    "startTime": now - 73 * 3600 * 1000, "endTime": now}})
            closes = [float(x["c"]) for x in c]
            if len(closes) < 70:
                continue
            r24 = closes[-1] / closes[-25] - 1
            r72 = closes[-1] / closes[0] - 1
            scores.append((0.6 * r24 + 0.4 * r72, coin, closes[-1]))
        except Exception as e:
            print("hl err", coin, e, flush=True)
    scores.sort(key=lambda t: abs(t[0]), reverse=True)
    return scores[:5]

def positions():
    d = call("GET", "/v1/positions")
    return d.get("items") or d.get("positions") or []

def equity():
    d = call("GET", "/v1/account")
    return float(d.get("equity") or d.get("cash") or 100000)

def place(symbol, side, notional):
    global SEQ
    body = {"client_order_id": f"mf1.{COMMIT8}.{SEQ}", "symbol": symbol,
            "asset_class": "crypto", "side": side, "type": "market",
            "time_in_force": "day", "notional": str(round(notional, 2))}
    SEQ += 1
    try:
        d = call("POST", "/v1/orders", body); o = d.get("order", d)
        print("order", symbol, side, notional, o.get("status"), o.get("id"), flush=True)
    except urllib.error.HTTPError as e:
        print("order refused", symbol, e.code, e.read()[:300], flush=True)

def flatten():
    for p in positions():
        qty = float(p.get("qty", 0))
        if qty == 0:
            continue
        side = "sell" if qty > 0 else "buy"
        global SEQ
        body = {"client_order_id": f"mf1.{COMMIT8}.{SEQ}", "symbol": p["symbol"],
                "asset_class": "crypto", "side": side, "type": "market",
                "time_in_force": "day", "qty": str(abs(qty))}
        SEQ += 1
        try:
            call("POST", "/v1/orders", body); print("flatten", p["symbol"], qty, flush=True)
        except Exception as e:
            print("flatten err", p["symbol"], e, flush=True)

def rebalance(eq):
    targets = {}
    for score, coin, px in momentum():
        if abs(score) < 0.004:
            continue
        targets[coin + "-PERP.HYPERLIQUID"] = (1 if score > 0 else -1) * GROSS * eq / 5
    held = {p["symbol"]: float(p.get("qty", 0)) * float(p.get("mark_price") or p.get("avg_price") or 0)
            for p in positions()}
    for sym, cur in held.items():
        if sym not in targets and abs(cur) > 100:
            place(sym, "sell" if cur > 0 else "buy", abs(cur)); time.sleep(65)
    for sym, want in targets.items():
        cur = held.get(sym, 0.0); delta = want - cur
        if abs(delta) > 800:
            place(sym, "buy" if delta > 0 else "sell", abs(delta)); time.sleep(65)
    print("targets", targets, flush=True)

def main():
    start_eq = equity(); day_start = start_eq; day = time.gmtime().tm_yday
    print("start equity", start_eq, flush=True)
    while True:
        try:
            eq = equity(); print("equity", eq, flush=True)
            if time.time() > CLOSE_TS - 7200:
                flatten(); print("flattened before close", flush=True); return
            if time.gmtime().tm_yday != day:
                day = time.gmtime().tm_yday; day_start = eq
            if eq < start_eq * 0.97 or eq > start_eq * 1.025:
                flatten(); print("lock/brake flatten", eq, flush=True); time.sleep(21600); continue
            if eq < day_start * 0.985:
                print("daily brake", flush=True); time.sleep(3600); continue
            rebalance(eq)
            time.sleep(21600)
        except Exception as e:
            print("loop err", repr(e), flush=True); time.sleep(300)

if __name__ == "__main__":
    main()
