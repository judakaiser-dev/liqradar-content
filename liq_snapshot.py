#!/usr/bin/env python3
"""Morgendlicher Markt-Snapshot für den Content-Agenten (Datenbasis wie LIQRADAR).

Quellen (öffentlich, ohne API-Key): OKX (Liquidationen, Kurse, Funding) und
Hyperliquid (Funding, Open Interest). Bybit/Binance sperren Cloud-Server aus den USA.
Ausgabe: JSON auf stdout.
"""
import json, time, urllib.request, urllib.parse

OKX = "https://www.okx.com/api/v5"
HL = "https://api.hyperliquid.xyz/info"
COINS = ["BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ADA", "AVAX", "LINK", "SUI"]
NOW_MS = int(time.time() * 1000)
DAY_MS = 24 * 3600 * 1000


def get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "snapshot"}), timeout=20) as r:
        return json.load(r)


def post(url, body):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def contract_values():
    d = get(f"{OKX}/public/instruments", {"instType": "SWAP"})["data"]
    return {i["instId"]: float(i["ctVal"]) for i in d if i.get("ctVal")}


def liquidations(coin, ctval):
    """Liquidationen der letzten 24 h auf OKX für COIN-USDT-SWAP (paginiert)."""
    inst = f"{coin}-USDT-SWAP"
    out, before = [], None
    for _ in range(80):
        p = {"instType": "SWAP", "uly": f"{coin}-USDT", "state": "filled", "limit": 100}
        if before:
            p["after"] = before
        data = get(f"{OKX}/public/liquidation-orders", p).get("data") or []
        det = data[0]["details"] if data else []
        if not det:
            break
        for x in det:
            ts = int(x["ts"])
            if ts < NOW_MS - DAY_MS:
                return out, 24.0
            usd = float(x["sz"]) * ctval.get(inst, 0) * float(x["bkPx"])
            out.append({"ts": ts, "side": "long" if x["posSide"] == "long" else "short", "usd": usd, "px": float(x["bkPx"])})
        before = det[-1]["ts"]
        time.sleep(0.12)
    oldest = min((l["ts"] for l in out), default=NOW_MS)
    return out, round((NOW_MS - oldest) / 3600000, 1)


def main():
    ctval = contract_values()
    tick = {t["instId"]: t for t in get(f"{OKX}/market/tickers", {"instType": "SWAP"})["data"]}

    def chg(t):
        o = float(t["open24h"] or 0)
        return (float(t["last"]) / o - 1) * 100 if o else 0.0

    # Top-Mover unter liquiden USDT-Perps (>= 20 Mio. $ Umsatz)
    movers = []
    for iid, t in tick.items():
        if not iid.endswith("-USDT-SWAP"):
            continue
        vol_usd = float(t["volCcy24h"] or 0) * float(t["last"] or 0)
        if vol_usd >= 20e6:
            movers.append({"coin": iid.split("-")[0], "chg24h": round(chg(t), 2), "vol24h_usd": round(vol_usd)})
    movers.sort(key=lambda m: m["chg24h"])

    coins, all_liqs = {}, []
    for c in COINS:
        t = tick.get(f"{c}-USDT-SWAP")
        if not t:
            continue
        liqs, covered_h = liquidations(c, ctval)
        all_liqs += [dict(l, coin=c) for l in liqs]
        try:
            fr = float(get(f"{OKX}/public/funding-rate", {"instId": f"{c}-USDT-SWAP"})["data"][0]["fundingRate"]) * 100
        except Exception:
            fr = None
        coins[c] = {
            "price": float(t["last"]), "chg24h": round(chg(t), 2),
            "high24h": float(t["high24h"]), "low24h": float(t["low24h"]),
            "okx_funding_pct": None if fr is None else round(fr, 4),
            "liq_long_usd": round(sum(l["usd"] for l in liqs if l["side"] == "long")),
            "liq_short_usd": round(sum(l["usd"] for l in liqs if l["side"] == "short")),
            "liq_count": len(liqs), "liq_hours_covered": covered_h,
        }

    # Hyperliquid: Funding + Open Interest
    try:
        meta, ctxs = post(HL, {"type": "metaAndAssetCtxs"})
        for a, x in zip(meta["universe"], ctxs):
            if a["name"] in coins:
                coins[a["name"]]["hl_funding_pct_1h"] = round(float(x["funding"]) * 100, 4)
                coins[a["name"]]["hl_oi_usd"] = round(float(x["openInterest"]) * float(x["markPx"]))
    except Exception as e:
        coins["_hl_error"] = str(e)

    biggest = sorted(all_liqs, key=lambda l: -l["usd"])[:5]
    tl = sum(l["usd"] for l in all_liqs if l["side"] == "long")
    ts_ = sum(l["usd"] for l in all_liqs if l["side"] == "short")
    print(json.dumps({
        "generated_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
        "source_note": "Liquidationen nur OKX (Ausschnitt des Gesamtmarkts), Funding OKX/Hyperliquid",
        "okx_liq_24h": {"long_usd": round(tl), "short_usd": round(ts_), "long_share_pct": round(tl / (tl + ts_) * 100, 1) if tl + ts_ else None},
        "biggest_liquidations": [{**b, "usd": round(b["usd"]), "time_utc": time.strftime("%d.%m. %H:%M", time.gmtime(b["ts"] / 1000))} for b in biggest],
        "coins": coins,
        "top_losers": movers[:5],
        "top_gainers": movers[-5:][::-1],
    }, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
