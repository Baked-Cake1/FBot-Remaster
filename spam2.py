import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
SLN = os.path.join(ROOT, "FBot-Remaster", "FNFBot20.sln")
BOT = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "Bot", "Bot.cs")
def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf
def wr(p, t, bom, crlf):
    if crlf: t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))

t, bom, crlf = rd(BOT)
assert t.count("        private const double FireBiasMs = 0;") == 1, "bias decl"
t = t.replace("        private const double FireBiasMs = 0;", "        private const int FireBiasMs = 0;")

t, n = re.subn(r"        private static Random human = new Random\(\);\n.*?private static int HumanHoldMs\(\)[^\n]*\n\n?",
               "", t, count=1, flags=re.S)
assert n == 1, "human block not found"
wr(BOT, t, bom, crlf)

# report any leftover tokens, by line
t2 = open(BOT, encoding="utf-8-sig").read().splitlines()
for pat in ["holdTimes", "Human", "human", "BlockHoldMs()", "Thread.Sleep(Convert", "Random", "22)"]:
    for i, line in enumerate(t2, 1):
        if pat in line:
            print("LEFTOVER %r at %d: %s" % (pat, i, line.strip()))

for cfg in ["Release", "Debug"]:
    r = subprocess.run(["dotnet", "build", SLN, "-c", cfg, "--no-incremental", "-nologo"],
                       capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    open(os.path.join(ROOT, "spam_build_%s.log" % cfg), "w", encoding="utf-8").write(out)
    summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
    codes = sorted(set(re.findall(r"(?:warning|error) (\w+):", out)))
    print("%s exit=%d | %s | codes=%s" % (cfg, r.returncode, " / ".join(summary), codes or "none"))
    for l in out.splitlines():
        if ": error " in l or ": warning " in l:
            print("   ", l.strip()[:260]); break
