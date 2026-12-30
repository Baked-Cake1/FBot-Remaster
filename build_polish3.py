import json
steps = [
 {"tool": "run_cmd", "arguments": {"cmd": "dotnet build FBot-Remaster\\FNFBot20\\FNFBot20.csproj -c Release --nologo -p:OutDir=_polish_out/ > polish_build_Release.log 2>&1 & type polish_build_Release.log"}},
]
json.dump(steps, open('build_steps.json', 'w', encoding='utf-8'))
