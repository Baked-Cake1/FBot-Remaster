import os, re, shutil

ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P    = os.path.join(ROOT, "FBot-Remaster")
APP  = os.path.join(P, "FNFBot20")
FAPI = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI")
BK   = os.path.join(ROOT, "_migration_backup_net8")

def rd(p):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    t = raw.decode("utf-8-sig")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), bom, crlf

def wr(p, t, bom, crlf):
    if crlf:
        t = t.replace("\n", "\r\n")
    open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))

def rep(t, old, new, n=1, label=""):
    c = t.count(old)
    assert c == n, "%s: expected %d match(es), got %d" % (label, n, c)
    return t.replace(old, new)

# ---------- 0. backup everything we are about to change ----------
os.makedirs(BK, exist_ok=True)
for src in [os.path.join(APP, "FNFBot20.csproj"), os.path.join(P, "FNFBot20.sln"),
            os.path.join(APP, "App.config"), os.path.join(APP, "packages.config"),
            os.path.join(APP, "Bot", "Bot.cs"), os.path.join(APP, "Bot", "KeyBot.cs"),
            os.path.join(APP, "Form1.cs")]:
    shutil.copy2(src, os.path.join(BK, os.path.basename(src)))
if os.path.isdir(os.path.join(APP, "Lib")) and not os.path.isdir(os.path.join(BK, "Lib")):
    shutil.copytree(os.path.join(APP, "Lib"), os.path.join(BK, "Lib"))
stray = os.path.join(P, "_bak_aflac_block")
if os.path.isdir(stray):
    shutil.move(stray, os.path.join(BK, "_bak_aflac_block"))
print("0 backup ->", BK)

# ---------- 1. Bot.cs: InputSimulator -> NativeKeyboard, Thread.Abort -> cancellation ----------
bot = os.path.join(APP, "Bot", "Bot.cs")
t, bom, crlf = rd(bot)
t = rep(t, "using WindowsInput;\nusing WindowsInput.Native;\n",
           "using System.Windows.Forms;\nusing FNFBot20.Input;\n", label="usings")
t = rep(t, "        public InputSimulator simulator = new InputSimulator();\n", "", label="simulator field")

t = rep(t, "        public void Load(string songDirectory)\n",
'''        private CancellationTokenSource playCts;

        // Replaces Thread.Abort (not supported on .NET 5+): ask the play loop to stop,
        // then give it a moment to leave the note it is on.
        private void StopPlayThread()
        {
            if (playCts != null) playCts.Cancel();
            Thread old = currentPlayThread;
            if (old != null && old.IsAlive && old != Thread.CurrentThread)
            {
                if (!old.Join(2000))
                    Form1.WriteToConsole("Previous play thread is still finishing a note.");
            }
        }

        public void Load(string songDirectory)
''', label="Load method")

t = rep(t, "            currentPlayThread?.Abort();\n",
           "            StopPlayThread();\n", label="abort in Load")
t = rep(t, "            currentPlayThread = new Thread(PlayThread);\n",
'''            playCts = new CancellationTokenSource();
            CancellationToken token = playCts.Token;
            currentPlayThread = new Thread(() => PlayThread(token));
''', label="thread start")
t = rep(t, "        private void PlayThread()\n",
           "        private void PlayThread(CancellationToken token)\n", label="PlayThread sig")
t = rep(t, "                while (true)\n                {\n                    if (!watch.IsRunning && Playing)",
           "                while (!token.IsCancellationRequested)\n                {\n                    if (!watch.IsRunning && Playing)", label="loop head")
t = rep(t, '                Form1.console.Text = "";\n                Playing = false;\n                Form1.WriteToConsole("Completed!");',
           '                if (token.IsCancellationRequested) return;   // cancelled: a newer play thread owns Playing now\n'
           '                Form1.console.Text = "";\n                Playing = false;\n                Form1.WriteToConsole("Completed!");', label="completed tail")

KEYMAP = {"LEFT": "Left", "RIGHT": "Right", "UP": "Up", "DOWN": "Down", "SPACE": "Space"}
t, n_sim = re.subn(r"simulator\.Keyboard\.(KeyDown|KeyUp)\(VirtualKeyCode\.(LEFT|RIGHT|UP|DOWN|SPACE)\);",
                   lambda m: "NativeKeyboard.%s(Keys.%s);" % (m.group(1), KEYMAP[m.group(2)]), t)
