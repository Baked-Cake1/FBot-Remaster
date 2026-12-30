import sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

SERVER_SRC = '''-- FistServer: guard pose via joint C0 (replicates), punch swing, damage + slight knockback
local Players = game:GetService("Players")
local tool = script.Parent
local remote = tool:WaitForChild("PunchRemote")

local DAMAGE = 15
local REACH = 6.5
local COOLDOWN = 0.45
local KNOCK_H = 10
local KNOCK_UP = 3

local SH_GUARD = -55   -- degrees, X axis; negative = arm forward (R15)
local EL_GUARD = -55
local SH_PUNCH = -95
local EL_PUNCH = -8

local lastPunch = {}

local function motorsFor(character)
	local m = {}
	local hum = character:FindFirstChildOfClass("Humanoid")
	if not hum then return nil end
	if hum.RigType == Enum.HumanoidRigType.R15 then
		local ru = character:FindFirstChild("RightUpperArm")
		local lu = character:FindFirstChild("LeftUpperArm")
		local rl = character:FindFirstChild("RightLowerArm")
		local ll = character:FindFirstChild("LeftLowerArm")
		m = {
			rSh = ru and ru:FindFirstChild("RightShoulder"),
			lSh = lu and lu:FindFirstChild("LeftShoulder"),
			rEl = rl and rl:FindFirstChild("RightElbow"),
			lEl = ll and ll:FindFirstChild("LeftElbow"),
		}
	else
		local torso = character:FindFirstChild("Torso")
		if torso then
			m = {
				rSh = torso:FindFirstChild("Right Shoulder"),
				lSh = torso:FindFirstChild("Left Shoulder"),
			}
		end
	end
	if not (m.rSh and m.lSh) then return nil end
	return m
end

local function findTarget(attacker)
	local root = attacker:FindFirstChild("HumanoidRootPart")
	if not root then return nil end
	local look = root.CFrame.LookVector
	local origin = root.Position + Vector3.new(0, 1, 0)
	local best, bestScore = nil, nil
	local function consider(model, hum, hr)
		if model == attacker or hum.Health <= 0 then return end
		local to = (hr.Position + Vector3.new(0, 0.5, 0)) - origin
		local d = to.Magnitude
		if d > REACH then return end
		local dir = (d > 0.01) and to.Unit or look
		if dir:Dot(look) < 0.3 then return end
		local score = d - dir:Dot(look)
		if (not bestScore) or (score < bestScore) then best, bestScore = model, score end
	end
	for _, pl in pairs(Players:GetPlayers()) do
		local c = pl.Character
		local hum = c and c:FindFirstChildOfClass("Humanoid")
		local hr = c and c:FindFirstChild("HumanoidRootPart")
		if hum and hr then consider(c, hum, hr) end
	end
	for _, mod in pairs(workspace:GetChildren()) do
		if mod:IsA("Model") and not Players:GetPlayerFromCharacter(mod) then
			local hum = mod:FindFirstChildOfClass("Humanoid")
			local hr = mod and mod:FindFirstChild("HumanoidRootPart")
			if hum and hr then consider(mod, hum, hr) end
		end
	end
	return best
end

local function applyGuard(character, m)
	local d = m.defaults
	m.rSh.C0 = d.rSh * CFrame.Angles(math.rad(SH_GUARD), 0, 0)
	m.lSh.C0 = d.lSh * CFrame.Angles(math.rad(SH_GUARD), 0, 0)
	if m.rEl and d.rEl then m.rEl.C0 = d.rEl * CFrame.Angles(math.rad(EL_GUARD), 0, 0) end
	if m.lEl and d.lEl then m.lEl.C0 = d.lEl * CFrame.Angles(math.rad(EL_GUARD), 0, 0) end
end

local function punchSwing(m)
	local d = m.defaults
	task.spawn(function()
		m.rSh.C0 = d.rSh * CFrame.Angles(math.rad(SH_PUNCH), 0, 0)
		if m.rEl and d.rEl then m.rEl.C0 = d.rEl * CFrame.Angles(math.rad(EL_PUNCH), 0, 0) end
		task.wait(0.09)
		applyGuard(m.character, m)
	end)
end

tool.Equipped:Connect(function()
	local character = tool.Parent
	local m = motorsFor(character)
	if not m then return end
	m.character = character
	m.defaults = {
		rSh = m.rSh.C0, lSh = m.lSh.C0,
		rEl = m.rEl and m.rEl.C0, lEl = m.lEl and m.lEl.C0,
	}
	tool:SetAttribute("MotorDefaults", true)
	local hum = character:FindFirstChildOfClass("Humanoid")
	local anim = hum and hum:FindFirstChildOfClass("Animator")
	if anim then
		for _, tr in pairs(anim:GetPlayingAnimationTracks()) do
			local ok, lower = pcall(function() return tr.Name:lower() end)
			if ok and lower:find("tool") then tr:Stop(0) end
		end
	end
	applyGuard(character, m)
	tool:SetAttribute("GuardMotors", m)
end)

tool.Unequipped:Connect(function()
	local m = tool:GetAttribute("GuardMotors")
	if typeof(m) == "table" and m.defaults then
		local d = m.defaults
		pcall(function()
			m.rSh.C0 = d.rSh m.lSh.C0 = d.lSh
			if m.rEl and d.rEl then m.rEl.C0 = d.rEl end
			if m.lEl and d.lEl then m.lEl.C0 = d.lEl end
		end)
	end
	tool:SetAttribute("GuardMotors", nil)
end)

remote.OnServerEvent:Connect(function(player)
	local attacker = player.Character
	if not attacker or tool.Parent ~= attacker then return end
	local hum = attacker:FindFirstChildOfClass("Humanoid")
	if not hum or hum.SeatPart or hum.Health <= 0 then return end
	local now = os.clock()
	if lastPunch[player] and now - lastPunch[player] < COOLDOWN then return end
	lastPunch[player] = now
	local m = tool:GetAttribute("GuardMotors")
	if typeof(m) == "table" then punchSwing(m) end
	local victim = findTarget(attacker)
	if not victim then return end
	local vHum = victim:FindFirstChildOfClass("Humanoid")
	local vRoot = victim:FindFirstChild("HumanoidRootPart")
	local aRoot = attacker:FindFirstChild("HumanoidRootPart")
	if not (vHum and vRoot and aRoot) then return end
	vHum:TakeDamage(DAMAGE)
	local dir = (vRoot.Position - aRoot.Position) * Vector3.new(1, 0, 1)
	dir = (dir.Magnitude > 0.01) and dir.Unit or aRoot.CFrame.LookVector
	vRoot.AssemblyLinearVelocity = vRoot.AssemblyLinearVelocity + dir * KNOCK_H + Vector3.new(0, KNOCK_UP, 0)
	victim:SetAttribute("LastPunchedBy", player.Name)
end)

game:GetService("Players").PlayerRemoving:Connect(function(player)
	lastPunch[player] = nil
end)'''

