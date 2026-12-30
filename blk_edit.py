import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
MF = os.path.join(APP, "Bot", "ModFormats.cs")
BOT = os.path.join(APP, "Bot", "Bot.cs")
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

# ---------- ModFormats.cs: press 50 ms early, release 20 ms after attack ----------
t, bom, crlf = rd(MF)
t = rep(t,
"""        // Aflac Attack timing. The mod's note type checks keyPressed('block') on the
        // frame the sword lands (strum time), so SPACE has to be held across strum time.
        // Bot press = strum - BlockLeadMs (same clock as the lane notes, bot offset applied),
        // then SPACE is held BlockHoldMs, so strum time falls inside the hold.
        public const int BlockLeadMs = 15;
        public const int BlockHoldMs = 28;   // crisp and consistent; Bot extends it when attacks overlap
""",
"""        // Aflac Attack timing. The mod checks keyPressed('block') on the frame the sword
        // lands (attack time), so SPACE must be down across it.
        //   KeyDown SPACE at attackTime - BlockLeadMs
        //   KeyUp   SPACE at attackTime + BlockTailMs  (extended if another attack overlaps)
        // Both use the same clock as the lane notes, with the bot offset applied.
        public const int BlockLeadMs = 50;
        public const int BlockTailMs = 20;
""", "mf timing")
wr(MF, t, bom, crlf)
print("ModFormats: lead 50, tail 20")

# ---------- Bot.cs ----------
t, bom, crlf = rd(BOT)

t = rep(t,
"""                Block(ModFormats.BlockHoldMs);
""",
"""                Block((double)n.Time);
""", "handle call")

# replace the Block method (signature through to BlockRelease)
t, n = re.subn(r"        private void Block\(int holdMs\)\n.*?(?=        private void BlockRelease\(\))",
'''        // attackMs is the attack's chart time. SPACE goes down now (the fire check already
        // waited for attackMs - BlockLeadMs) and is released at attackMs + BlockTailMs.
        // If SPACE is already down, the release is pushed out to the new attack's end,
        // never shortened and never a second KeyDown.
        private void Block(double attackMs)
        {
            double chartNow = watch.Elapsed.TotalMilliseconds + kBot.offset;
            lock (blockLock)
            {
                double until = blockClock.Elapsed.TotalMilliseconds + (attackMs + ModFormats.BlockTailMs - chartNow);
                if (!blockDown)
                {
                    NativeKeyboard.KeyDown(Keys.Space);
                    blockDown = true;
                    blockReleaseAt = until;
                    Thread releaser = new Thread(BlockRelease);
                    releaser.IsBackground = true;
                    releaser.Start();
                }
                else if (until > blockReleaseAt)
                {
                    blockReleaseAt = until;
                }
            }
            Form1.WriteToConsole("Block!");
        }

''', t, flags=re.S)
assert n == 1, "Block method not found"

# update the block section comment
t = rep(t,
"""        // Aflac Attack blocks. SPACE is held on its own thread so the play loop keeps
        // running and lane notes keep their timing while the block is held. Overlapping
        // blocks extend the same hold instead of releasing SPACE early.
""",
"""        // Aflac Attack blocks. SPACE is pressed 50 ms before each attack and released 20 ms
        // after it. The release runs on its own thread so lane notes keep their timing.
        // Overlapping attacks extend the same hold instead of re-pressing or releasing early.
""", "section comment")

wr(BOT, t, bom, crlf)
print("Bot.cs: Block(attackMs) and HandleNote call updated")

# leftovers
for path in [MF, BOT]:
    for i, line in enumerate(open(path, encoding="utf-8-sig").read().splitlines(), 1):
        if "BlockHoldMs" in line:
            print("LEFTOVER BlockHoldMs", os.path.basename(path), i, line.strip())

# ---------- build (Release, required) ----------
r = subprocess.run(["dotnet", "build", SLN, "-c", "Release", "--no-incremental", "-nologo"],
                   capture_output=True, text=True, cwd=ROOT)
out = r.stdout + r.stderr
open(os.path.join(ROOT, "block_build_Release.log"), "w", encoding="utf-8").write(out)
summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
codes = sorted(set(re.findall(r"(?:warning|error) (\w+):", out)))
print("Release exit=%d | %s | codes=%s" % (r.returncode, " / ".join(summary), codes or "none"))
for l in out.splitlines():
    if ": error " in l or ": warning " in l:
        print("   ", l.strip()[:260]); break

# show the edited lines for the report
L = open(BOT, encoding="utf-8-sig").read().splitlines()
for i, l in enumerate(L, 1):
    if "Block(" in l or "BlockLeadMs" in l or "BlockTailMs" in l or "BlockRelease" in l or "blockReleaseAt" in l:
        print("%d: %s" % (i, l.rstrip()))
