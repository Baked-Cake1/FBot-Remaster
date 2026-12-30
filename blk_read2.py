import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
bot = os.path.join(ROOT, "FBot-Remaster", "FNFBot20", "Bot", "Bot.cs")
L = open(bot, encoding="utf-8-sig").read().splitlines()
def show(a, b):
    for i in range(a - 1, min(b, len(L))):
        print("%d: %s" % (i + 1, L[i]))
print("--- decls"); 
for i, l in enumerate(L, 1):
    if ("watch" in l and ("Stopwatch" in l or "private" in l or "public" in l)) or ("offset" in l and ("public" in l or "private" in l or "float" in l)):
        print("%d: %s" % (i, l))
print("--- fire check"); show(170, 178)
print("--- block region"); show(236, 292)
