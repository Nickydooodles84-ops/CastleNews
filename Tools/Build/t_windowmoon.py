# PIE: WindowMoon_Chapel follows the storm - samples its Moon spot intensity for ARGS[0] s (default 20) and logs each lightning spike
# (FlashUntil changes = UDW Lightning Flash Started reached it), peak intensity and base. Parks the hero in the chapel for a photo
# (ARGS[1] = photo prefix, optional). Zombies dormant, hero invincible.
import pt, importlib; importlib.reload(pt)
G = '/Game/CastleNews'; DUR = float(ARGS[0]) if ARGS else 20.0; SHOT = ARGS[1] if len(ARGS) > 1 else None
def scenario(T):
    yield 1.0
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    pt.setp(T.comp(T.hero(), G + '/Player/BPC_HeroHealth'), 'Invincible', True)
    m = T.all(G + '/Env/BP_WindowMoon')
    if not m: T.log('NO WindowMoon in PIE'); return
    m = m[0]; sp = [c for c in m.get_components_by_class(unreal.SpotLightComponent) if c.get_name() == 'Moon'][0]
    T.log('base %.0f cd, weather %s' % (sp.intensity, m.get_editor_property('Weather')))
    T.tp(1300, -60, 25)
    t = 0.0; fu = m.get_editor_property('FlashUntil'); flashes = []; peak = 0.0; base = sp.intensity
    while t < DUR:
        yield 0.05; t += 0.05
        i = sp.intensity; peak = max(peak, i)
        f = m.get_editor_property('FlashUntil')
        if f != fu: flashes.append((round(t, 1), round(i))); fu = f
        if SHOT and len(flashes) == 1 and i > base * 2.5 and not getattr(T, '_shot', False): T.shot(SHOT + '_flash'); T._shot = True
    T.log('%d flashes in %.0f s at %s; peak %.0f cd (base %.0f)' % (len(flashes), DUR, flashes, peak, base))
    if SHOT: T.shot(SHOT + '_calm')
pt.start(scenario)
