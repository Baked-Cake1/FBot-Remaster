import os, subprocess, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "FNFBot20.csproj")
def run(args, log):
    r = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    open(log, "w", encoding="utf-8").write(out)
    return r.returncode, out
rc, out = run(["dotnet", "restore", APP], "restore.log")
print("RESTORE exit", rc)
errs = [l for l in out.splitlines() if "error" in l.lower()]
print("\n".join(errs[:15]) or "(no restore errors)")
if rc != 0:
    raise SystemExit(1)
for cfg in ["Debug", "Release"]:
    rc, out = run(["dotnet", "build", APP, "-c", cfg, "--no-restore", "-nologo"], "build_%s.log" % cfg)
    lines = out.splitlines()
    warns = sorted(set(re.sub(r"\s+\[.*\]$", "", l.strip()) for l in lines if "warning" in l.lower() and "warning" not in l.lower().split(":")[0][:0]))
    errs = sorted(set(l.strip() for l in lines if " error " in l.lower() or l.strip().lower().startswith("error")))
    print("== BUILD %s exit %d" % (cfg, rc))
    print("   errors: %d" % len(errs))
    for e in errs[:20]: print("   ", e[:300])
    print("   warnings (unique): %d" % len(warns))
    for w in warns[:40]: print("   ", w[:260])
    print("   tail:", " | ".join(lines[-3:])[:400])
