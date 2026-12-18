# PIE: counts Ultra Dynamic Weather lightning flashes (the torch controller's FlashUntil, set by Lightning Flash Started, and changes of CurrentLightningLocation) for ARGS[0] seconds (default 60); ARGS[1] = frequency to try in this PIE session only. Zombies dormant.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'; DUR = float(ARGS[0]) if ARGS else 60.0
def scenario(T):
    yield 1.0
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    pt.setp(T.comp(T.hero(), G + '/Player/BPC_HeroHealth'), 'Invincible', True)
    w = T.all('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather')[0]; g = lambda p: w.get_editor_property(p)
    if len(ARGS) > 1: w.set_editor_property('LightningFlashFrequency', float(ARGS[1]))
    T.log('frequency %.0f, thunder/lightning %.2f, spawn period now %.1f s' % (g('LightningFlashFrequency'), g('ThunderAndLightning'), g('LightningFlashSpawnPeriod')))
    tc = T.comp(T.hero(), G + '/Player/Torch/BPC_TorchController')
    t = 0.0; fu = tc.get_editor_property('FlashUntil'); loc = g('CurrentLightningLocation'); a = []; b = []; te = g('LightningFlashTimeElapsed'); c = []; per = set()
    while t < DUR:
        yield 0.05; t += 0.05
        f = tc.get_editor_property('FlashUntil'); l = g('CurrentLightningLocation')
        if f != fu: a.append(round(t, 1)); fu = f
        if (l - loc).length() > 1: b.append(round(t, 1)); loc = l
        e = g('LightningFlashTimeElapsed')
        if e < te - 0.05: c.append(round(t, 1))
        te = e; per.add(round(g('LightningFlashSpawnPeriod'), 1))
    T.log('weather flash timer restarts: %d (%.1f a minute) at %s; spawn periods seen %s' % (len(c), len(c) * 60 / DUR, c, sorted(per)[:12]))
    T.log('torch hook: %d flashes in %.0f s (%.1f a minute) at %s' % (len(a), DUR, len(a) * 60 / DUR, a))
pt.start(scenario)
