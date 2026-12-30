import json
def read(p): return open(p, encoding='utf-8').read()
steps = [
 {"tool": "write_file", "arguments": {"path": "FBot-Remaster/FNFBot20/UI/WindowShape.cs", "content": read("new_WindowShape.cs")}},
 {"tool": "run_cmd", "arguments": {"cmd": "dotnet build FBot-Remaster\\FNFBot20\\FNFBot20.csproj -c Release --nologo > polish_build_Release.log 2>&1 & type polish_build_Release.log"}},
]
json.dump(steps, open('build_steps.json', 'w', encoding='utf-8'))
