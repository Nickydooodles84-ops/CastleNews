# Query: loudness over time (peak dBFS per window) of WAVs under E:/BLEM/CastleNews/AUDIO whose path contains a word. ARGS: window s, words...
import os, sys, importlib
sys.path.insert(0, 'D:/UnrealProjects/CastleNews/CastleNews/Tools/Build'); import wavlib; importlib.reload(wavlib)
WIN = float(ARGS[0]); R = 'E:/BLEM/CastleNews/AUDIO'
for d, _, fs in sorted(os.walk(R)):
    if '__MACOSX' in d: continue
    for f in sorted(fs):
        p = d.replace('\\', '/') + '/' + f
        if not f.lower().endswith('.wav') or not any(w.lower() in p.lower() for w in ARGS[1:]): continue
        e = wavlib.env(wavlib.read(p), WIN)
        log('%s (%.2fs/col): %s' % (f, WIN, ' '.join('%d' % max(-99, v) for v in e)))
