import sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

DAMP_SRC = '''-- JeepPushDamp: stops the Jeep endlessly spinning when pushed by a character.
-- Only active while the driver seat is empty; the drive script owns handling when occupied.
local RunService = game:GetService("RunService")
local jeep = script.Parent
local chassis = jeep:WaitForChild("Chassis")
local seat = jeep:WaitForChild("DriveSeat")

local DAMP = 6 -- exponential decay per second; higher = stops faster
local EPS = 0.05

local function claimOwnership()
	pcall(function()
		if chassis:IsA("BasePart") and not chassis.Anchored then
			chassis:SetNetworkOwner(nil) -- idle Jeep simulates on the server
		end
	end)
end

claimOwnership()
seat:GetPropertyChangedSignal("Occupant"):Connect(function()
	if not seat.Occupant then
		claimOwnership()
	end
end)

RunService.Heartbeat:Connect(function(dt)
	if seat.Occupant then return end
	local av = chassis.AssemblyAngularVelocity
	local damped = av * math.exp(-DAMP * dt)
	if damped.Magnitude < EPS then
		damped = Vector3.zero
	end
	chassis.AssemblyAngularVelocity = damped
end)'''

CREATE = '''local jeep = workspace:FindFirstChild("Jeep")
if not jeep then return "NO JEEP" end
local old = jeep:FindFirstChild("JeepPushDamp")
if old then old:Destroy() end
local s = Instance.new("Script")
s.Name = "JeepPushDamp"
s.Source = [==[''' + DAMP_SRC + ''']==]
s.Parent = jeep
local f = loadstring(s.Source, "damp")
return "created JeepPushDamp syntax=" .. (f and "OK" or "ERR")'''

steps = [
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Edit", "studio_id": STUDIO, "code": CREATE}},
]
res = run("Roblox_Studio", steps, wait=60)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:200])
    print((r.get("output", "") or "")[:300])
