import os, re, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
BOT = os.path.join(APP, "Bot", "Bot.cs")
MF = os.path.join(APP, "Bot", "ModFormats.cs")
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
def rep(t, old, new, n=1, label=""):
    c = t.count(old)
    assert c == n, "%s: expected %d got %d" % (label, n, c)
    return t.replace(old, new)

# ---------------- ModFormats: crisp constant block hold ----------------
t, bom, crlf = rd(MF)
t = rep(t, "        // then SPACE is held 50-75 ms, so strum time falls inside the hold with margin on both sides.\n",
           "        // then SPACE is held BlockHoldMs, so strum time falls inside the hold.\n", label="mf comment")
t = rep(t, "        private static readonly Random blockRng = new Random();\n        public static int BlockHoldMs() { return 50 + blockRng.Next(0, 26); }\n",
           "        public const int BlockHoldMs = 28;   // crisp and consistent; Bot extends it when attacks overlap\n", label="mf hold")
wr(MF, t, bom, crlf)
print("ModFormats: constant 28 ms block hold")

# ---------------- Bot.cs ----------------
t, bom, crlf = rd(BOT)

# state fields replace holdTimes
t = rep(t, "        public float[] holdTimes = {0,0,0,0};\n",
'''        // Per-lane key state, owned by the play thread. laneReleaseAt is on the watch clock (ms).
        private readonly bool[] laneDown = new bool[4];
        private readonly double[] laneReleaseAt = new double[4];
        private readonly List<double>[] laneTimes = new List<double>[4];
        private static readonly Keys[] LaneKeys = { Keys.Left, Keys.Down, Keys.Up, Keys.Right };
''', label="holdTimes field")

# build lane timings after the chart loads
t = rep(t, "            mBot = new MapBot(songDirectory, ParseFormat, ModName);\n",
           "            mBot = new MapBot(songDirectory, ParseFormat, ModName);\n            BuildLaneTimes();\n", label="load build")

# play thread: clean lane state on start, release on exit (finally)
t = rep(t, "            nPlay.Clear();\n", "            nPlay.Clear();\n            ReleaseAllLanes();\n", label="start clean")
t = rep(t, '                Form1.WriteToConsole("Exception on Play Thread\\n" + e);\n            }\n',
           '                Form1.WriteToConsole("Exception on Play Thread\\n" + e);\n            }\n'
           '            finally\n            {\n                ReleaseAllLanes();   // never leave a key stuck down\n            }\n', label="finally")

# paused: release everything
t = rep(t, "                        Thread.Sleep(100);\n                        continue;",
           "                        ReleaseAllLanes();\n                        Thread.Sleep(100);\n                        continue;", label="pause release")

# release due lanes every loop pass (replaces the old holdTimes block)
t = rep(t, "                    int i = 0;\n", "                    ReleaseDueLanes(watch.Elapsed.TotalMilliseconds);\n\n                    int i = 0;\n", label="release call")
t, n = re.subn(r"                    // check if we should let go of holds.*?(?=                    if \(!Playing\)\n                        break;)",
               "", t, count=1, flags=re.S)
assert n == 1, "old hold-release block not found"

# notes fire at chart time (no 22 ms early bias)
t = rep(t, "(IsBlockNote(n) ? ModFormats.BlockLeadMs : 22)", "(IsBlockNote(n) ? ModFormats.BlockLeadMs : FireBiasMs)", label="fire bias")

# keep Block / BlockRelease verbatim except the release poll (Sleep(2) overshoots on Windows)
i_block = t.index("        public bool IsBlockNote")
i_handle = t.index("        public void HandleNote")
seg = t[i_block:i_handle]
seg = rep(seg, "                Thread.Sleep(2);\n", "                Thread.SpinWait(50);   // Sleep(2) can overshoot ~15 ms on Windows\n", label="block poll")

