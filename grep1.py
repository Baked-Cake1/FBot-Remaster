import os, re
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
pats = [r"WindowsInput", r"InputSimulator", r"simulator", r"VirtualKeyCode", r"KeyDown", r"KeyUp", r"KeyPress",
        r"IsKeyDown", r"keybd_event", r"DllImport", r"\.Abort\(", r"System\.Drawing", r"Bitmap", r"Graphics", r"Color\.",
        r"Resources\\", r"BinaryFormatter", r"Settings\.Default", r"Properties\.Resources", r"ImplicitUsings", r"Thread\."]
for dp, dn, fn in os.walk(P):
    dn[:] = [d for d in dn if d.lower() not in ("bin", "obj", "lib", "packages", "_bak_aflac_block", "resources")]
    for f in fn:
        if not f.endswith(".cs"): continue
        p = os.path.join(dp, f)
        for i, line in enumerate(open(p, encoding="utf-8-sig", errors="replace").read().splitlines(), 1):
            for pat in pats:
                if re.search(pat, line):
                    print("%s:%d [%s] %s" % (os.path.relpath(p, ROOT), i, pat, line.strip()[:150]))
                    break
