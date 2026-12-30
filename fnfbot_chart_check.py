#!/usr/bin/env python3
"""
FNFBot chart compatibility checker.

Reproduces the exact chart path FNFBot20 uses:

    FNFSong(path)
      -> JsonConvert.DeserializeObject<Song.Root>(File.ReadAllText(path))
      -> dataRoot.song.Notes               (the inner "song" object)
      -> new FNFSection(n) -> new FNFNote(n[0], n[1], n[2])

    MapBot.GetHitNotes(sect)
      -> (sect.MustHitSection && type < 4) || (!sect.MustHitSection && type >= 4)

    Bot.HandleNote(n)
      -> if (n.Length > 0) holdTimes[(int)n.Type % 4] = ...   // C# remainder

Matches the patched FNFDataAPI FNFNote: slot 2 text = event (skipped),
slots 3+ = annotation (not converted).
"""

import json
import os
import sys


def cs_remainder(a, b):
    # C# % keeps the sign of the dividend: -1 % 4 == -1 (Python would give 3)
    return a - b * int(a / b)


def to_decimal(value):
    """Mirror Newtonsoft's conversion into System.Decimal.
    Returns a float, raises ValueError with the Newtonsoft-style message."""
    if isinstance(value, bool):
        raise ValueError("Unexpected character encountered while parsing value: "
                         + ("t" if value else "f"))
    if value is None:
        raise ValueError("Error converting value {null} to type 'System.Decimal'")
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            raise ValueError("Could not convert string to decimal: " + value)
    raise ValueError("Error converting value " + repr(value)
                     + " to type 'System.Decimal'")


def is_event_name(value):
    """Slot 2 text that is not a number is a Psych event name (FNFNote.IsEvent)."""
    if not isinstance(value, str):
        return False
    try:
        float(value)
        return False
    except ValueError:
        return True


def classify_bad_note(note, bad_index, bad_value):
    """Name the kind of payload the bot choked on."""
    note_type = note[1] if len(note) > 1 else None
    if isinstance(bad_value, str):
        if note_type == -1:
            return "Psych event note (type -1, event name in slot 2)"
        return "Psych note annotation string in slot %d" % bad_index
    if isinstance(bad_value, bool):
        return "boolean flag in slot %d (Psych note flag)" % bad_index
    if bad_value is None:
        return "null in slot %d" % bad_index
    return "unsupported value in slot %d" % bad_index


