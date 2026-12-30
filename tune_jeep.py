import json, sys
sys.path.insert(0, "/home/user")
from rbx import run

STUDIO = "86e5e98d-6185-413a-bea5-cc00b7774305"

LUA_CFG = '''local cfg = workspace.Jeep:FindFirstChild("Configurations")
if not cfg then return "NO CFG" end
local made = {}
for name, val in pairs({Accel = 40, Brake = 100, Grip = 6}) do
	if not cfg:FindFirstChild(name) then
		local nv = Instance.new("NumberValue")
		nv.Name = name
		nv.Value = val
		nv.Parent = cfg
		table.insert(made, name .. "=" .. tostring(val))
	end
end
return "config: " .. table.concat(made, ", ")'''

OLD1 = '\t\t\tgame:GetService("RunService").RenderStepped:wait()'
NEW1 = '\t\t\tlocal dt = math.clamp(game:GetService("RunService").RenderStepped:wait() or (1 / 60), 1 / 240, 1 / 15)'

OLD2 = (
'\t\tif IsGrounded() then\n'
'\t\t\tif movement.Y ~= 0 then\n'
'\t\t\t\tlocal velocity = car.Chassis.CFrame.lookVector * movement.Y * stats.Speed.Value\n'
'\t\t\t\tcar.Chassis.Velocity = car.Chassis.Velocity:Lerp(velocity, 0.1)\n'
'\t\t\t\tbodyVelocity.maxForce = Vector3.new(0, 0, 0)\n'
'\t\t\telse\n'
'\t\t\t\tbodyVelocity.maxForce = Vector3.new(mass / 2, mass / 4, mass / 2)\n'
'\t\t\tend\n'
'\t\t\tlocal rotVelocity = car.Chassis.CFrame:vectorToWorldSpace(Vector3.new(movement.Y * stats.Speed.Value / 50, 0, -car.Chassis.RotVelocity.Y * 5 * movement.Y))\n'
'\t\t\tlocal speed = -car.Chassis.CFrame:vectorToObjectSpace(car.Chassis.Velocity).unit.Z\n'
'\t\t\trotation = rotation + math.rad((-stats.Speed.Value / 5) * movement.Y)\n'
'\t\t\tif math.abs(speed) > 0.1 then\n'
'\t\t\t\trotVelocity = rotVelocity + car.Chassis.CFrame:vectorToWorldSpace((Vector3.new(0, -movement.X * speed * stats.TurnSpeed.Value, 0)))\n'
'\t\t\t\tbodyAngularVelocity.maxTorque = Vector3.new(0, 0, 0)\n'
'\t\t\telse\n'
'\t\t\t\tbodyAngularVelocity.maxTorque = Vector3.new(mass / 4, mass / 2, mass / 4)\n'
'\t\t\tend\n'
'\t\t\tcar.Chassis.RotVelocity = car.Chassis.RotVelocity:Lerp(rotVelocity, 0.1)'
)

