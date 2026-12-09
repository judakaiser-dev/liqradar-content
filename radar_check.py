#!/usr/bin/env python3
"""News-Radar: stündlicher Schnell-Check, ob ein Eil-Video nötig ist.

Prüft:
  - Kurssprung: BTC/ETH in 60 Minuten > 3 %, XRP > 5 %
  - XRP-Liquidationen auf OKX > 3 Mio $ in 60 Minuten
  - Liquidations-Welle auf OKX: in 60 Minuten > 20 Mio $ oder eine Einzelliquidation > 1 Mio $
  - Termine aus events.json, die vor 25–95 Minuten stattfanden und noch nicht behandelt sind
  - Tageslimits aus radar_state.json: max. 3 Videos/Tag, 3 h Abstand zwischen Eil-Videos

Ausgabe: JSON auf stdout mit "trigger" (true/false), "reasons", "blocked_by" und "data".
Große News ohne Marktreaktion prüft der Agent zusätzlich per Websuche (siehe RADAR.md).
Usage: python3 radar_check.py            # nur prüfen
       python3 radar_check.py --record   # Eil-Video als erstellt verbuchen (nach Freigabe/Erstellung)
"""
import json, sys, time
from datetime import datetime, timezone, timedelta
from pathlib import Path

import liq_snapshot as L

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "radar_state.json"
EVENTS = ROOT / "events.json"
NOW = int(time.time() * 1000)
HOUR = 3600 * 1000
MAX_PER_DAY, MIN_GAP_H = 3, 3
TH_LIQ_HOUR, TH_LIQ_SINGLE = 20e6, 1e6
# Kurssprung-Schwellen je Coin (XRP schwankt stärker, daher höhere Schwelle)
TH_MOVE = {"BTC-USDT-SWAP": 3.0, "ETH-USDT-SWAP": 3.0, "XRP-USDT-SWAP": 5.0}


def berlin_date():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Berlin")).strftime("%Y-%m-%d")
    except Exception:  # ohne tzdata: Sommerzeit grob über den Monat
        m = datetime.now(timezone.utc).month
        return (datetime.now(timezone.utc) + timedelta(hours=2 if 4 <= m <= 10 else 1)).strftime("%Y-%m-%d")


def load(p, default):
    try:
        return json.loads(p.read_text())
    except Exception:
        return default


def move_60m(inst):
    c = L.get(f"{L.OKX}/market/candles", {"instId": inst, "bar": "5m", "limit": 13})["data"]
    c = c[::-1]  # alt -> neu
    o, last = float(c[0][1]), float(c[-1][4])
    hi, lo = max(float(x[2]) for x in c), min(float(x[3]) for x in c)
    return {"open_60m": o, "now": last, "chg_pct": round((last - o) / o * 100, 2),
            "range_pct": round((hi - lo) / lo * 100, 2)}


def liq_last_hour(ctval):
    tot = {"long": 0.0, "short": 0.0}; big = None; xrp = 0.0
    for coin in L.COINS:
        before = None
        for _ in range(15):
            p = {"instType": "SWAP", "uly": f"{coin}-USDT", "state": "filled", "limit": 100}
            if before: p["after"] = before
            data = L.get(f"{L.OKX}/public/liquidation-orders", p).get("data") or []
            det = data[0]["details"] if data else []
            if not det: break
            stop = False
            for x in det:
                ts = int(x["ts"])
                if ts < NOW - HOUR: stop = True; break
                usd = float(x["sz"]) * ctval.get(f"{coin}-USDT-SWAP", 0) * float(x["bkPx"])
                side = "long" if x["posSide"] == "long" else "short"
                tot[side] += usd
                if coin == "XRP": xrp += usd
                if not big or usd > big["usd"]:
                    big = {"coin": coin, "side": side, "usd": round(usd), "px": float(x["bkPx"]),
                           "time_utc": time.strftime("%H:%M", time.gmtime(ts / 1000))}
            if stop: break
            before = det[-1]["ts"]; time.sleep(0.1)
    return {"long_usd": round(tot["long"]), "short_usd": round(tot["short"]),
            "total_usd": round(tot["long"] + tot["short"]), "xrp_usd": round(xrp), "biggest": big}


def main():
    state = load(STATE, {})
    today = berlin_date()
    if state.get("date") != today:
        state = {"date": today, "videos_today": 0, "last_rush_utc": state.get("last_rush_utc")}

    if "--record" in sys.argv:
        state["videos_today"] += 1
        if "--morning" not in sys.argv:
            state["last_rush_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M")
        for ev in sys.argv:
            if ev.startswith("--event="):
                evs = load(EVENTS, [])
                for e in evs:
                    if e["id"] == ev.split("=", 1)[1]: e["covered"] = True
                EVENTS.write_text(json.dumps(evs, ensure_ascii=False, indent=1))
        STATE.write_text(json.dumps(state, indent=1))
        print(json.dumps(state)); return

    reasons, data = [], {}
    ctval = L.contract_values()
    for inst, th in TH_MOVE.items():
        m = move_60m(inst); data[inst] = m
        if abs(m["chg_pct"]) >= th:
            reasons.append(f"{inst.split('-')[0]} {m['chg_pct']:+.2f} % in 60 Min ({m['open_60m']:.4g} → {m['now']:.4g})")
    # XRP-Liquidationen separat (eigene, niedrigere Schwelle)
    
    lq = liq_last_hour(ctval); data["okx_liq_60m"] = lq
    if lq.get("xrp_usd", 0) >= 3e6:
        reasons.append(f"XRP-Liquidationen auf OKX: {lq['xrp_usd']/1e6:.1f} Mio $ in 60 Min")
    if lq["total_usd"] >= TH_LIQ_HOUR:
        reasons.append(f"Liquidations-Welle auf OKX: {lq['total_usd']/1e6:.1f} Mio $ in 60 Min")
    if lq["biggest"] and lq["biggest"]["usd"] >= TH_LIQ_SINGLE:
        b = lq["biggest"]; reasons.append(f"Einzelliquidation {b['coin']}-{b['side']} {b['usd']:,} $ um {b['time_utc']} UTC")

    due = []
    for e in load(EVENTS, []):
        t = int(datetime.fromisoformat(e["time_utc"].replace("Z", "+00:00")).timestamp() * 1000)
        if not e.get("covered") and 25 * 60000 <= NOW - t <= 95 * 60000:
            due.append(e); reasons.append(f"Termin: {e['name']} (id {e['id']})")
    data["events_due"] = due

    blocked = []
    if state["videos_today"] >= MAX_PER_DAY:
        blocked.append(f"Tageslimit erreicht ({state['videos_today']}/{MAX_PER_DAY})")
    if state.get("last_rush_utc"):
        last = datetime.fromisoformat(state["last_rush_utc"]).replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - last < timedelta(hours=MIN_GAP_H):
            blocked.append(f"Letztes Eil-Video vor < {MIN_GAP_H} h ({state['last_rush_utc']} UTC)")

    STATE.write_text(json.dumps(state, indent=1))
    print(json.dumps({"checked_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
                      "trigger": bool(reasons) and not blocked, "reasons": reasons,
                      "blocked_by": blocked, "state": state, "data": data}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
