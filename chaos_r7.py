import os
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
base = os.path.join(ROOT, "FNFDataAPI", "FNFDataAPI")
print("exists:", os.path.isdir(base))
for dp, dn, fn in os.walk(base):
    for f in fn:
        if f.endswith((".cs", ".csproj")) and "obj" not in dp and "bin" not in dp:
            print(os.path.relpath(os.path.join(dp, f), base), os.path.getsize(os.path.join(dp, f)))
