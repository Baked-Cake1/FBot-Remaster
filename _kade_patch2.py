import os, shutil
BK = '_kade/backup2'
os.makedirs(BK, exist_ok=True)
PH = 'FBot-Remaster/FNFBot20/Psych/PsychHook.cs'
FS = 'FNFDataAPI/FNFDataAPI/FridayNightFunkin/FNFSong.cs'
NORMALIZE = r'''        // Flat charts look like {"song": "Name", "bpm": n, "sections": n, "notes": [{"lengthInSteps": 16, "notes": [[time, lane], ...]}]}.
        // They are rewritten to the wrapped legacy shape first. Lanes are kept as they are. Every section is
        // read as the player's (mustHitSection = true), so lanes 0-3 are the player's notes and 4-7 the opponent's.
        private static string NormalizeChart(string text)
        {
            JObject root;
            try
            {
                root = JObject.Parse(text);
            }
            catch (Exception)
            {
                return text;
            }

            JToken name = root["song"];
            JArray flat = root["notes"] as JArray;
            if (name == null || name.Type != JTokenType.String || flat == null)
                return text;

            JToken bpm = root["bpm"] != null ? root["bpm"].DeepClone() : new JValue(100);
            JArray sections = new JArray();
            foreach (JToken item in flat)
            {
                JObject flatSection = item as JObject;
                if (flatSection == null)
                    continue;

                JArray sectionNotes = new JArray();
                JArray pairs = flatSection["notes"] as JArray;
                if (pairs != null)
                {
                    foreach (JToken pair in pairs)
                    {
                        JArray p = pair as JArray;
                        if (p == null || p.Count < 2)
                            continue;
                        sectionNotes.Add(new JArray(p[0].DeepClone(), p[1].DeepClone(), p.Count > 2 ? p[2].DeepClone() : new JValue(0)));
                    }
                }

                JObject section = new JObject();
                section["lengthInSteps"] = flatSection["lengthInSteps"] != null ? flatSection["lengthInSteps"].DeepClone() : new JValue(16);
                section["bpm"] = bpm.DeepClone();
                section["changeBPM"] = new JValue(false);
                section["mustHitSection"] = new JValue(true);
                section["typeOfSection"] = new JValue(0);
                section["sectionNotes"] = sectionNotes;
                sections.Add(section);
            }

            JObject song = new JObject();
            song["song"] = name.DeepClone();
            song["bpm"] = bpm.DeepClone();
            song["speed"] = new JValue(1);
            song["needsVoices"] = new JValue(false);
            song["player1"] = new JValue("bf");
            song["player2"] = new JValue("dad");
            song["notes"] = sections;

            JObject wrapped = new JObject();
            wrapped["song"] = song;
            wrapped["bpm"] = bpm.DeepClone();
            wrapped["sections"] = new JValue(sections.Count);
            wrapped["notes"] = sections.DeepClone();
            return wrapped.ToString();
        }

'''
EDITS = {
 PH: [
  (r'''            { 1736636782u, 0x1C13A70u },
        };''', r'''            { 1736636782u, 0x1C13A70u },
            // Kade Engine 1.8 (Kade Engine.exe, TimeDateStamp 1635117948): Conductor.songPosition at .data+0xAA3DA0 (ms).
            { 1635117948u, 0xAA3DA0u },
        };'''),
 ],
 FS: [
  ('using Newtonsoft.Json;\n', 'using Newtonsoft.Json;\nusing Newtonsoft.Json.Linq;\n'),
  (r'''            dataRoot = JsonConvert.DeserializeObject<Song.Root>(File.ReadAllText(songPath).TrimEnd('\0', ' ', '\t', '\r', '\n'));''',
   r'''            dataRoot = JsonConvert.DeserializeObject<Song.Root>(NormalizeChart(File.ReadAllText(songPath).TrimEnd('\0', ' ', '\t', '\r', '\n')));'''),
  ('        public FNFSong()\n', NORMALIZE + '        public FNFSong()\n'),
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
            raise SystemExit('ANCHOR FAIL %s count=%d: %r' % (p, n, old[:60]))
        t = t.replace(old, new)
    results[p] = (bom, crlf, t)
print('anchors ok')
for p, (bom, crlf, t) in results.items():
    shutil.copy(p, os.path.join(BK, p.replace('/', '__')))
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(('\ufeff' if bom else '').encode('utf-8') + t.encode('utf-8'))
    print('wrote', p, 'bom=%s crlf=%s' % (bom, crlf))
