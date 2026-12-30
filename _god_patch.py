import os, shutil
BK = '_kade/backup6'
os.makedirs(BK, exist_ok=True)
MB = 'FBot-Remaster/FNFBot20/Bot/MapBot.cs'
BO = 'FBot-Remaster/FNFBot20/Bot/Bot.cs'
NEW_METHODS = r'''        // Shaggy x Matt, 9 keys (Final Destination God Mode). Lanes 18-26 are fire notes (Shaggy): never
        // pressed, and they are not in GetHitNotes. Lanes 36-44 are warning notes (Matt): always pressed,
        // on lane type - 36. Lanes 0-8 are the normal notes. No other chart uses these lanes.
        private bool IsMatt9 { get { return ModFormats.IsShaggyMatt(ParseFormat, ModName) && KeyCount == 9; } }

        public bool IsWarningNote(FNFSong.FNFNote n)
        {
            int type = (int)n.Type;
            return IsMatt9 && type >= 4 * KeyCount && type < 5 * KeyCount;
        }

'''
EDITS = {
 MB: [
  ('        public List<FNFSong.FNFNote> GetHitNotes(FNFSong.FNFSection sect)\n',
   NEW_METHODS + '        public List<FNFSong.FNFNote> GetHitNotes(FNFSong.FNFSection sect)\n'),
  ('                else if (IsPlayerNote(sect, n))\n',
   '                else if (IsWarningNote(n))\n'
   '                    notes.Add(n);   // Final Destination God Mode: Matt\'s warning notes are always hit\n'
   '                else if (IsPlayerNote(sect, n))\n'),
 ],
 BO: [
  ('            if (type < 0 || type >= laneCount * 2)\n            {\n',
   '            if (type < 0 || (type >= laneCount * 2 && !mBot.IsWarningNote(n)))\n            {\n'),
  ('                    if (type < 0 || type >= laneCount * 2) continue;\n',
   '                    if (type < 0 || (type >= laneCount * 2 && !mBot.IsWarningNote(n))) continue;\n'),
 ],
}
def load(p):
    raw = open(p, 'rb').read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    text = raw[3:].decode('utf-8') if bom else raw.decode('utf-8')
    crlf = '\r\n' in text
    return bom, crlf, text.replace('\r\n', '\n')
results = {}
for p, pairs in EDITS.items():
    bom, crlf, t = load(p)
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            raise SystemExit('ANCHOR FAIL %s count=%d: %r' % (p, n, old[:70]))
        t = t.replace(old, new)
    results[p] = (bom, crlf, t)
print('anchors ok')
for p, (bom, crlf, t) in results.items():
    shutil.copy(p, os.path.join(BK, os.path.basename(p)))
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
    print('wrote', p, 'bom=%s crlf=%s' % (bom, crlf))
