import os, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P = os.path.join(ROOT, "FBot-Remaster")
def show(p):
    print("=====", os.path.relpath(p, ROOT))
    print(open(p, encoding="utf-8-sig", errors="replace").read())
show(os.path.join(P, "FNFBot20", "FNFBot20.csproj"))
show(os.path.join(P, "FNFBot20.sln"))
show(os.path.join(P, "FNFBot20", "App.config"))
show(os.path.join(P, "FNFBot20", "Properties", "AssemblyInfo.cs"))
show(os.path.join(P, "FNFBot20", "Program.cs"))
print("===== packs dir")
print(subprocess.run('dir /b "C:\\Program Files\\dotnet\\packs"', shell=True, capture_output=True, text=True).stdout)
print("===== nuget cache")
print(subprocess.run('dir /b "%USERPROFILE%\\.nuget\\packages" 2>nul', shell=True, capture_output=True, text=True).stdout[:1500])
