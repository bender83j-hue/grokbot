#!/usr/bin/env python3
"""Weather-aware watering decision for the Vero Sprinklers switch.

Prints one JSON object: water (bool), reason, rain numbers, deficit, days_since_last, etc.
Weather: Open-Meteo (free, no key). Read-only: never touches the Wyze switch.

Model (UF/IFAS "checkbook" style soil-water balance, inches):
  turf ET = ET0 (FAO-56, Open-Meteo) x monthly turf crop coefficient Kc
  rain counts only on days with >= min_effective_rain_in; the root-zone "bucket"
  (root_zone_capacity_in) cannot hold more than full, so excess rain drains.
  Water on a legal day when:
    a) deficit (incl. today's ET) minus likely rain next 48h >= trigger_deficit_in, or
    b) the lawn would run past bucket capacity before the next legal day, or
    c) skipping would exceed max_days_without_water since the last real wetting
       (irrigation or a rain day >= wetting_rain_in), unless >= rain_skip_next48h_in
       of rain is likely in the next 48h.
  Skip when >= rain_skip_next48h_in of rain is likely in 48h, or in 72h if the
  deficit stays under capacity until it arrives (rain probability-weighted).
Usage: decide.py [--date YYYY-MM-DD] [--config config.json] [--state state.json]
"""
import argparse, json, os, sys, urllib.parse, urllib.request
from datetime import date, datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_json(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def is_dst(d: date, tz: ZoneInfo) -> bool:
    return bool(datetime.combine(d, dtime(12, 0), tz).dst())


def allowed_on(d: date, cfg: dict, tz: ZoneInfo) -> bool:
    r = cfg["rules"]
    days = r["allowed_weekdays_dst"] if is_dst(d, tz) else r["allowed_weekdays_est"]
    return WEEKDAYS[d.weekday()] in days


def next_allowed(d: date, cfg, tz) -> date:
    n = d + timedelta(days=1)
    while not allowed_on(n, cfg, tz):
        n += timedelta(days=1)
    return n


def fetch_weather(cfg: dict) -> dict:
    s, lg = cfg["site"], cfg["logic"]
    q = {
        "latitude": s["latitude"], "longitude": s["longitude"], "timezone": s["timezone"],
        "daily": "precipitation_sum,et0_fao_evapotranspiration,precipitation_probability_max",
        "hourly": "precipitation,precipitation_probability",
        "past_days": min(int(lg["lookback_days"]) + 1, 92), "forecast_days": 8,
        "precipitation_unit": "inch",
    }
    url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(q)
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                data = json.load(r)
            data["_url"] = url
            return data
        except Exception as e:  # retry transient network errors
            last = e
    raise RuntimeError(f"weather fetch failed: {last}")


def decide(today: date, now: datetime, cfg: dict, state: dict, wx: dict) -> dict:
    tz = ZoneInfo(cfg["site"]["timezone"])
    lg, cy = cfg["logic"], cfg["cycle"]
    cap, trig = lg["root_zone_capacity_in"], lg["trigger_deficit_in"]
    min_rain, wet_rain = lg["min_effective_rain_in"], lg["wetting_rain_in"]
    kc = lambda d: float(lg["kc_by_month"][str(d.month)])

    dly = wx["daily"]
    days = [date.fromisoformat(t) for t in dly["time"]]
    rain = {d: (v or 0.0) for d, v in zip(days, dly["precipitation_sum"])}
    et0 = {d: (v or 0.0) for d, v in zip(days, dly["et0_fao_evapotranspiration"])}
    prob = {d: (v if v is not None else 100) for d, v in zip(days, dly["precipitation_probability_max"])}

    # Irrigation history from state (applied depth per date)
    irr = {}
    for e in state.get("irrigations", []):
        irr[date.fromisoformat(e["date"])] = irr.get(date.fromisoformat(e["date"]), 0) + float(e.get("inches", 0))

    # --- soil-water balance over the lookback, through yesterday (observed/model-analysis rain) ---
    start = today - timedelta(days=int(lg["lookback_days"]))
    deficit = 0.0  # assume bucket full at start of lookback (documented assumption)
    last_wet = None
    for i in range((today - start).days):
        d = start + timedelta(days=i)
        if d not in et0:
            continue
        deficit = min(cap, deficit + et0[d] * kc(d))  # an empty bucket can't lose more
        r = rain[d] if rain[d] >= min_rain else 0.0
        deficit = max(0.0, deficit - r - irr.get(d, 0.0))
        if irr.get(d, 0) > 0 or rain[d] >= wet_rain:
            last_wet = d

    # Today: add today's ET (watering happens pre-dawn, so today's demand is on top)
    etc_today = et0.get(today, 0.0) * kc(today)
    deficit_today = deficit + etc_today

    # Rain numbers
    hr_t = [datetime.fromisoformat(t).replace(tzinfo=tz) for t in wx["hourly"]["time"]]
    hr_p = [v or 0.0 for v in wx["hourly"]["precipitation"]]
    hr_prob = [v if v is not None else 100 for v in wx["hourly"]["precipitation_probability"]]
    past24 = sum(p for t, p in zip(hr_t, hr_p) if now - timedelta(hours=24) <= t < now)
    next24 = sum(p for t, p in zip(hr_t, hr_p) if now <= t < now + timedelta(hours=24))
    next24_likely = sum(p * pr / 100 for t, p, pr in zip(hr_t, hr_p, hr_prob) if now <= t < now + timedelta(hours=24))
    next48_likely = sum(p * pr / 100 for t, p, pr in zip(hr_t, hr_p, hr_prob) if now <= t < now + timedelta(hours=48))
    next72_likely = sum(p * pr / 100 for t, p, pr in zip(hr_t, hr_p, hr_prob) if now <= t < now + timedelta(hours=72))
    yday = today - timedelta(days=1)

    # Projection to the next legal day (probability-weighted rain)
    nxt = next_allowed(today, cfg, tz)
    proj = deficit_today
    for i in range(1, (nxt - today).days):
        d = today + timedelta(days=i)
        if d in et0:
            proj += et0[d] * kc(d)
            r = rain[d] * prob[d] / 100
            proj = max(0.0, proj - (r if r >= min_rain else 0.0))

    days_since = (today - last_wet).days if last_wet else None
    gap_if_skip = (days_since + (nxt - today).days) if days_since is not None else None

    legal = allowed_on(today, cfg, tz)
    zone_min = cy.get("zone_minutes")
    run_min = (zone_min or cy.get("dry_run_default_zone_minutes", 30))
    total = cy["zones"] * run_min + (cy["zones"] - 1) * cy["off_gap_minutes"]
    fh, fm = map(int, cy["finish_by"].split(":"))
    finish = datetime.combine(today, dtime(fh, fm), tz)
    start_at = finish - timedelta(minutes=total + 1)  # 1 min margin for the final off

    reasons = []
    water = False
    if not legal:
        reasons.append(f"{WEEKDAYS[today.weekday()]} is not a legal watering day ({'DST' if is_dst(today, tz) else 'EST'} schedule for an even address); next legal day {nxt}")
    else:
        need_now = deficit_today - next48_likely >= trig
        dry_before_next = proj > cap
        force = gap_if_skip is not None and gap_if_skip > lg["max_days_without_water"] and next48_likely < lg["rain_skip_next48h_in"]
        if next48_likely >= lg["rain_skip_next48h_in"] and not dry_before_next:
            reasons.append(f"skip: {next48_likely:.2f} in of rain likely in next 48h")
        elif force:
            water = True
            reasons.append(f"max-interval rule: {days_since} days since last soaking; skipping makes it {gap_if_skip} > {lg['max_days_without_water']}")
        elif next72_likely >= lg["rain_skip_next48h_in"] and deficit_today + 2 * etc_today <= cap:
            reasons.append(f"skip: {next72_likely:.2f} in of rain likely within 72h and deficit stays <= {cap} in until then")
        elif need_now:
            water = True
            reasons.append(f"deficit {deficit_today:.2f} in minus likely rain {next48_likely:.2f} in >= trigger {trig} in")
        elif dry_before_next:
            water = True
            reasons.append(f"lawn would reach {proj:.2f} in deficit (> {cap} in root-zone capacity) before next legal day {nxt}")
        else:
            reasons.append(f"skip: deficit {deficit_today:.2f} in < trigger {trig} in, projected {proj:.2f} in by {nxt} (capacity {cap} in)"
                           + (f", {days_since} days since last soaking" if days_since is not None else ""))
    if water and zone_min is None:
        reasons.append("NOTE: zone_minutes not configured; live run will refuse until set")
    if days_since is None:
        reasons.append(f"no irrigation or >= {wet_rain} in rain day in last {lg['lookback_days']} days on record (state.json empty)")

    return {
        "date": today.isoformat(),
        "evaluated_at": now.isoformat(timespec="minutes"),
        "water": water,
        "reason": "; ".join(reasons),
        "legal_day": legal,
        "season_schedule": "DST (Thu/Sun)" if is_dst(today, tz) else "EST (Sun only)",
        "next_legal_day": nxt.isoformat(),
        "rain_in": {
            "past_24h": round(past24, 2),
            "yesterday": round(rain.get(yday, 0.0), 2),
            "next_24h_forecast": round(next24, 2),
            "next_24h_likely": round(next24_likely, 2),
            "next_48h_likely": round(next48_likely, 2),
            "next_72h_likely": round(next72_likely, 2),
            "last_7_days": round(sum(rain.get(today - timedelta(days=i), 0) for i in range(1, 8)), 2),
        },
        "et": {"et0_today_in": round(et0.get(today, 0.0), 3), "kc": kc(today), "turf_et_today_in": round(etc_today, 3)},
        "deficit_in": round(deficit_today, 2),
        "projected_deficit_next_legal_day_in": round(proj, 2),
        "days_since_last": days_since,
        "last_soaking_date": last_wet.isoformat() if last_wet else None,
        "last_watered": state.get("last_watered"),
        "schedule": {"zone_minutes": zone_min, "total_minutes": total,
                     "start_at": start_at.strftime("%H:%M"), "finish_by": cy["finish_by"],
                     "zone_minutes_is_placeholder": zone_min is None},
        "weather_source": "Open-Meteo forecast API (past days = model analysis)",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--config", default=os.path.join(HERE, "config.json"))
    ap.add_argument("--state", default=os.path.join(HERE, "state.json"))
    a = ap.parse_args()
    cfg = load_json(a.config)
    state = load_json(a.state, {}) or {}
    tz = ZoneInfo(cfg["site"]["timezone"])
    now = datetime.now(tz)
    today = date.fromisoformat(a.date) if a.date else now.date()
    try:
        wx = fetch_weather(cfg)
        out = decide(today, now, cfg, state, wx)
    except Exception as e:
        out = {"date": today.isoformat(), "water": False, "error": str(e),
               "reason": f"weather unavailable ({e}); not watering automatically, notify owner"}
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
