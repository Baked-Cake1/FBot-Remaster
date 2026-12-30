import os, subprocess
roots = [r"C:\Users\Blake\Documents\_Projects\P\Project FBot", r"C:\Users\Blake\Documents\FNFBot-Remastered"]
for r in roots:
    for dp, dn, fn in os.walk(r):
        for f in fn:
            if f in ("Newtonsoft.Json.dll", "FNFDataAPI.dll"):
                p = os.path.join(dp, f)
                ps = "[System.Reflection.AssemblyName]::GetAssemblyName('%s').Version.ToString()" % p
                v = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip()
                print(p, "|", v, "|", os.path.getsize(p), "B |", os.path.getmtime(p))
