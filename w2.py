import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")
KB = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "Bot", "KeyBot.cs")

def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf
def wr(p, t, bom, crlf):
    if crlf: t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))

t, bom, crlf = rd(KB)
assert t.count("catch (Exception e)") == 1, "catch count"
t = t.replace("catch (Exception e)", "catch (Exception)")
assert t.count("        public event EventHandler<Keys> OnKeyUnpressed;\n") == 1, "event count"
t = t.replace("        public event EventHandler<Keys> OnKeyUnpressed;\n", "")
wr(KB, t, bom, crlf)
print("edits applied to KeyBot.cs")

for cfg in ["Debug", "Release"]:
    r = subprocess.run(["dotnet", "build", SLN, "-c", cfg, "--no-incremental", "-nologo"],
                       capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    open(os.path.join(ROOT, "final_build_%s.log" % cfg), "w", encoding="utf-8").write(out)
    summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\)|Time Elapsed)", l)]
    codes = re.findall(r"(warning|error) (\w+):", out)
    print("%s exit=%d | %s | diagnostics=%s" % (cfg, r.returncode, " / ".join(summary), codes or "none"))
