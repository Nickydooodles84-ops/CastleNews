# Query: every WAV under E:/BLEM/CastleNews/AUDIO (skips __MACOSX): format, length, peak, and the sounds found between silences.
# ARGS: [threshold dB below peak] [gap s]  (default -40 0.35)
import os, sys, importlib
sys.path.insert(0, 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build'); import wavlib; importlib.reload(wavlib)
TH = float(ARGS[0]) if ARGS else -40.0; GAP = float(ARGS[1]) if len(ARGS) > 1 else 0.35
R = 'E:/BLEM/CastleNews/AUDIO'
for d, _, fs in sorted(os.walk(R)):
    if '__MACOSX' in d: continue
    for f in sorted(fs):
        if not f.lower().endswith('.wav'): continue
        p = d.replace('\\', '/') + '/' + f; w = wavlib.read(p); dur = w['frames'] / w['rate']; e = wavlib.env(w)
        sg = wavlib.segments(w, TH, GAP)
        log('%s | %dch %dHz %dbit | %.1fs | peak %.1f dB | %d sounds: %s' % (p[len(R)+1:], w['ch'], w['rate'], w['bits'], dur, max(e), len(sg),
            ' '.join('%.1f-%.1f' % s for s in sg[:14]) + (' ...' if len(sg) > 14 else '')))