VK2NAME = {"0x25": "Left", "0x28": "Down", "0x26": "Up", "0x27": "Right"}
t, n_tap = re.subn(r"kBot\.KeyPress\((0x[0-9a-fA-F]{2}), 0x[0-9a-fA-F]{2}, HumanTapMs\(\)\);",
                   lambda m: "NativeKeyboard.KeyPress(Keys.%s, HumanTapMs());" % VK2NAME[m.group(1)], t)
assert n_sim == 11, "simulator calls replaced: %d (expected 11)" % n_sim
assert n_tap == 4, "tap calls replaced: %d (expected 4)" % n_tap
wr(bot, t, bom, crlf)
print("1 Bot.cs: %d simulator calls, %d tap calls converted" % (n_sim, n_tap))

# ---------- 2. KeyBot.cs: drop keybd_event + KeyPress (replaced by NativeKeyboard) ----------
kb = os.path.join(APP, "Bot", "KeyBot.cs")
t, bom, crlf = rd(kb)
t, n = re.subn(r'        \[DllImport\("user32\.dll", SetLastError = true\)\]\n        static extern void keybd_event.*?\n        public void KeyPress\(.*?\n        \}\n',
               "", t, count=1, flags=re.S)
assert n == 1, "keybd_event block not found"
wr(kb, t, bom, crlf)
print("2 KeyBot.cs: keybd_event + KeyPress removed")

# ---------- 3. Form1.cs: exit button no longer aborts threads ----------
f1 = os.path.join(APP, "Form1.cs")
t, bom, crlf = rd(f1)
t = rep(t, "            foreach(Thread t in currentThreads)\n                t.Abort();\n", "", label="exit abort")
wr(f1, t, bom, crlf)
print("3 Form1.cs: Thread.Abort loop removed")

# ---------- 4. remove legacy package / config files (backed up above) ----------
for p in [os.path.join(APP, "packages.config"), os.path.join(APP, "App.config")]:
    if os.path.exists(p):
        os.remove(p)
lib = os.path.join(APP, "Lib")
if os.path.isdir(lib):
    shutil.rmtree(lib)
print("4 removed packages.config, App.config, Lib\\")

