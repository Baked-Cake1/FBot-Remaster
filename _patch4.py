import re, os, shutil

# cwd = project folder containing FBot-Remaster\
BOT = os.path.join("FBot-Remaster", "FNFBot20")
BAK = os.path.join("FBot-Remaster", "_bak_aflac_block")

def rd(p):
    b = open(p, "rb").read()
    bom = b.startswith(b"\xef\xbb\xbf")
    t = b.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf

def wr(p, t, bom, crlf):
    if crlf:
        t = t.replace("\n", "\r\n")
    data = t.encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    open(p, "wb").write(data)

def rep1(t, old, new, label):
    n = t.count(old)
    assert n == 1, "%s: expected 1 match, got %d" % (label, n)
    return t.replace(old, new)

os.makedirs(BAK, exist_ok=True)
files = {
    "Bot.cs": os.path.join(BOT, "Bot", "Bot.cs"),
    "MapBot.cs": os.path.join(BOT, "Bot", "MapBot.cs"),
    "ModFormats.cs": os.path.join(BOT, "Bot", "ModFormats.cs"),
}
for k, p in files.items():
    shutil.copy2(p, os.path.join(BAK, k))

# ---------- ModFormats.cs: Aflac block timing lives in the Aflac parser ----------
t, bom, crlf = rd(files["ModFormats.cs"])
t = rep1(t,
    '        public const string AflacRemastered = "Aflac Remastered";\n',
    '        public const string AflacRemastered = "Aflac Remastered";\n'
    '\n'
    '        // Aflac Attack timing. The mod\'s note type checks keyPressed(\'block\') on the\n'
    '        // frame the sword lands (strum time), so SPACE has to be held across strum time.\n'
    '        // Bot press = strum - BlockLeadMs (same clock as the lane notes, bot offset applied),\n'
    '        // then SPACE is held 50-75 ms, so strum time falls inside the hold with margin on both sides.\n'
    '        public const int BlockLeadMs = 15;\n'
    '        private static readonly Random blockRng = new Random();\n'
    '        public static int BlockHoldMs() { return 50 + blockRng.Next(0, 26); }\n',
    "ModFormats")
wr(files["ModFormats.cs"], t, bom, crlf)

# ---------- MapBot.cs: warn once if Aflac attacks would be ignored ----------
t, bom, crlf = rd(files["MapBot.cs"])
t = rep1(t,
    "        public string ModName { get; set; }\n",
    "        public string ModName { get; set; }\n"
    "        private bool warnedUnblockable = false;\n",
    "MapBot field")
t = rep1(t,
    "                if (IsBlockNote(n))\n"
    "                    notes.Add(n);\n",
    "                if (IsBlockNote(n))\n"
    "                    notes.Add(n);\n"
    "                else if (!warnedUnblockable && n.Annotation == \"Aflac Attack\")\n"
    "                {\n"
    "                    warnedUnblockable = true;\n"
    "                    Form1.WriteToConsole(\"WARNING: chart has 'Aflac Attack' notes but is parsed as \" + ParseFormat\n"
    "                        + (ParseFormat == \"Mod\" ? \" (\" + ModName + \")\" : \"\")\n"
    "                        + \" - they will NOT be blocked. Double-click the chart and choose Mod > Aflac Remastered.\");\n"
    "                }\n",
    "MapBot GetHitNotes")
wr(files["MapBot.cs"], t, bom, crlf)

# ---------- Bot.cs ----------
t, bom, crlf = rd(files["Bot.cs"])

# drop BlockMs(); block length now comes from ModFormats.BlockHoldMs()
lines = t.split("\n")
idx = [i for i, l in enumerate(lines) if "private static int BlockMs()" in l]
assert len(idx) == 1, "BlockMs line count %d" % len(idx)
del lines[idx[0]]
t = "\n".join(lines)

NEW_BLOCK = '''        // Aflac Attack blocks. SPACE is held on its own thread so the play loop keeps
        // running and lane notes keep their timing while the block is held. Overlapping
        // blocks extend the same hold instead of releasing SPACE early.
        private readonly object blockLock = new object();
        private readonly Stopwatch blockClock = Stopwatch.StartNew();
        private double blockReleaseAt = 0;
        private bool blockDown = false;

        private void Block(int holdMs)
        {
            lock (blockLock)
            {
                double until = blockClock.Elapsed.TotalMilliseconds + holdMs;
                if (!blockDown)
                {
                    simulator.Keyboard.KeyDown(VirtualKeyCode.SPACE);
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

        private void BlockRelease()
        {
            while (true)
            {
                lock (blockLock)
                {
                    if (blockClock.Elapsed.TotalMilliseconds >= blockReleaseAt)
                    {
                        simulator.Keyboard.KeyUp(VirtualKeyCode.SPACE);
                        blockDown = false;
                        return;
                    }
                }
                Thread.Sleep(2);
            }
        }
'''
pat = re.compile(r"        private void Block\(\)\n        \{\n.*?\n        \}\n", re.S)
m = pat.findall(t)
assert len(m) == 1, "Block method matches %d" % len(m)
t = pat.sub(lambda _: NEW_BLOCK, t, count=1)

t = rep1(t, "                Block();\n", "                Block(ModFormats.BlockHoldMs());\n", "HandleNote block call")
t = rep1(t, "(double)(n.Time - 22)", "(double)(n.Time - (IsBlockNote(n) ? ModFormats.BlockLeadMs : 22))", "play-loop fire time")
wr(files["Bot.cs"], t, bom, crlf)

print("patched OK")