NEW2 = (
'\t\tif IsGrounded() then\n'
'\t\t\t-- Handling: tunables live in Configurations (Accel/Brake/Grip NumberValues); defaults if missing\n'
'\t\t\tlocal accelRate = (stats:FindFirstChild("Accel") and stats.Accel.Value) or 40\n'
'\t\t\tlocal brakeRate = (stats:FindFirstChild("Brake") and stats.Brake.Value) or 100\n'
'\t\t\tlocal grip = (stats:FindFirstChild("Grip") and stats.Grip.Value) or 6\n'
'\t\t\tlocal objVel = car.Chassis.CFrame:vectorToObjectSpace(car.Chassis.Velocity)\n'
'\t\t\tlocal forwardSpeed = -objVel.Z\n'
'\t\t\tif movement.Y ~= 0 then\n'
'\t\t\t\t-- Rate-limited acceleration and braking (studs/s^2) for a realistic speed buildup\n'
'\t\t\t\tlocal targetSpeed = movement.Y * stats.Speed.Value\n'
'\t\t\t\tlocal rate = accelRate\n'
'\t\t\t\tif (targetSpeed > 0) ~= (forwardSpeed > 0) or math.abs(targetSpeed) < math.abs(forwardSpeed) then\n'
'\t\t\t\t\trate = brakeRate\n'
'\t\t\t\tend\n'
'\t\t\t\tforwardSpeed = forwardSpeed + math.clamp(targetSpeed - forwardSpeed, -rate * dt, rate * dt)\n'
'\t\t\t\tcar.Chassis.Velocity = car.Chassis.Velocity:Lerp(car.Chassis.CFrame.lookVector * forwardSpeed, math.min(dt * 6, 1))\n'
'\t\t\t\tbodyVelocity.maxForce = Vector3.new(0, 0, 0)\n'
'\t\t\telse\n'
'\t\t\t\t-- Coasting: gentle rolling drag instead of an instant stop\n'
'\t\t\t\tbodyVelocity.maxForce = Vector3.new(mass / 6, mass / 8, mass / 6)\n'
'\t\t\tend\n'
'\t\t\t-- Lateral grip: bleed sideways sliding so turns feel planted\n'
'\t\t\tlocal lateralVel = car.Chassis.CFrame:vectorToWorldSpace(Vector3.new(objVel.X, 0, 0))\n'
'\t\t\tcar.Chassis.Velocity = car.Chassis.Velocity - lateralVel * math.min(grip * dt, 1)\n'
'\t\t\t-- Steering: authority ramps in with speed, tapers near top speed; flips in reverse\n'
'\t\t\tlocal absSpd = math.abs(forwardSpeed)\n'
'\t\t\tlocal speedFactor = math.clamp(absSpd / 15, 0, 1) * (1 - 0.4 * math.clamp((absSpd - 15) / (stats.Speed.Value - 15), 0, 1))\n'
'\t\t\tlocal steerDir = (forwardSpeed >= 0) and 1 or -1\n'
'\t\t\tlocal yawRate = -movement.X * speedFactor * stats.TurnSpeed.Value * steerDir\n'
'\t\t\tlocal pitchRate = movement.Y * stats.Speed.Value / 50 * 0.6\n'
'\t\t\tlocal rollRate = -car.Chassis.RotVelocity.Y * 3\n'
'\t\t\tlocal rotVelocity = car.Chassis.CFrame:vectorToWorldSpace(Vector3.new(pitchRate, yawRate, rollRate))\n'
'\t\t\trotation = rotation - (forwardSpeed / 1.5) * dt\n'
'\t\t\tif math.abs(forwardSpeed) > 1 then\n'
'\t\t\t\tbodyAngularVelocity.maxTorque = Vector3.new(0, 0, 0)\n'
'\t\t\telse\n'
'\t\t\t\tbodyAngularVelocity.maxTorque = Vector3.new(mass / 4, mass / 2, mass / 4)\n'
'\t\t\tend\n'
'\t\t\tcar.Chassis.RotVelocity = car.Chassis.RotVelocity:Lerp(rotVelocity, math.min(dt * 8, 1))'
)

steps = [
    {"tool": "execute_luau", "arguments": {"datamodel_type": "Edit", "studio_id": STUDIO, "code": LUA_CFG}},
    {"tool": "multi_edit", "arguments": {
        "datamodel_type": "Edit", "studio_id": STUDIO,
        "file_path": "game.Workspace.Jeep.CarScript.LocalCarScript",
        "edits": [
            {"old_string": OLD1, "new_string": NEW1},
            {"old_string": OLD2, "new_string": NEW2},
        ]
    }},
    {"tool": "script_read", "arguments": {"datamodel_type": "Edit", "target_file": "game.Workspace.Jeep.CarScript.LocalCarScript"}},
]

res = run("Roblox_Studio", steps, wait=120)
for r in res["results"]:
    print("=====", r["tool"], "ok=", r["ok"], "err=", r.get("error"))
    out = r.get("output", "") or ""
    if r["tool"] == "script_read":
        # print the edited region only
        for ln in out.split("\n"):
            import re
            m = re.match(r"\s*(\d+)", ln)
            if m and 98 <= int(m.group(1)) <= 150:
                print(ln.encode("ascii", "ignore").decode())
        # save refreshed copy
        with open("/home/user/localcar.txt", "w") as f:
            f.write(out)
        print("[saved refreshed localcar.txt]")
    else:
        print(out[:400])
