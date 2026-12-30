import os, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True, cwd=ROOT)
    return (r.stdout + r.stderr).strip()
print("## dotnet sdks\n" + sh("dotnet --list-sdks"))
print("## dotnet runtimes\n" + sh("dotnet --list-runtimes"))
print("## dotnet info (short)\n" + sh("dotnet --info")[:1500])
print("## newton13.04 contents")
for f in os.listdir(os.path.join(ROOT, "newton13.04")):
    p = os.path.join(ROOT, "newton13.04", f)
    print("  ", f, os.path.getsize(p))
print("## project tree (no bin/obj)")
for dp, dn, fn in os.walk(os.path.join(ROOT, "FBot-Remaster")):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj", ".git", ".idea", ".github", "packages")]
    for f in fn:
        print("  ", os.path.relpath(os.path.join(dp, f), ROOT))
print("## FNFDataAPI tree")
for dp, dn, fn in os.walk(os.path.join(ROOT, "FNFDataAPI")):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj")]
    for f in fn:
        print("  ", os.path.relpath(os.path.join(dp, f), ROOT))
