import os, re
B = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\FBot-Remaster\FNFBot20"
pat = re.compile(r"Stopwatch|watchTime|Elapsed|Ticks|songTime|time\b|Time\b|offset|Offset|Timer|Thread|Task|Sleep|void Play|CheckDirectory|button2_Click|Keys\.F|class |public .*\(|private .*\(|Tick", re.I)
files = [os.path.join(B, "Form1.cs"), os.path.join(B, "Form1.Designer.cs")] + [os.path.join(B, "Bot", f) for f in os.listdir(os.path.join(B, "Bot")) if f.endswith(".cs")] + [os.path.join(B, "Program.cs")]
for p in files:
    lines = open(p, encoding="utf-8-sig", errors="replace").read().splitlines()
    print("=====", p.replace(B, "."), len(lines), "lines")
    for i, l in enumerate(lines, 1):
        if pat.search(l) and len(l) < 200 and not l.strip().startswith("//"):
            print("%4d| %s" % (i, l.rstrip()))
