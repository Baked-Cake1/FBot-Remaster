import json, sys, base64
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

# drive, capture, release
job = run("Roblox_Studio", [
    {"tool":"user_keyboard_input","arguments":{"datamodel_type":"Client","studio_id":STUDIO,"actions":[
        {"action":"keyDown","key_code":"W"},{"action":"wait","wait_time_ms":1800}]}},
    {"tool":"screen_capture","arguments":{"datamodel_type":"Client","studio_id":STUDIO,"capture_id":"SpeedoFinal"}},
    {"tool":"user_keyboard_input","arguments":{"datamodel_type":"Client","studio_id":STUDIO,"actions":[{"action":"keyUp","key_code":"W"}]}}
], wait=120)

# find the screen_capture result
b64 = None
for r in job["results"]:
    if r["tool"] == "screen_capture" and r.get("output"):
        txt = r["output"]
        try:
            obj = json.loads(txt)
            b64 = obj.get("data")
        except Exception:
            # maybe embedded json
            import re
            m = re.search(r'"data":\s*"([^"]+)"', txt)
            if m: b64 = m.group(1)

if b64:
    # strip prefix if present
    if "," in b64:
        b64 = b64.split(",",1)[1]
    with open("/home/user/speedo_driving.jpg","wb") as f:
        f.write(base64.b64decode(b64))
    print("saved speedo_driving.jpg bytes=", len(base64.b64decode(b64)))
else:
    print("NO IMAGE FOUND")
    print(str(job)[:500])
