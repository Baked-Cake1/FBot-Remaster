import os, subprocess
ROOT = r"C:\Users\Blake\Documents\_Projects\P\Project FBot"
P = os.path.join(ROOT, "FBot-Remaster")
t = open(os.path.join(P, "FNFBot20", "FNFBot20.csproj"), encoding="utf-8-sig").read()
print("===== csproj first 75 lines")
print("\n".join(t.splitlines()[:75]))
print("===== packs versions")
for pk in ["Microsoft.NETCore.App.Ref", "Microsoft.WindowsDesktop.App.Ref"]:
    print(pk, subprocess.run('dir /b "C:\\Program Files\\dotnet\\packs\\%s"' % pk, shell=True, capture_output=True, text=True).stdout.split())
print("===== nuget cache versions")
for pk in ["newtonsoft.json", "inputsimulator"]:
    print(pk, subprocess.run('dir /b "%%USERPROFILE%%\\.nuget\\packages\\%s"' % pk, shell=True, capture_output=True, text=True).stdout.split())
