import os, re, json, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
for d in ["bin\\Debug\\net8.0-windows", "bin\\Release\\net8.0-windows"]:
    p = os.path.join(APP, d)
    print("==", d, "exists:", os.path.isdir(p))
    if os.path.isdir(p):
        print("   ", sorted(os.listdir(p)))
a = json.load(open(os.path.join(APP, "obj", "project.assets.json"), encoding="utf-8"))
print("targets:", list(a["targets"].keys()))
print("libraries:", [k for k in a["libraries"].keys() if "ewtonsoft" in k or "Ref" in k or "Host" in k][:10])
print("project framework:", list(a["project"]["frameworks"].keys()))
for cfg in ["Debug", "Release"]:
    p = os.path.join(APP, "bin", cfg, "net8.0-windows", "Newtonsoft.Json.dll")
    if os.path.exists(p):
        v = subprocess.run(["powershell", "-NoProfile", "-Command",
             "(Get-Item '%s').VersionInfo.FileVersion" % p], capture_output=True, text=True).stdout.strip()
        print(cfg, "Newtonsoft file version:", v)
t = open(os.path.join(ROOT, "build_Debug.log"), encoding="utf-8", errors="replace").read()
print("CA1416 sample file set:", sorted(set(re.findall(r"(\w+\.cs)\(\d+,\d+\): warning CA1416", t)))[:12])