CLIENT_SRC = '''-- FistClient: input only; guard/swing visuals are handled server-side via joint C0
local Players = game:GetService("Players")
local player = Players.LocalPlayer
local tool = script.Parent
local remote = tool:WaitForChild("PunchRemote")

local PUNCH_CD = 0.35
local lastPunch = 0

tool.Activated:Connect(function()
	local ch = player.Character
	local hum = ch and ch:FindFirstChildOfClass("Humanoid")
	if not hum or hum.SeatPart or hum.Health <= 0 then return end
	local now = os.clock()
	if now - lastPunch < PUNCH_CD then return end
	lastPunch = now
	remote:FireServer()
end)'''

CREATE = '''local sp = game:GetService("StarterPack")
local old = sp:FindFirstChild("Fists")
if old then old:Destroy() end
local tool = Instance.new("Tool")
tool.Name = "Fists"
tool.ToolTip = "Left click to punch"
tool.RequiresHandle = false
tool.CanBeDropped = false

local remote = Instance.new("RemoteEvent")
remote.Name = "PunchRemote"
remote.Parent = tool

local serverSrc = [==[''' + SERVER_SRC + ''']==]
local clientSrc = [==[''' + CLIENT_SRC + ''']==]

local sScript = Instance.new("Script")
sScript.Name = "FistServer"
sScript.Source = serverSrc
sScript.Parent = tool

local cScript = Instance.new("LocalScript")
cScript.Name = "FistClient"
cScript.Source = clientSrc
cScript.Parent = tool

tool.Parent = sp
local fs = loadstring(serverSrc, "FS")
local fc = loadstring(clientSrc, "FC")
local avatar = tostring(game:GetService("StarterPlayer").GameSettingsAvatarType)
return "Fists created | serverSyntax=" .. (fs and "OK" or "ERR") .. " clientSyntax=" .. (fc and "OK" or "ERR") .. " avatar=" .. avatar'''

res = run("Roblox_Studio", [{"tool": "execute_luau", "arguments": {"datamodel_type": "Edit", "studio_id": STUDIO, "code": CREATE}}], wait=60)
r = res["results"][0]
print("ok=", r["ok"], "err=", (r.get("error") or "")[:200])
print((r.get("output", "") or "")[:400])
