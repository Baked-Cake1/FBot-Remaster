import sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

DISABLE_SHIFTLOCK = '''local sp = game:GetService("StarterPlayer")
local old = sp.EnableMouseLockOption
sp.EnableMouseLockOption = false
return "shiftlock old=" .. tostring(old) .. " new=" .. tostring(sp.EnableMouseLockOption)'''

SPRINT_SRC = '''-- SprintController: replaces removed shift lock with hold-Shift sprint
local Players = game:GetService("Players")
local UserInputService = game:GetService("UserInputService")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer

local SPRINT_MULTIPLIER = 1.5   -- sprint speed = base walk speed * this
local FOV_BOOST = 9             -- camera widen while sprinting

local sprinting = false
local baseSpeed = 16
local baseFOV = nil

local function getHumanoid()
    local character = player.Character
    return character and character:FindFirstChildOfClass("Humanoid")
end

local function refreshBaseSpeed()
    local hum = getHumanoid()
    -- ignore seat/stunned states (vehicle scripts own WalkSpeed there)
    if hum and hum.WalkSpeed > 0 and not hum.SeatPart then
        baseSpeed = hum.WalkSpeed
    end
end

local function applySprint()
    local hum = getHumanoid()
    if not hum or hum.SeatPart then return end
    hum.WalkSpeed = sprinting and (baseSpeed * SPRINT_MULTIPLIER) or baseSpeed
end

player.CharacterAdded:Connect(function(character)
    sprinting = false
    baseFOV = nil
    local hum = character:WaitForChild("Humanoid", 10)
    if hum then
        task.wait(0.25) -- let other scripts set their custom walk speed first
        refreshBaseSpeed()
    end
end)
if player.Character then
    task.spawn(refreshBaseSpeed)
end

UserInputService.InputBegan:Connect(function(input, gameProcessed)
    if gameProcessed then return end
    if input.KeyCode == Enum.KeyCode.LeftShift then
        refreshBaseSpeed()
        sprinting = true
        applySprint()
    end
end)

UserInputService.InputEnded:Connect(function(input)
    if input.KeyCode == Enum.KeyCode.LeftShift then
        sprinting = false
        applySprint()
    end
end)

-- FOV kick only while actually sprinting on foot and moving
RunService.RenderStepped:Connect(function()
    local camera = workspace.CurrentCamera
    local hum = getHumanoid()
    if not camera or not hum then return end
    if baseFOV == nil then baseFOV = camera.FieldOfView end
    local moving = hum.MoveDirection.Magnitude > 0.05
    local target = (sprinting and moving and not hum.SeatPart) and (baseFOV + FOV_BOOST) or baseFOV
    camera.FieldOfView = camera.FieldOfView + (target - camera.FieldOfView) * 0.18
end)'''

CREATE_SCRIPT = '''local sps = game:GetService("StarterPlayer"):FindFirstChild("StarterPlayerScripts")
if not sps then return "NO StarterPlayerScripts" end
local existing = sps:FindFirstChild("SprintController")
if existing then existing:Destroy() end
local src = [==[''' + SPRINT_SRC + ''']==]
local ls = Instance.new("LocalScript")
ls.Name = "SprintController"
ls.Source = src
ls.Parent = sps
return "created SprintController chars=" .. #ls.Source'''

steps = [
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Edit", "studio_id": STUDIO, "code": DISABLE_SHIFTLOCK}},
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Edit", "studio_id": STUDIO, "code": CREATE_SCRIPT}},
]

res = run("Roblox_Studio", steps, wait=90)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", (r.get("error") or "")[:200])
    print((r.get("output", "") or "")[:300])
