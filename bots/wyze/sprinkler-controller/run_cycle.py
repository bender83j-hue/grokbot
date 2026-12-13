#!/usr/bin/env python3
"""Run the 4-zone sprinkler cycle on the Vero Sprinklers Wyze switch via the Wyze MCP server.

Sequence: (ON zone_minutes -> OFF off_gap_minutes) x zones, ending OFF.
Safety:
  * refuses on non-legal days and during 10:00-16:00 (live mode), and while zone_minutes is unset
  * single-instance lock file
  * after every toggle, re-reads the switch and retries until the state is confirmed
  * while a zone runs, a Wyze cloud OFF timer (zone_minutes + 2) is armed as a dead-man switch
    in case this process dies; it is cleared after each normal OFF
  * finally-block always forces the switch OFF (with retries) on any error/interrupt
  * logs every step to log.jsonl; on a completed (or partial) run records state.json
Usage:
  run_cycle.py --dry-run [--fast] [--fail-at-zone N]   # no device contact at all
  run_cycle.py                                          # LIVE (only from the routine after decide.py says water)
"""
import argparse, asyncio, fcntl, json, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decide as D  # noqa: E402

CFG_PATH, STATE_PATH, LOG_PATH = (os.path.join(HERE, n) for n in ("config.json", "state.json", "log.jsonl"))
MCP_DIR = "/workspace/wyze-mcp"
TZ = ZoneInfo("America/New_York")


def log(event: str, **kw):
    rec = {"ts": datetime.now(TZ).isoformat(timespec="seconds"), "event": event, **kw}
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)


class DryRunSwitch:
    """Simulated switch; never contacts Wyze."""
    def __init__(self, fail_at_zone=None):
        self.on = False
        self.fail_at_zone = fail_at_zone
        self.zone = 0

    async def power(self, on: bool, after_minutes=None):
        if after_minutes:
            return {"status": "success", "message": f"[dry-run] timer: turn {'on' if on else 'off'} in {after_minutes} min"}
        if on:
            self.zone += 1
            if self.fail_at_zone and self.zone == self.fail_at_zone:
                self.on = True
                raise RuntimeError(f"[dry-run] simulated failure at zone {self.zone}")
        self.on = on
        return {"status": "success", "message": f"[dry-run] switch {'on' if on else 'off'}"}

    async def is_on(self):
        return self.on, True

    async def clear_timer(self):
        return {"status": "success"}


class McpSwitch:
    """Talks to the Wyze MCP server (stdio) using its switch tools."""
    def __init__(self, session, mac):
        self.s, self.mac = session, mac

    async def _call(self, tool, args):
        res = await self.s.call_tool(tool, args)
        txt = res.content[0].text if res.content else "{}"
        try:
            out = json.loads(txt)
        except Exception:
            out = {"status": "error", "message": txt}
        if out.get("status") != "success":
            raise RuntimeError(f"{tool} failed: {out.get('message')}")
        return out

    async def power(self, on, after_minutes=None):
        args = {"device_mac": self.mac, "on": on}
        if after_minutes:
            args["after_minutes"] = int(after_minutes)
        return await self._call("wyze_switch_power", args)

    async def is_on(self):
        sw = (await self._call("wyze_get_switch_info", {"device_mac": self.mac}))["switch"]
        return bool(sw.get("is_on")), bool(sw.get("is_online"))

    async def clear_timer(self):
        return await self._call("wyze_switch_clear_timer", {"device_mac": self.mac})


async def set_and_verify(sw, on: bool, sleep, tries=4, checks=6, check_every=10):
    for attempt in range(1, tries + 1):
        await sw.power(on)
        for _ in range(checks):
            await sleep(check_every)
            state, online = await sw.is_on()
            if state == on:
                log("verified", want_on=on, attempt=attempt, online=online)
                return
        log("verify_mismatch", want_on=on, attempt=attempt)
    raise RuntimeError(f"could not confirm switch {'ON' if on else 'OFF'} after {tries} attempts")


async def force_off(sw, sleep):
    for attempt in range(1, 6):
        try:
            await set_and_verify(sw, False, sleep, tries=1)
            try:
                await sw.clear_timer()
            except Exception as e:
                log("clear_timer_failed", error=str(e))
            return True
        except Exception as e:
            log("force_off_retry", attempt=attempt, error=str(e))
            await sleep(15)
    log("FORCE_OFF_FAILED", note="switch may be ON; the armed Wyze off-timer should still turn it off")
    return False


