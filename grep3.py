import os, re
B = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\FBot-Remaster\FNFBot20"
checks = {
 "Form1.Designer.cs": r"ToolTip|pnlTop|label1|label2|button1 |button2 |Location = |FNF Game|checkBox1|Size = new System.Drawing.Size\(\d+, \d+\);\s*$",
 "Form1.Theme.cs": r"StyleChip|label1|label2|pnlTop|ApplyTheme|button1|button2|FNF Game|MouseDown|Dir|Placeholder|tip",
 "Form1.cs": r"FNF Game|DirPlaceholder|Placeholder|Enter|KeyDown|ToolTip",
}
for f, pat in checks.items():
    p = os.path.join(B, f)
    lines = open(p, encoding="utf-8-sig", errors="replace").read().splitlines()
    print("=====", f, len(lines))
    for i, l in enumerate(lines, 1):
        if re.search(pat, l):
            print("%4d| %s" % (i, l.rstrip()[:180]))
