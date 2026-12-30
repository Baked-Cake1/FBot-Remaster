import os, re, shutil, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")

# 1) restore the Windows platform attribute the SDK would have generated
ai = os.path.join(APP, "Properties", "AssemblyInfo.cs")
raw = open(ai, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
t = raw.decode("utf-8-sig")
crlf = "\r\n" in t
t = t.replace("\r\n", "\n")
if "SupportedOSPlatform" not in t:
    t = t.replace("[assembly: ComVisible(false)]\n",
                  "[assembly: ComVisible(false)]\n[assembly: System.Runtime.Versioning.SupportedOSPlatform(\"windows7.0\")]\n", 1)
    assert "SupportedOSPlatform" in t, "ComVisible anchor not found"
    out = t.replace("\n", "\r\n") if crlf else t
    open(ai, "wb").write((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
    print("1 AssemblyInfo: SupportedOSPlatform(windows7.0) added")

# 2) carry the saved bot.settings (offset) into the new output folders
src = None
for cand in [os.path.join(APP, "bin", "Debug", "bot.settings")]:
    if os.path.exists(cand):
        src = cand
if src:
    for cfg in ["Debug", "Release"]:
        d = os.path.join(APP, "bin", cfg, "net8.0-windows")
        os.makedirs(d, exist_ok=True)
        shutil.copy2(src, os.path.join(d, "bot.settings"))
    print("2 bot.settings copied (content: %r)" % open(src).read().strip())
else:
    print("2 no legacy bot.settings found")

# 3) build the whole solution, both configs, and record exit codes
for cfg in ["Debug", "Release"]:
    r = subprocess.run(["dotnet", "build", SLN, "-c", cfg, "-nologo"], capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    open(os.path.join(ROOT, "sln_build_%s.log" % cfg), "w", encoding="utf-8").write(out)
    summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\)|Time Elapsed)", l)]
    codes = {}
    for c in re.findall(r"warning (\w+):", out):
        codes[c] = codes.get(c, 0) + 1
    print("3 SLN %s exit=%d | %s | codes=%s" % (cfg, r.returncode, " / ".join(summary), codes))
