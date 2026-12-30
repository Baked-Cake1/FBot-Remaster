import os
p = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\psych_rebuild.py"
if os.path.exists(p):
    os.remove(p); print("removed")
else:
    print("not present")
