import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
pats = [r"WindowsInput", r"InputSimulator", r"simulator", r"VirtualKeyCode", r"KeyDown", r"KeyUp", r"KeyPress\(",
        r"keybd_event", r"\.Abort\(", r"Thread", r"Settings\.Default", r"Resources\.", r"Graphics", r"Bitmap", r"Color", r"Keys\."]
files = [os.path.join(P, "Bot", "Bot.cs"), os.path.join(P, "Bot", "KeyBot.cs"), os.path.join(P, "Form1.cs"),
         os.path.join(P, "Bot", "RenderBot.cs"), os.path.join(P, "Bot", "MapBot.cs"), os.path.join(P, "Bot", "ModFormats.cs")]
for p in files:
    for i, line in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
        for pat in pats:
            if re.search(pat, line):
                print("%s:%d %s" % (os.path.basename(p), i, line.strip()[:140]))
                break
