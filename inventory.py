import os, re, subprocess
import xml.etree.ElementTree as ET

ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
SKIP = {"bin", "obj", ".git", ".vs", "packages_bak"}

def walk(exts):
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d.lower() not in SKIP]
        for f in fn:
            if f.lower().endswith(exts):
                yield os.path.join(dp, f)

def ps(s):
    return subprocess.run(["powershell", "-NoProfile", "-Command", s], capture_output=True, text=True).stdout.strip()

def asm_ver(p):
    return ps("try{[System.Reflection.AssemblyName]::GetAssemblyName('%s').Version.ToString()}catch{'n/a'}" % p)

def fver(p):
    return ps("(Get-Item '%s').VersionInfo.FileVersion" % p)

print("##### packages.config")
for p in walk(("packages.config",)):
    print(p)
    for m in re.finditer(r'<package\s+([^/]*)/>', open(p, encoding="utf-8-sig").read()):
        print("   ", m.group(1).strip())

print("\n##### csproj files")
NS = "{http://schemas.microsoft.com/developer/msbuild/2003}"
for p in walk((".csproj",)):
    print("\n==", p)
    root = ET.parse(p).getroot()
    tf = root.find(".//" + NS + "TargetFrameworkVersion")
    print("   TargetFrameworkVersion:", tf.text if tf is not None else "(none)")
    for r in root.iter(NS + "Reference"):
        inc = r.get("Include")
        hp = r.find(NS + "HintPath")
        hpt = hp.text if hp is not None else ""
        extra = ""
        if hpt:
            full = os.path.normpath(os.path.join(os.path.dirname(p), hpt))
            if os.path.exists(full):
                extra = " | file=%s | asm=%s" % (full, asm_ver(full))
            else:
                extra = " | HintPath missing: " + full
        print("   Reference:", inc, extra)
    for r in root.iter(NS + "PackageReference"):
        print("   PackageReference:", r.get("Include"), r.get("Version"))
    for r in root.iter(NS + "ProjectReference"):
        print("   ProjectReference:", r.get("Include"))

print("\n##### DllImport / native imports (.cs)")
for p in walk((".cs",)):
    txt = open(p, encoding="utf-8-sig", errors="replace").read()
    hits = re.findall(r'DllImport\s*\(\s*"([^"]+)"', txt)
    if hits:
        print(p)
        for h in sorted(set(hits)):
            print("   native:", h, "(%d uses)" % hits.count(h))

print("\n##### native DLLs on disk (bin/packages)")
for p in walk((".dll",)):
    if "bin" in p.lower() or "packages" in p.lower():
        pass
for dp, dn, fn in os.walk(ROOT):
    for f in fn:
        if f.lower().endswith(".dll") and dp.lower().endswith(("debug", "release", "packages")) or "packages" in dp.lower() and f.lower().endswith(".dll"):
            pass
for name in ["user32.dll", "kernel32.dll"]:
    print("   system:", name, "(Windows, not shipped)")
