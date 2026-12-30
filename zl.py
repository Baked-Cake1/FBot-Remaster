import zipfile, os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot\testings"
print(open(os.path.join(ROOT, "mods", "readme.txt"), encoding="utf-8", errors="replace").read())
print("-----")
print(open(os.path.join(ROOT, "assets", "shared", "readme.txt"), encoding="utf-8", errors="replace").read())
print("----- zip entries")
z = zipfile.ZipFile(os.path.join(ROOT, "mods", "modTemplate.zip"))
for n in z.namelist()[:80]:
    print(n)
