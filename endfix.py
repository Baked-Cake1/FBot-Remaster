import os, shutil, subprocess, sys
BOT = 'FBot-Remaster/FNFBot20/Bot/Bot.cs'
CSPROJ = 'FBot-Remaster/FNFBot20/FNFBot20.csproj'
BK = '_endfix_backup/Bot.cs'
LOG = 'endfix_build_Release.log'

raw = open(BOT, encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
t = raw.replace('\r\n', '\n')
if 'LatestLaneReleaseMs' in t:
    print('ALREADY PATCHED - nothing changed'); sys.exit(1)

old1 = """                if (token.IsCancellationRequested) return;   // cancelled: a newer play thread owns Playing now
                Form1.console.Text = "";
                Playing = false;
"""
new1 = """                if (token.IsCancellationRequested) return;   // cancelled: a newer play thread owns Playing now

                // The last notes are pressed, but the song is not over until their holds end.
                // Keep releasing lanes on time, instead of letting the finally block drop them at once.
                double remainMs = LatestLaneReleaseMs() - ChartNowMs();
                Stopwatch tailGuard = Stopwatch.StartNew();
                while (!token.IsCancellationRequested && Playing && AnyLaneDown()
                       && tailGuard.Elapsed.TotalMilliseconds < remainMs + 1000)
                {
                    ReleaseDueLanes(ChartNowMs());
                    Thread.Sleep(2);
                }
                if (token.IsCancellationRequested) return;
                Form1.console.Text = "";
                Playing = false;
"""
old2 = "        private void ReleaseAllLanes()\n"
new2 = """        private bool AnyLaneDown()
        {
            for (int l = 0; l < 4; l++)
                if (laneDown[l]) return true;
            return false;
        }

        // Latest moment a held lane is due to be released (or now, if none is held).
        private double LatestLaneReleaseMs()
        {
            double latest = ChartNowMs();
            for (int l = 0; l < 4; l++)
                if (laneDown[l] && laneReleaseAt[l] > latest) latest = laneReleaseAt[l];
            return latest;
        }

        private void ReleaseAllLanes()
"""
for old in (old1, old2):
    if t.count(old) != 1:
        print('ANCHOR NOT FOUND EXACTLY ONCE - nothing changed; count=%d' % t.count(old)); sys.exit(2)

os.makedirs('_endfix_backup', exist_ok=True)
shutil.copy2(BOT, BK)
print('backup written to', BK)

t = t.replace(old1, new1).replace(old2, new2)
out = t.replace('\n', '\r\n') if crlf else t
open(BOT, 'w', encoding='utf-8', newline='').write(out)
print('patched', BOT, 'crlf=%s' % crlf)

running = 'FNFBot20.exe' in subprocess.run(['tasklist'], capture_output=True, text=True).stdout
print('FNFBot20 running:', running)
args = ['dotnet', 'build', CSPROJ, '-c', 'Release', '--nologo']
if running:
    args.append('-p:OutDir=_endfix_out/')
p = subprocess.run(args, capture_output=True, text=True)
log = p.stdout + p.stderr
open(LOG, 'w', encoding='utf-8').write(log)
import re
w = re.findall(r'(\d+) Warning\(s\)', log)
e = re.findall(r'(\d+) Error\(s\)', log)
print('build exit=%d | warnings=%s | errors=%s | log=%s' % (p.returncode, w[-1] if w else '?', e[-1] if e else '?', LOG))
for l in log.splitlines():
    if ' error ' in l or ' warning ' in l:
        print(l[:300])
