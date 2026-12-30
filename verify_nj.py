import subprocess
for p in [r"FBot-Remaster\FNFBot20\bin\Debug\Newtonsoft.Json.dll", r"FBot-Remaster\FNFBot20\bin\Debug\FNFBot20.exe"]:
    ps = "$a=[System.Reflection.AssemblyName]::GetAssemblyName((Resolve-Path '%s').Path); $a.FullName" % p
    print(p, "->", subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip())
ps = "$a=[System.Reflection.Assembly]::ReflectionOnlyLoadFrom((Resolve-Path 'FBot-Remaster\\FNFBot20\\bin\\Debug\\FNFBot20.exe').Path); $a.GetReferencedAssemblies() | ?{$_.Name -eq 'Newtonsoft.Json'} | %%{$_.FullName}"
print("exe refs ->", subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip())
