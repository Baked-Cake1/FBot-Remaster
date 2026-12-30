import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
def show(p, a, b):
    L = open(p, encoding="utf-8-sig").read().splitlines()
    print("----- %s [%d-%d]" % (os.path.basename(p), a, b))
    for i in range(a - 1, min(b, len(L))):
        print("%d: %s" % (i + 1, L[i]))
show(os.path.join(P, "Form1.cs"), 1, 80)
show(os.path.join(P, "Form1.cs"), 136, 150)
show(os.path.join(P, "Bot", "RenderBot.cs"), 1, 30)
