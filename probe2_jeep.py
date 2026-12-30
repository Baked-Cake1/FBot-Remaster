import sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

SIT = '''local plr = game.Players.LocalPlayer
local seat = workspace.Jeep.DriveSeat
local t0 = tick()
local hum
while tick() - t0 < 8 do
	local c = plr.Character
	hum = c and c:FindFirstChildOfClass("Humanoid")
	if hum and hum.SeatPart == seat then break end
	if hum then pcall(function() seat:Sit(hum) end) end
	task.wait(0.3)
end
if not (hum and hum.SeatPart == seat) then return "SIT FAILED" end
return "seated=true"'''

PROBE = '''local car = workspace.Jeep
local ch = car.Chassis
local seat = car.DriveSeat
local bv = ch:FindFirstChild("BodyVelocity")
local bav = ch:FindFirstChild("BodyAngularVelocity")
local state1 = "throttle=" .. seat.Throttle
	.. " speedStat=" .. car.Configurations.Speed.Value
	.. " bvForce=" .. tostring(bv and bv.maxForce)
	.. " bavTorque=" .. tostring(bav and bav.maxTorque)
	.. " spd=" .. string.format("%.1f", ch.AssemblyLinearVelocity.Magnitude)
-- manual velocity responsiveness: legacy setter
local look = ch.CFrame.lookVector
ch.Velocity = look * 20
task.wait(0.4)
local fwd1 = -ch.CFrame:vectorToObjectSpace(ch.Velocity).Z
-- and the modern setter
ch.AssemblyLinearVelocity = ch.CFrame.lookVector * 20
task.wait(0.4)
local fwd2 = -ch.CFrame:vectorToObjectSpace(ch.AssemblyLinearVelocity).Z
return state1
	.. " || legacyVelFwd=" .. string.format("%.1f", fwd1)
	.. " modernVelFwd=" .. string.format("%.1f", fwd2)
	.. " bvForceAfter=" .. tostring(bv and bv.maxForce)
	.. " throttleStill=" .. seat.Throttle'''

steps = [
    {"tool": "start_stop_play", "arguments": {"is_start": True, "studio_id": STUDIO}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": SIT}},
    {"tool": "user_keyboard_input", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "actions": [
        {"action": "keyDown", "key_code": "W"}, {"action": "wait", "wait_time_ms": 900}]}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": PROBE}},
    {"tool": "user_keyboard_input", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "actions": [
        {"action": "keyUp", "key_code": "W"}]}},
    {"tool": "start_stop_play", "arguments": {"is_start": False, "studio_id": STUDIO}},
]

res = run("Roblox_Studio", steps, wait=180)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:150])
    print((r.get("output", "") or "")[:800])
