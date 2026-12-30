import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
APP = os.path.join(ROOT, "FBot-Remaster", "FNFBot20")
L = open(os.path.join(APP, "Bot", "Bot.cs"), encoding="utf-8-sig").read().splitlines()
def show(a, b):
    for i in range(a - 1, min(b, len(L))):
        print("%d: %s" % (i + 1, L[i]))
print("---- 108-200"); show(108, 200)