# ---------- 5. write new files ----------
os.makedirs(os.path.join(APP, "Input"), exist_ok=True)
open(os.path.join(APP, "Input", "NativeKeyboard.cs"), "w", encoding="utf-8").write(r'''using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;

namespace FNFBot20.Input
{
    /// <summary>
    /// Zero-dependency keyboard injection through user32 SendInput.
    /// Every key is sent as a hardware scan code (KEYEVENTF_SCANCODE). Arrow keys and the
    /// navigation cluster also get KEYEVENTF_EXTENDEDKEY (E0 prefix).
    /// Thread-safe: each SendInput call is serialised with a lock.
    /// </summary>
    public static class NativeKeyboard
    {
        private const uint INPUT_KEYBOARD = 1;
        private const uint KEYEVENTF_EXTENDEDKEY = 0x0001;
        private const uint KEYEVENTF_KEYUP = 0x0002;
        private const uint KEYEVENTF_SCANCODE = 0x0008;
        private const uint MAPVK_VK_TO_VSC = 0x0000;

        private static readonly object sendLock = new object();

        // Virtual keys whose scan code carries the E0 prefix.
        private static readonly HashSet<int> extendedKeys = new HashSet<int>
        {
            (int)Keys.Left, (int)Keys.Up, (int)Keys.Right, (int)Keys.Down,
            (int)Keys.Insert, (int)Keys.Delete, (int)Keys.Home, (int)Keys.End,
            (int)Keys.PageUp, (int)Keys.PageDown, (int)Keys.RControlKey, (int)Keys.RMenu
        };

        static NativeKeyboard()
        {
            // SendInput silently fails if cbSize is wrong: 40 bytes on x64, 28 on x86.
            int expected = IntPtr.Size == 8 ? 40 : 28;
            int actual = Marshal.SizeOf(typeof(INPUT));
            if (actual != expected)
                throw new InvalidOperationException("INPUT is " + actual + " bytes, expected " + expected + ".");
        }

        public static bool KeyDown(Keys key) { return Send((int)key, false); }
        public static bool KeyDown(int virtualKeyCode) { return Send(virtualKeyCode, false); }

        public static bool KeyUp(Keys key) { return Send((int)key, true); }
        public static bool KeyUp(int virtualKeyCode) { return Send(virtualKeyCode, true); }

        public static bool KeyPress(Keys key, int holdMs = 25) { return KeyPress((int)key, holdMs); }
        public static bool KeyPress(int virtualKeyCode, int holdMs = 25)
        {
            if (!Send(virtualKeyCode, false)) return false;
            Thread.Sleep(holdMs);
            return Send(virtualKeyCode, true);
        }

        public static bool IsKeyDown(Keys key) { return IsKeyDown((int)key); }
        public static bool IsKeyDown(int virtualKeyCode)
        {
            return (GetAsyncKeyState(virtualKeyCode) & 0x8000) != 0;
        }

        public static ushort ScanCodeFor(int virtualKeyCode)
        {
            return (ushort)MapVirtualKey((uint)virtualKeyCode, MAPVK_VK_TO_VSC);
        }

        private static bool Send(int virtualKeyCode, bool keyUp)
        {
            ushort scan = ScanCodeFor(virtualKeyCode);
            if (scan == 0) return false;   // this VK has no scan code

            uint flags = KEYEVENTF_SCANCODE;
            if (extendedKeys.Contains(virtualKeyCode)) flags |= KEYEVENTF_EXTENDEDKEY;
            if (keyUp) flags |= KEYEVENTF_KEYUP;

            INPUT[] inputs = new INPUT[1];
            inputs[0].type = INPUT_KEYBOARD;
            inputs[0].u.ki.wVk = 0;            // must be 0 when KEYEVENTF_SCANCODE is set
            inputs[0].u.ki.wScan = scan;
            inputs[0].u.ki.dwFlags = flags;
            inputs[0].u.ki.time = 0;
            inputs[0].u.ki.dwExtraInfo = IntPtr.Zero;

            lock (sendLock)
            {
                return SendInput(1, inputs, Marshal.SizeOf(typeof(INPUT))) == 1;
            }
        }

        #region Win32

        [StructLayout(LayoutKind.Sequential)]
        private struct INPUT
        {
            public uint type;
            public InputUnion u;
        }

        [StructLayout(LayoutKind.Explicit)]
        private struct InputUnion
        {
            [FieldOffset(0)] public MOUSEINPUT mi;
            [FieldOffset(0)] public KEYBDINPUT ki;
            [FieldOffset(0)] public HARDWAREINPUT hi;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct MOUSEINPUT
        {
            public int dx;
            public int dy;
            public uint mouseData;
            public uint dwFlags;
            public uint time;
            public IntPtr dwExtraInfo;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct KEYBDINPUT
        {
            public ushort wVk;
            public ushort wScan;
            public uint dwFlags;
            public uint time;
            public IntPtr dwExtraInfo;
        }

        [StructLayout(LayoutKind.Sequential)]
        private struct HARDWAREINPUT
        {
            public uint uMsg;
            public ushort wParamL;
            public ushort wParamH;
        }

        [DllImport("user32.dll", SetLastError = true)]
        private static extern uint SendInput(uint nInputs, INPUT[] pInputs, int cbSize);

        [DllImport("user32.dll", EntryPoint = "MapVirtualKeyW")]
        private static extern uint MapVirtualKey(uint uCode, uint uMapType);

        [DllImport("user32.dll")]
        private static extern short GetAsyncKeyState(int vKey);

        #endregion
    }
}
''')
print("5 wrote Input\\NativeKeyboard.cs")

# ---------- 6. verify nothing legacy is left in the bot source ----------
leftovers = []
for dp, dn, fn in os.walk(APP):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj")]
    for f in fn:
        if f.endswith(".cs"):
            p = os.path.join(dp, f)
            s = open(p, encoding="utf-8-sig", errors="replace").read()
            for pat in ["WindowsInput", "InputSimulator", "simulator", "VirtualKeyCode", ".Abort(", "keybd_event", "kBot.KeyPress"]:
                if pat in s:
                    leftovers.append("%s: %s" % (os.path.relpath(p, ROOT), pat))
print("6 leftovers:", leftovers or "none")
