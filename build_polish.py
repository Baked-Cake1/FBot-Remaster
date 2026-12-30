import json
def read(p): return open(p, encoding='utf-8').read()
steps = [
 {"tool": "run_cmd", "arguments": {"cmd": "if not exist _polish_backup mkdir _polish_backup & copy /Y FBot-Remaster\\FNFBot20\\SettingsForm.cs _polish_backup\\ & copy /Y FBot-Remaster\\FNFBot20\\Form1.Theme.cs _polish_backup\\"}},
 {"tool": "write_file", "arguments": {"path": "FBot-Remaster/FNFBot20/UI/WindowShape.cs", "content": read("new_WindowShape.cs")}},
 {"tool": "write_file", "arguments": {"path": "FBot-Remaster/FNFBot20/SettingsForm.cs", "content": read("new_SettingsForm.cs")}},
 {"tool": "write_file", "arguments": {"path": "_polish/patch_theme.py", "content": read("_polish/patch_theme.py")}},
 {"tool": "run_cmd", "arguments": {"cmd": "python _polish/patch_theme.py"}},
 {"tool": "run_cmd", "arguments": {"cmd": "dotnet build FBot-Remaster\\FNFBot20\\FNFBot20.csproj -c Release --nologo > polish_build_Release.log 2>&1 & type polish_build_Release.log"}},
]
json.dump(steps, open('build_steps.json', 'w', encoding='utf-8'))
print('ok', len(steps))