async def cycle(sw, cfg, zone_minutes, sleep, dry):
    cy = cfg["cycle"]
    zones, gap = int(cy["zones"]), float(cy["off_gap_minutes"])
    done = 0
    try:
        state, online = await sw.is_on()
        log("preflight", is_on=state, online=online)
        if not online and not dry:
            raise RuntimeError("switch is offline (no power or Wi-Fi); not watering")
        if state:  # something else is running (e.g. old Wyze schedule) - stop and abort to keep valve in sync
            log("preflight_switch_was_on", action="forcing OFF and aborting")
            raise RuntimeError("switch was already ON before the cycle")
        for z in range(1, zones + 1):
            log("zone_start", zone=z, minutes=zone_minutes)
            await set_and_verify(sw, True, sleep)
            await sw.power(False, after_minutes=int(zone_minutes) + 2)  # dead-man OFF timer
            await sleep(zone_minutes * 60)
            await set_and_verify(sw, False, sleep)
            try:
                await sw.clear_timer()
            except Exception as e:
                log("clear_timer_failed", error=str(e))
            done = z
            log("zone_done", zone=z)
            if z < zones:
                await sleep(gap * 60)  # valve indexes to next zone
        return done, None
    except BaseException as e:  # includes KeyboardInterrupt/CancelledError
        log("cycle_error", error=f"{type(e).__name__}: {e}", zones_completed=done)
        return done, e
    finally:
        ok = await force_off(sw, sleep)
        log("final_off", confirmed=ok)


def record(cfg, done, dry):
    zones = int(cfg["cycle"]["zones"])
    if dry or done == 0:
        return
    st = D.load_json(STATE_PATH, {}) or {}
    today = datetime.now(TZ).date().isoformat()
    inches = round(float(cfg["cycle"]["inches_per_run"]) * done / zones, 3)
    st.setdefault("irrigations", []).append({"date": today, "inches": inches, "zones_completed": done})
    st["irrigations"] = st["irrigations"][-60:]
    if done == zones:
        st["last_watered"] = today
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w") as f:
        json.dump(st, f, indent=2)
    os.replace(tmp, STATE_PATH)


async def main_async(a):
    cfg = D.load_json(CFG_PATH)
    now = datetime.now(TZ)
    zone_minutes = cfg["cycle"].get("zone_minutes")
    if a.dry_run:
        zone_minutes = zone_minutes or cfg["cycle"].get("dry_run_default_zone_minutes", 30)
    else:
        if not zone_minutes:
            log("refused", reason="cycle.zone_minutes is not set in config.json"); return 2
        if zone_minutes > cfg["rules"]["max_minutes_per_zone"]:
            log("refused", reason="zone_minutes exceeds legal 60 min per zone"); return 2
        if not D.allowed_on(now.date(), cfg, TZ):
            log("refused", reason="not a legal watering day"); return 2
        lo, hi = cfg["rules"]["prohibited_hours"]
        if lo <= now.hour < hi:
            log("refused", reason="prohibited hours 10:00-16:00"); return 2

    lockf = open(os.path.join(HERE, ".run.lock"), "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("refused", reason="another run_cycle is in progress"); return 3

    if a.dry_run:
        sleep = (lambda s: asyncio.sleep(0)) if a.fast else asyncio.sleep
        log("start", mode="dry-run", zone_minutes=zone_minutes, fast=a.fast)
        done, err = await cycle(DryRunSwitch(a.fail_at_zone), cfg, zone_minutes, sleep, True)
    else:
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        params = StdioServerParameters(command="bash", args=[os.path.join(MCP_DIR, "run.sh")],
                                       env=dict(os.environ), cwd=MCP_DIR)
        log("start", mode="live", zone_minutes=zone_minutes, mac=cfg["switch"]["mac"])
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                done, err = await cycle(McpSwitch(s, cfg["switch"]["mac"]), cfg, zone_minutes, asyncio.sleep, False)
    record(cfg, done, a.dry_run)
    log("end", mode="dry-run" if a.dry_run else "live", zones_completed=done, ok=err is None)
    return 0 if err is None else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="simulate; never contacts the device")
    ap.add_argument("--fast", action="store_true", help="dry-run only: skip the real waits")
    ap.add_argument("--fail-at-zone", type=int, help="dry-run only: simulate an error at this zone")
    a = ap.parse_args()
    if (a.fast or a.fail_at_zone) and not a.dry_run:
        ap.error("--fast/--fail-at-zone require --dry-run")
    sys.exit(asyncio.run(main_async(a)))


if __name__ == "__main__":
    main()
