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

CHECK_ALIVE = '''local pg = game.Players.LocalPlayer:FindFirstChild("PlayerGui")
local clone = pg and pg:FindFirstChild("LocalCarScript")
local ch = workspace.Jeep.Chassis
local bv = ch:FindFirstChild("BodyVelocity")
local bav = ch:FindFirstChild("BodyAngularVelocity")
local thrusts = 0
for _, t in pairs(workspace.Jeep:GetChildren()) do
	if t.Name == "Thruster" and t:FindFirstChild("BodyThrust") then thrusts = thrusts + 1 end
end
local seat = workspace.Jeep.DriveSeat
return "clone=" .. tostring(clone ~= nil) .. " bv=" .. tostring(bv ~= nil) .. " bav=" .. tostring(bav ~= nil)
	.. " bodyThrusts=" .. thrusts .. " throttle=" .. seat.Throttle .. " steer=" .. seat.Steer
	.. " spd=" .. string.format("%.1f", ch.AssemblyLinearVelocity.Magnitude) .. " y=" .. string.format("%.1f", ch.Position.Y)'''

steps = [
    {"tool": "start_stop_play", "arguments": {"is_start": True, "studio_id": STUDIO}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": SIT}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": CHECK_ALIVE}},
    {"tool": "user_keyboard_input", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "actions": [
        {"action": "wait", "wait_time_ms": 400},
        {"action": "keyDown", "key_code": "W"}, {"action": "wait", "wait_time_ms": 1500}]}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": CHECK_ALIVE}},
    {"tool": "start_stop_play", "arguments": {"is_start": False, "studio_id": STUDIO}},
]

res = run("Roblox_Studio", steps, wait=180)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:200])
    print((r.get("output", "") or "")[:600])
