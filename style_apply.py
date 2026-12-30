import os, re, shutil, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")
BK = os.path.join(ROOT, "_style_backup")
targets = [
    (os.path.join(APP, "UI", "Theme.cs"), "style_Theme.cs"),
    (os.path.join(APP, "UI", "ToggleSwitch.cs"), "style_ToggleSwitch.cs"),
    (os.path.join(APP, "Form1.Theme.cs"), "style_Form1.Theme.cs"),
]
os.makedirs(BK, exist_ok=True)
for dst, src in targets:
    if os.path.exists(dst):
        shutil.copy2(dst, os.path.join(BK, os.path.basename(dst)))
    text = open(src, encoding="utf-8").read().replace("\r\n", "\n").replace("\n", "\r\n")
    open(dst, "wb").write(b"\xef\xbb\xbf" + text.encode("utf-8"))
    print("wrote", dst)
r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "style_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
seen = set()
for l in out.splitlines():
    if (": error " in l or ": warning " in l) and l not in seen:
        seen.add(l)
        print("  ", l.strip()[:260])
