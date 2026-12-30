import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
L = open(os.path.join(APP, "Bot", "Bot.cs"), encoding="utf-8-sig").read().splitlines()
for i in range(199, 300):
    print("%d: %s" % (i + 1, L[i]))
