import os, shutil, subprocess, sys

ROOT   = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
NJ13   = os.path.join(ROOT, "newton13.04", "Newtonsoft.Json.dll")
PROJ   = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
LIB    = os.path.join(PROJ, "Lib", "Newtonsoft.Json.dll")
BIN    = os.path.join(PROJ, "bin", "Debug")
CSPROJ = os.path.join(PROJ, "FNFBot20.csproj")
FAPI   = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI")
FAPI_OUT = os.path.join(FAPI, "bin", "Debug", "FNFDataAPI.dll")
CSC    = r"C:\Program Files\Microsoft Visual Studio\18\Community\MSBuild\Current\Bin\Roslyn\csc.exe"
MSBUILD= r"C:\Program Files\Microsoft Visual Studio\18\Community\MSBuild\Current\Bin\MSBuild.exe"

def die(msg):
    print("FAILED:", msg); sys.exit(1)

# 1) new Newtonsoft into Lib + bin
assert os.path.exists(NJ13), "missing " + NJ13
shutil.copy2(NJ13, LIB)
shutil.copy2(NJ13, os.path.join(BIN, "Newtonsoft.Json.dll"))
print("1 copied 13.0.0.0 to Lib and bin")

# 2) project reference 12 -> 13
raw = open(CSPROJ, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
t = raw.decode("utf-8-sig")
n = t.count("Newtonsoft.Json, Version=12.0.0.0")
if n != 1:
    die("csproj Newtonsoft ref count = %d" % n)
t = t.replace("Newtonsoft.Json, Version=12.0.0.0", "Newtonsoft.Json, Version=13.0.0.0")
open(CSPROJ, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))
print("2 csproj reference now 13.0.0.0")

# 3) recompile FNFDataAPI against Newtonsoft 13
srcs = []
for dp, dn, fn in os.walk(FAPI):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj")]
    for f in fn:
        if f.endswith(".cs"):
            srcs.append(os.path.join(dp, f))
print("3 sources:", len(srcs))
os.makedirs(os.path.dirname(FAPI_OUT), exist_ok=True)
if os.path.exists(FAPI_OUT):
    shutil.copy2(FAPI_OUT, FAPI_OUT + ".bak")
cmd = [CSC, "/nologo", "/target:library", "/langversion:latest", "/optimize+",
       "/out:" + FAPI_OUT, "/reference:" + LIB] + srcs
r = subprocess.run(cmd, capture_output=True, text=True)
print(r.stdout.strip()[-1500:])
if r.returncode != 0:
    die("csc exit %d" % r.returncode)
print("3 FNFDataAPI built:", os.path.getsize(FAPI_OUT), "B")
shutil.copy2(FAPI_OUT, os.path.join(BIN, "FNFDataAPI.dll"))

# 4) rebuild the bot
r = subprocess.run([MSBUILD, CSPROJ, "/t:Rebuild", "/p:Configuration=Debug", "/v:minimal", "/nologo"],
                   capture_output=True, text=True)
out = (r.stdout + r.stderr)
print("\n".join(l for l in out.splitlines() if "error" in l.lower())[-1500:] or "no errors")
print("4 msbuild exit", r.returncode)
if r.returncode != 0:
    die("msbuild failed")

# 5) verify versions
def ps(s):
    return subprocess.run(["powershell", "-NoProfile", "-Command", s], capture_output=True, text=True).stdout.strip()
print("5 bin Newtonsoft:", ps("[System.Reflection.AssemblyName]::GetAssemblyName('%s').FullName" % os.path.join(BIN, "Newtonsoft.Json.dll")))
print("  bin FNFDataAPI refs:", ps("([System.Reflection.Assembly]::LoadFile('%s').GetReferencedAssemblies() | Where-Object { $_.Name -eq 'Newtonsoft.Json' } | ForEach-Object { $_.FullName }) -join ';'" % os.path.join(BIN, "FNFDataAPI.dll")))
print("  exe ref:", ps("([System.Reflection.Assembly]::LoadFile('%s').GetReferencedAssemblies() | Where-Object { $_.Name -eq 'Newtonsoft.Json' } | ForEach-Object { $_.FullName }) -join ';'" % os.path.join(BIN, "FNFBot20.exe")))
print("  bin dir:", sorted(os.listdir(BIN)))
