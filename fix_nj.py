import os, shutil, re

SRC = r"C:\Users\Blake\Documents\FNFBot-Remastered\FNFBot-master\FNFBot20\bin\Debug\Newtonsoft.Json.dll"
PROJ = os.path.join("FBot-Remaster", "FNFBot20")
LIB = os.path.join(PROJ, "Lib")
CSPROJ = os.path.join(PROJ, "FNFBot20.csproj")
OUT = os.path.join(PROJ, "bin", "Debug", "Newtonsoft.Json.dll")

# 1) vendor the exact Newtonsoft 12.0.0.0 build the bot was built against
os.makedirs(LIB, exist_ok=True)
shutil.copy2(SRC, os.path.join(LIB, "Newtonsoft.Json.dll"))
shutil.copy2(SRC, OUT)

# 2) add a real reference so MSBuild copies it to bin\Debug on every build
raw = open(CSPROJ, "rb").read()
bom = raw.startswith(b"\xef\xbb\xbf")
text = raw.decode("utf-8-sig")
crlf = "\r\n" in text
t = text.replace("\r\n", "\n")
if "Newtonsoft.Json" in t:
    print("csproj already references Newtonsoft.Json; not adding")
else:
    lines = t.split("\n")
    idx = [i for i, l in enumerate(lines) if l.strip() == '<Reference Include="System" />']
    assert len(idx) == 1, "anchor count %d" % len(idx)
    i = idx[0]
    ind = lines[i][: len(lines[i]) - len(lines[i].lstrip())]
    block = [
        ind + '<Reference Include="Newtonsoft.Json, Version=12.0.0.0, Culture=neutral, PublicKeyToken=30ad4fe6b2a6aeed">',
        ind + '  <HintPath>Lib\\Newtonsoft.Json.dll</HintPath>',
        ind + '  <Private>True</Private>',
        ind + '</Reference>',
    ]
    lines[i:i] = block
    t = "\n".join(lines)
    out = t.replace("\n", "\r\n") if crlf else t
    data = out.encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    open(CSPROJ, "wb").write(data)
    print("csproj reference added")

print("copied:", os.path.getsize(OUT), "B")
