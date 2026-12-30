import sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

SIT_AND_RECORD = '''local plr = game.Players.LocalPlayer
local seat = workspace.Jeep.DriveSeat
local ch = workspace.Jeep.Chassis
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
local old = workspace:FindFirstChild("JeepTrace") if old then old:Destroy() end
local sv = Instance.new("StringValue") sv.Name = "JeepTrace" sv.Parent = workspace
local rec = tick()
task.spawn(function()
	while tick() - rec < 11 do
		local v = ch.AssemblyLinearVelocity
		sv.Value = sv.Value .. string.format("%.1f|%.0f ", tick() - rec, v.Magnitude)
		task.wait(0.25)
	end
end)
local lv = ch.CFrame.lookVector
return "seated=true heading0=" .. string.format("%.0f", math.deg(math.atan2(-lv.X, -lv.Z)))'''

READ = '''local sv = workspace:FindFirstChild("JeepTrace")
local ch = workspace.Jeep.Chassis
local lv = ch.CFrame.lookVector
local v = ch.AssemblyLinearVelocity
return "TRACE=" .. (sv and sv.Value or "none")
	.. " || headingEnd=" .. string.format("%.0f", math.deg(math.atan2(-lv.X, -lv.Z)))
	.. " upY=" .. string.format("%.2f", ch.CFrame.UpVector.Y)
	.. " fwd=" .. string.format("%.1f", -ch.CFrame:vectorToObjectSpace(v).Z)
	.. " y=" .. string.format("%.1f", ch.Position.Y)'''

steps = [
    {"tool": "start_stop_play", "arguments": {"is_start": True, "studio_id": STUDIO}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": SIT_AND_RECORD}},
    {"tool": "user_keyboard_input", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "actions": [
        {"action": "wait", "wait_time_ms": 500},
        {"action": "keyDown", "key_code": "W"}, {"action": "wait", "wait_time_ms": 2500},
        {"action": "keyDown", "key_code": "A"}, {"action": "wait", "wait_time_ms": 700},
        {"action": "keyUp", "key_code": "A"}, {"action": "keyUp", "key_code": "W"},
        {"action": "wait", "wait_time_ms": 1300}]}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Client", "studio_id": STUDIO, "code": READ}},
    {"tool": "start_stop_play", "arguments": {"is_start": False, "studio_id": STUDIO}},
]

res = run("Roblox_Studio", steps, wait=180)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:150])
    print((r.get("output", "") or "")[:900])
