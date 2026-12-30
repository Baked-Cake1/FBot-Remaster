import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")
def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf
def wr(p, t, bom, crlf):
    if crlf: t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))
def rep(t, old, new, label):
    c = t.count(old)
    assert c == 1, "%s: expected 1 match, got %d" % (label, c)
    return t.replace(old, new)

p = os.path.join(APP, "UI", "Theme.cs")
t, bom, crlf = rd(p)
t = rep(t, "                if (b.Focused && b.ShowFocusCues)\n", "                if (b.Focused)\n", "focus ring")
wr(p, t, bom, crlf)

p = os.path.join(APP, "Form1.Theme.cs")
t, bom, crlf = rd(p)
t = rep(t, "        private bool chartLoaded;\n", "", "field")
wr(p, t, bom, crlf)

p = os.path.join(APP, "Form1.cs")
t, bom, crlf = rd(p)
t = rep(t, "            chartLoaded = true;\n", "", "play assign")
wr(p, t, bom, crlf)
print("fixed")

r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "ui_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
print("Release exit=%d | %s" % (r.returncode, " / ".join(summary)))
for l in out.splitlines():
    if ": error " in l or ": warning " in l:
        print("  ", l.strip()[:260])