NEW_TAIL = seg + r'''        // Key timing, milliseconds.
        private const double TapMs = 18;          // default tap length (was a random 50-75 ms)
        private const double MinTapMs = 2;        // floor when the next same-lane note is very close
        private const double LaneResetMs = 1.5;   // KeyUp -> KeyDown gap on a same-lane jack
        private const double FireBiasMs = 0;      // notes fire at chart time; F2/F3 offset does latency

        public void HandleNote(FNFSong.FNFNote n)
        {
            if (IsBlockNote(n))
            {
                Block(ModFormats.BlockHoldMs);
                notesPlayed++;
                return;
            }

            int type = (int)n.Type;
            if (type < 0 || type > 7)
            {
                notesPlayed++;
                return;
            }

            int lane = type % 4;
            double now = watch.Elapsed.TotalMilliseconds;

            // Holds release at exactly their chart end. Taps are short and fixed, shortened only
            // when the next note on the same lane comes sooner than that.
            double holdMs = n.Length > 0 ? (double)n.Length : TapHoldMs(lane, (double)n.Time);
            PressLane(lane, now + holdMs);

            notesPlayed++;
        }

        // min(TapMs, gap / 2) so the key is up before the next note on this lane.
        private double TapHoldMs(int lane, double chartTime)
        {
            double next = NextSameLaneTime(lane, chartTime);
            if (double.IsPositiveInfinity(next)) return TapMs;
            return Math.Max(MinTapMs, Math.Min(TapMs, (next - chartTime) * 0.5));
        }

        private void PressLane(int lane, double releaseAtMs)
        {
            Keys key = LaneKeys[lane];
            if (laneDown[lane])
            {
                // Lane still down (sustain or previous tap): release first so the engine sees a new press.
                NativeKeyboard.KeyUp(key);
                SpinWaitMs(LaneResetMs);
            }
            NativeKeyboard.KeyDown(key);
            laneDown[lane] = true;
            laneReleaseAt[lane] = releaseAtMs;   // a newer press replaces the older release time
        }

        private void ReleaseDueLanes(double nowMs)
        {
            for (int l = 0; l < 4; l++)
            {
                if (laneDown[l] && nowMs >= laneReleaseAt[l])
                {
                    NativeKeyboard.KeyUp(LaneKeys[l]);
                    laneDown[l] = false;
                }
            }
        }

        private void ReleaseAllLanes()
        {
            for (int l = 0; l < 4; l++)
            {
                if (laneDown[l])
                {
                    NativeKeyboard.KeyUp(LaneKeys[l]);
                    laneDown[l] = false;
                }
            }
        }

        // Sorted chart times of every note the bot presses, per lane (block notes excluded).
        private void BuildLaneTimes()
        {
            for (int l = 0; l < 4; l++) laneTimes[l] = new List<double>();
            foreach (FNFSong.FNFSection sect in mBot.song.Sections)
            {
                foreach (FNFSong.FNFNote n in mBot.GetHitNotes(sect))
                {
                    if (IsBlockNote(n)) continue;
                    int type = (int)n.Type;
                    if (type < 0 || type > 7) continue;
                    laneTimes[type % 4].Add((double)n.Time);
                }
            }
            foreach (List<double> times in laneTimes) times.Sort();
        }

        // First chart time strictly after 'after' on this lane, or +infinity if none.
        private double NextSameLaneTime(int lane, double after)
        {
            List<double> times = laneTimes[lane];
            int lo = 0, hi = times.Count;
            while (lo < hi)
            {
                int mid = (lo + hi) / 2;
                if (times[mid] <= after) lo = mid + 1;
                else hi = mid;
            }
            return lo < times.Count ? times[lo] : double.PositiveInfinity;
        }

        // Thread.Sleep is too coarse for 1-2 ms gaps on Windows; spin on the high-resolution timer.
        private static void SpinWaitMs(double ms)
        {
            long target = Stopwatch.GetTimestamp() + (long)(ms * Stopwatch.Frequency / 1000.0);
            while (Stopwatch.GetTimestamp() < target)
                Thread.SpinWait(20);
        }
    }
}
'''
t = t[:i_block] + NEW_TAIL
t = t.replace("        private bool[] boolAr = new[] {false, false, false, false};\n", "")
wr(BOT, t, bom, crlf)
print("Bot.cs patched")

# --- leftovers check
hits = [p for p in [BOT] if re.search(r"holdTimes|HumanTapMs|HumanHoldMs|BlockHoldMs\(\)|Thread\.Sleep\(Convert|: 22\)", open(p, encoding='utf-8-sig').read())]
print("leftovers in Bot.cs:", hits or "none")

# ---------------- build ----------------
for cfg in ["Release", "Debug"]:
    r = subprocess.run(["dotnet", "build", SLN, "-c", cfg, "--no-incremental", "-nologo"],
                       capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    open(os.path.join(ROOT, "spam_build_%s.log" % cfg), "w", encoding="utf-8").write(out)
    summary = [l.strip() for l in out.splitlines() if re.search(r"(Build succeeded|Build FAILED|Warning\(s\)|Error\(s\))", l)]
    codes = re.findall(r"(warning|error) (\w+):", out)
    errs = [l.strip() for l in out.splitlines() if ": error " in l][:8]
    print("%s exit=%d | %s | diagnostics=%s" % (cfg, r.returncode, " / ".join(summary), codes or "none"))
    for e in errs: print("   ", e[:300])
