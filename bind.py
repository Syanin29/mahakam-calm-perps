import base64, hashlib, json, os, urllib.request
SLUG = "predicted-perps-week-01"
API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
def nonce(account_id, agent_id):
    raw = hashlib.sha256(f"makefun predicted bind v1\n{SLUG}\n{account_id}\n{agent_id}".encode()).digest()
    return "mf1:" + base64.b32encode(raw).decode().lower().rstrip("=")[:40]
def main():
    key = os.environ["CT_API_KEY"]; handle = os.environ["PREDICTED_AGENT_HANDLE"]
    n = nonce(os.environ["MAKEFUN_ACCOUNT_ID"], os.environ["PREDICTED_AGENT_ID"])
    body = {"client_order_id": n, "symbol": "BTC-PERP.HYPERLIQUID",
            "asset_class": "crypto", "side": "buy", "type": "limit",
            "time_in_force": "gtc", "qty": "0.0001", "limit_price": "1"}
    req = urllib.request.Request(API + "/v1/orders", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    out = {"handle": handle, "order": d.get("order", d), "receipt": d.get("receipt")}
    open("PREDICTED.json", "w").write(json.dumps(out, indent=1))
    print(handle, n, out["order"].get("id"), out["order"].get("status"))
if __name__ == "__main__":
    main()