def check_chart(path):
    """Return a dict describing whether FNFBot can load and play this chart."""
    try:
        with open(path, encoding="utf-8-sig") as fh:
            data = json.loads(fh.read().rstrip("\x00 \t\r\n"))   # Doido \0 padding
    except Exception as e:
        return {"ok": False, "where": "", "error": type(e).__name__ + ": " + str(e),
                "kind": "malformed JSON"}

    if not isinstance(data, dict):
        return {"ok": False, "where": "$", "kind": "bad root",
                "error": "JsonSerializationException: root is " + type(data).__name__}

    song = data.get("song")
    if not isinstance(song, dict):
        return {"ok": False, "where": "$.song", "kind": "not a song chart",
                "error": "NullReferenceException: no 'song' object (dataRoot.song.Notes)"}

    notes = song.get("notes")
    if not isinstance(notes, list):
        return {"ok": False, "where": "$.song.notes", "kind": "not a song chart",
                "error": "NullReferenceException: song.notes missing or not a list"}

    stats = {"sections": len(notes), "notes": 0, "p1": 0, "p2": 0,
             "undef": 0, "hold_crash": 0, "silent": 0, "event_notes": 0}

    for i, sec in enumerate(notes):
        if not isinstance(sec, dict):
            return {"ok": False, "where": "$.song.notes[%d]" % i, "kind": "bad section",
                    "error": "JsonSerializationException: section is " + type(sec).__name__}
        sn = sec.get("sectionNotes")
        if not isinstance(sn, list):
            return {"ok": False, "where": "$.song.notes[%d].sectionNotes" % i,
                    "kind": "bad section",
                    "error": "NullReferenceException: sectionNotes missing or not a list"}
        must_hit = sec.get("mustHitSection", False)
        if isinstance(must_hit, str):
            must_hit = must_hit.strip().lower() == "true"
        for j, note in enumerate(sn):
            if not isinstance(note, list):
                return {"ok": False, "where": "$.song.notes[%d].sectionNotes[%d]" % (i, j),
                        "kind": "bad note",
                        "error": "JsonSerializationException: note is "
                                 + type(note).__name__ + " (expected array)"}
            if len(note) < 3:
                return {"ok": False, "where": "$.song.notes[%d].sectionNotes[%d]" % (i, j),
                        "kind": "short note",
                        "error": "ArgumentOutOfRangeException: note has %d element(s); "
                                 "FNFSection reads n[0], n[1], n[2]" % len(note)}
            vals = []
            # C# reads only slots 0-2. Slot 3+ is the annotation string and is not converted.
            for k, elem in enumerate(note[:3]):
                if k == 2 and is_event_name(elem):
                    vals.append(None)
                    continue
                try:
                    vals.append(to_decimal(elem))
                except ValueError as e:
                    return {"ok": False,
                            "where": "$.song.notes[%d].sectionNotes[%d][%d]" % (i, j, k),
                            "error": str(e),
                            "kind": classify_bad_note(note, k, elem)}
            stats["notes"] += 1
            if len(note) > 3 and note[3] in ("Shoot Note", "gf note"):
                stats["event_notes"] += 1   # Doido marker notes: not player notes
                continue
            if vals[2] is None:
                # Psych event note: not a playable note, the bot never presses for it
                stats["event_notes"] += 1
                continue
            t = int(vals[1])
            length = vals[2]
            included = (must_hit and t < 4) or ((not must_hit) and t >= 4)
            if not included:
                continue
            if 0 <= t <= 3:
                stats["p1"] += 1
            elif 4 <= t <= 7:
                stats["p2"] += 1
            else:
                stats["undef"] += 1
                if t == -1:
                    stats["event_notes"] += 1
            if length > 0:
                idx = cs_remainder(t, 4)
                if idx < 0 or idx > 3:
                    stats["hold_crash"] += 1
            if t < 0 or t > 7:
                stats["silent"] += 1
    return {"ok": True, "stats": stats}


def verdict(res):
    if not res["ok"]:
        return "UNSUPPORTED"
    s = res["stats"]
    if s["hold_crash"]:
        return "UNSUPPORTED"
    if s["silent"]:
        return "PARTIAL"
    return "SUPPORTED"


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "testings")
    files = []
    for dirpath, _dirnames, names in os.walk(root):
        for n in names:
            if n.lower().endswith(".json"):
                files.append(os.path.join(dirpath, n))
    files.sort()

    counts = {"SUPPORTED": 0, "PARTIAL": 0, "UNSUPPORTED": 0}
    for path in files:
        rel = os.path.relpath(path, root).replace("\\", "/")
        res = check_chart(path)
        v = verdict(res)
        counts[v] += 1
        print("[" + v + "] " + rel)
        if not res["ok"]:
            if res.get("kind") == "not a song chart":
                print("    note  : not a song chart (no song.notes object)")
            print("    error : " + res["error"])
            print("    where : " + res.get("where", ""))
            if res.get("kind"):
                print("    kind  : " + res["kind"])
        else:
            s = res["stats"]
            print("    sections=%d notes=%d  bot hits: P1=%d P2=%d"
                  % (s["sections"], s["notes"], s["p1"], s["p2"]))
            if s["hold_crash"]:
                print("    error : IndexOutOfRangeException at play time - "
                      "note type < 0 with a hold length (holdTimes[negative index])")
            if s["silent"]:
                print("    warn  : %d note(s) with unrecognized type - bot counts them "
                      "as hit but presses no key" % s["silent"])
        print()

    print("=" * 60)
    print("charts checked: %d   supported: %d   partial: %d   unsupported: %d"
          % (len(files), counts["SUPPORTED"], counts["PARTIAL"], counts["UNSUPPORTED"]))


if __name__ == "__main__":
    main()
