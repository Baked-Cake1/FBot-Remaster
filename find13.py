import os, subprocess
root = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
for dp, dn, fn in os.walk(root):
    if "newton" in dp.lower() or any("newton" in f.lower() for f in fn):
        for f in fn:
            if "newton" in f.lower() or "newton" in dp.lower():
                p = os.path.join(dp, f)
                v = ""
                if f.lower().endswith(".dll"):
                    ps = "[System.Reflection.AssemblyName]::GetAssemblyName('%s').FullName" % p
                    v = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip()
                print(p, os.path.getsize(p), "B |", v)
print("=== FNFDataAPI source")
base = os.path.join(root, "FNFDataAPI")
for dp, dn, fn in os.walk(base):
    for f in fn:
        if f.endswith((".cs", ".csproj", ".dll")):
            print(os.path.join(dp, f))
