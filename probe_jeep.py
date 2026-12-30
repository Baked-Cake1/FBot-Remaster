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
local stats = car.Configurations
local ok, res = pcall(function()
	local Raycast = require(car.CarScript.RaycastModule)
	local hit, position = Raycast.new((ch.CFrame * CFrame.new(0, 0, (ch.Size.Z / 2) - 1)).p, ch.CFrame:vectorToWorldSpace(Vector3.new(0, -1, 0)) * (stats.Height.Value + 0.2))
	return hit, position
end)
local hit = ok and res
local pg = game.Players.LocalPlayer:FindFirstChild("PlayerGui")
local clone = pg and pg:FindFirstChild("LocalCarScript")
local bv = ch:FindFirstChild("BodyVelocity")
local bav = ch:FindFirstChild("BodyAngularVelocity")
local ys = {}
for i = 1, 6 do table.insert(ys, string.format("%.2f", ch.Position.Y)) task.wait(0.1) end
local m = 0
for _, p in pairs(car:GetChildren()) do if p:IsA("BasePart") then m = m + p:GetMass() end end
return "rayOk=" .. tostring(ok) .. " grounded=" .. tostring(hit ~= nil and hit.CanCollide)
	.. " height=" .. stats.Height.Value .. " susp=" .. stats.Suspension.Value .. " bounce=" .. stats.Bounce.Value
	.. " cloneDisabled=" .. tostring(clone and clone.Disabled)
	.. " bvForce=" .. tostring(bv and bv.maxForce) .. " bavTorque=" .. tostring(bav and bav.maxTorque)
	.. " mass=" .. string.format("%.0f", m)
	.. " throttle=" .. car.DriveSeat.Throttle
	.. " Ytrace=" .. table.concat(ys, ",")'''

steps = [
    {"tool": "start_stop_play", "arguments": {"is_start": True, "studio_id": STUDIO}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": SIT}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": PROBE}},
    {"tool": "start_stop_play", "arguments": {"is_start": False, "studio_id": STUDIO}},
]

res = run("Roblox_Studio", steps, wait=180)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:150])
    print((r.get("output", "") or "")[:800])
