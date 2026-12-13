"""Read-only probe of the Vero Sprinklers switch schedule. Uses cached token only (never password login)."""
import json, os, sys
sys.path.insert(0, "/workspace/wyze-mcp/src")
from wyze_sdk import Client
from mcp_wyze_server import token_cache as tc
from mcp_wyze_server import server as S

c = tc.load()
if not c: sys.exit("no cached token; refusing password login")
cl = Client(token=c["access_token"], refresh_token=c["refresh_token"])
cl._user_id = c.get("user_id")
S._hook_session(cl)
try:
    cl.user_get_info()
except Exception as e:
    if not S._is_token_error(e): raise
    cl.refresh_token()

def red(o):
    if isinstance(o, dict): return {k: ("<redacted>" if "token" in k.lower() else red(v)) for k, v in o.items()}
    if isinstance(o, list): return [red(x) for x in o]
    return o

raw = [d for d in S._raw_device_list(cl) if (d.get("nickname") or "").lower().startswith("vero sprink")]
print("RAW:", json.dumps(red(raw), indent=1, default=str)[:4000])
sw = raw[0]; mac = sw["mac"]; model = sw["product_model"]
api = cl._api_client()
def tryit(name, fn):
    try:
        r = fn(); print(f"--- {name}:", json.dumps(red(r.data if hasattr(r, 'data') else r), default=str)[:3000])
    except Exception as e:
        print(f"--- {name}: ERR {type(e).__name__}: {str(e)[:300]}")
tryit("timer1", lambda: api.get_device_timer(mac=mac, action_type=1))
tryit("timer0", lambda: api.get_device_timer(mac=mac, action_type=0))
from wyze_sdk.models.devices import Switch
tryit("iot_prop", lambda: cl._sirius_client().get_iot_prop(did=mac, keys=[p.pid for p in Switch.props().values()]))
for ep, extra in [("/app/v2/auto/get_auto_list", {}), ("/app/v2/auto_group/get_list", {}),
                  ("/app/v2/auto/get_auto_list", {"device_mac": mac}),
                  ("/app/v2/device/get_device_Info", {"device_mac": mac, "device_model": model, "sv": "81d1abc794ba45a39fdd21233d621e84"})]:
    tryit(ep + str(list(extra)), lambda: api.api_call(ep, json=dict(extra)))
