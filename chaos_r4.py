import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
txt = open(os.path.join(ROOT, "_chaos_checker.txt"), encoding="utf-8").read().splitlines()
print("== checker report around chaos/tutorial/hey (with next lines)")
for i, l in enumerate(txt):
    if "chaos" in l.lower() or "tutorial/events" in l or "Hey" in l:
        for k in range(i, min(i + 3, len(txt))):
            print("  " + txt[k][:260])
        print("  --")
print("== fnfbot_chart_check.py")
src = open(os.path.join(ROOT, "fnfbot_chart_check.py"), encoding="utf-8").read()
print(src[:9000])
