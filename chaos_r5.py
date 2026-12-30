import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
txt = open(os.path.join(ROOT, "_chaos_checker.txt"), encoding="utf-8").read().splitlines()
show = False
for i, l in enumerate(txt):
    if l.startswith("[") and ("chaos" in l or "tutorial/events" in l):
        for k in range(i, min(i + 6, len(txt))):
            if txt[k].strip() == "" and k > i: break
            print(txt[k][:240])
        print("--")
