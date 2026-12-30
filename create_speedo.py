import json, sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

LUA = r'''
local Players = game:GetService("Players")
local player = Players.LocalPlayer

local sps = game:GetService("StarterPlayer")
local spsScripts = sps:FindFirstChild("StarterPlayerScripts")
if not spsScripts then
    spsScripts = Instance.new("StarterPlayerScripts", sps)
end

local old = spsScripts:FindFirstChild("JeepSpeedometer")
if old then old:Destroy() end

local src = [[
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local jeep = workspace:WaitForChild("Jeep")
local seat = jeep:WaitForChild("DriveSeat")
local chassis = jeep:WaitForChild("Chassis")
local cfg = jeep:WaitForChild("Configurations")
local maxStuds = cfg:WaitForChild("Speed").Value

-- Roblox scale: ~0.28 m per stud
local STUD_TO_MPS = 0.28
local MAX_KMH = maxStuds * STUD_TO_MPS * 3.6

local gui = Instance.new("ScreenGui")
gui.Name = "JeepSpeedometer"
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.Enabled = false
gui.Parent = player:WaitForChild("PlayerGui")

local gauge = Instance.new("Frame")
gauge.Name = "Gauge"
gauge.Size = UDim2.new(0, 260, 0, 260)
gauge.BackgroundTransparency = 1
gauge.AnchorPoint = Vector2.new(0.5, 1)
gauge.Position = UDim2.new(0.5, 0, 1, -14)
gauge.Parent = gui

local ring = Instance.new("Frame")
ring.Size = UDim2.new(0, 252, 0, 252)
ring.AnchorPoint = Vector2.new(0.5, 0.5)
ring.Position = UDim2.new(0.5, 0, 0.5, 0)
ring.BackgroundColor3 = Color3.fromRGB(38, 42, 52)
ring.BorderSizePixel = 0
ring.ZIndex = 0
local ringCorner = Instance.new("UICorner")
ringCorner.CornerRadius = UDim.new(1, 0)
ringCorner.Parent = ring
ring.Parent = gauge

local face = Instance.new("Frame")
face.Size = UDim2.new(0, 232, 0, 232)
face.AnchorPoint = Vector2.new(0.5, 0.5)
face.Position = UDim2.new(0.5, 0, 0.5, 0)
face.BackgroundColor3 = Color3.fromRGB(16, 18, 24)
face.BorderSizePixel = 0
face.ZIndex = 1
local faceCorner = Instance.new("UICorner")
faceCorner.CornerRadius = UDim.new(1, 0)
faceCorner.Parent = face
face.Parent = gauge

-- tick marks, 240-degree sweep centered at top
local N = 10
for i = 0, N do
    local frac = i / N
    local deg = -120 + frac * 240
    local ang = math.rad(deg)
    local r = 0.40
    local tick = Instance.new("Frame")
    tick.AnchorPoint = Vector2.new(0.5, 0.5)
    tick.Position = UDim2.new(0.5 + math.sin(ang) * r, 0, 0.5 - math.cos(ang) * r, 0)
    tick.Rotation = deg
    if i >= N - 1 then
        tick.Size = UDim2.new(0, 4, 0, 18)
        tick.BackgroundColor3 = Color3.fromRGB(255, 80, 80)
    elseif i % 2 == 0 then
        tick.Size = UDim2.new(0, 3, 0, 16)
        tick.BackgroundColor3 = Color3.fromRGB(220, 220, 230)
    else
        tick.Size = UDim2.new(0, 2, 0, 10)
        tick.BackgroundColor3 = Color3.fromRGB(130, 135, 150)
    end
    tick.BorderSizePixel = 0
    tick.ZIndex = 2
    tick.Parent = face
end

-- Rotation pivots at the frame CENTER, not the AnchorPoint, so the needle
-- rotates via a symmetric pivot frame whose center sits exactly on the dial center
local needlePivot = Instance.new("Frame")
needlePivot.Name = "NeedlePivot"
needlePivot.AnchorPoint = Vector2.new(0.5, 0.5)
needlePivot.Position = UDim2.new(0.5, 0, 0.5, 0)
needlePivot.Size = UDim2.new(0, 110, 0, 110)
needlePivot.BackgroundTransparency = 1
needlePivot.ZIndex = 5
needlePivot.Rotation = -120
needlePivot.Parent = face

local needle = Instance.new("Frame")
needle.Name = "Needle"
needle.AnchorPoint = Vector2.new(0.5, 0.5)
needle.Position = UDim2.new(0.5, 0, 0.5, -46)
needle.Size = UDim2.new(0, 6, 0, 92)
needle.BackgroundColor3 = Color3.fromRGB(255, 90, 70)
needle.BorderSizePixel = 0
needle.ZIndex = 5
needle.Parent = needlePivot

local hub = Instance.new("Frame")
hub.AnchorPoint = Vector2.new(0.5, 0.5)
hub.Position = UDim2.new(0.5, 0, 0.5, 0)
hub.Size = UDim2.new(0, 20, 0, 20)
hub.BackgroundColor3 = Color3.fromRGB(30, 33, 42)
hub.BorderSizePixel = 0
hub.ZIndex = 6
local hubCorner = Instance.new("UICorner")
hubCorner.CornerRadius = UDim.new(1, 0)
hubCorner.Parent = hub
hub.Parent = face

local title = Instance.new("TextLabel")
title.Text = "JEEP"
title.AnchorPoint = Vector2.new(0.5, 0.5)
title.Position = UDim2.new(0.5, 0, 0.30, 0)
title.Size = UDim2.new(0, 120, 0, 22)
title.BackgroundTransparency = 1
title.Font = Enum.Font.GothamBold
title.TextSize = 16
title.TextColor3 = Color3.fromRGB(255, 150, 40)
title.ZIndex = 7
title.Parent = face

local readout = Instance.new("TextLabel")
readout.Name = "Readout"
readout.Text = "0"
readout.AnchorPoint = Vector2.new(0.5, 0.5)
readout.Position = UDim2.new(0.5, 0, 0.66, 0)
readout.Size = UDim2.new(0, 150, 0, 52)
readout.BackgroundTransparency = 1
readout.Font = Enum.Font.GothamBold
readout.TextSize = 44
readout.TextColor3 = Color3.fromRGB(255, 255, 255)
readout.ZIndex = 7
readout.Parent = face

local unit = Instance.new("TextLabel")
unit.Text = "KM/H"
unit.AnchorPoint = Vector2.new(0.5, 0.5)
unit.Position = UDim2.new(0.5, 0, 0.80, 0)
unit.Size = UDim2.new(0, 120, 0, 20)
unit.BackgroundTransparency = 1
unit.Font = Enum.Font.Gotham
unit.TextSize = 15
unit.TextColor3 = Color3.fromRGB(150, 155, 170)
unit.ZIndex = 7
unit.Parent = face

local function getSpeed()
    local v = chassis:IsA("BasePart") and chassis.AssemblyLinearVelocity or chassis.Velocity
    return v.Magnitude
end

local function update()
    local char = player.Character
    local hum = char and char:FindFirstChildOfClass("Humanoid")
    if hum and hum.SeatPart == seat then
        gui.Enabled = true
        local kmh = getSpeed() * STUD_TO_MPS * 3.6
        local frac = math.clamp(kmh / MAX_KMH, 0, 1)
        needlePivot.Rotation = -120 + frac * 240
        readout.Text = tostring(math.floor(kmh + 0.5))
    else
        gui.Enabled = false
    end
end

RunService.RenderStepped:Connect(update)
]]

local newScript = Instance.new("LocalScript")
newScript.Name = "JeepSpeedometer"
newScript.Source = src
newScript.Parent = spsScripts

return "JeepSpeedometer LocalScript created under StarterPlayerScripts"
'''

res = run("Roblox_Studio", [{"tool": "execute_luau", "arguments": {
    "datamodel_type": "Edit",
    "code": LUA,
    "studio_id": STUDIO
}}])
print(json.dumps(res, indent=1))
