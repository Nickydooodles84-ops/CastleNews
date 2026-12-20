# PIE: how dark the courtyard is with the torch Out, for several outdoor light settings applied to the running game only.
# Each variant 'moonLux/skyLight' sets the Moonlight directional light (lux) and every SkyLightComponent's intensity (UDS's two).
# Photos <prefix>_<i>_<view>_<n>.png (3 per view, to dodge lightning); average them with Tools/Build/mean.ps1.
# ARGS: prefix variant... (default: od base 0.1/0.3 0.05/0.1 0.02/0.03)
import pt, importlib; importlib.reload(pt)
PRE = ARGS[0] if ARGS else 'od'; VAR = ARGS[1:] or ['base', '0.1/0.3', '0.05/0.1', '0.02/0.03']
VIEWS = (('n', (0, -400, 90, 100)), ('e', (-700, 200, 0, 100)))
def scenario(T):
    yield 1.5
    h = T.hero(); w = T.world(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    pt.setp(T.comp(h, G + '/Player/BPC_HeroHealth'), 'Invincible', True)
    if g(tc, 'TorchState').value != 3: tc.call_method('ToggleSnuff')
    moon = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight) if a.get_actor_label() == 'Moonlight' for c in a.get_components_by_class(unreal.DirectionalLightComponent)]
    sky = [c for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.SkyLightComponent)]
    m0 = [c.intensity for c in moon]; s0 = [c.intensity for c in sky]
    T.log('moon %s, sky lights %s' % (m0, ['%s.%s %.2f' % (c.get_owner().get_name()[:20], c.get_name(), c.intensity) for c in sky]))
    for i, v in enumerate(VAR):
        if v == 'base': ml, sl = None, None
        else: ml, sl = (float(x) for x in v.split('/'))
        for c, b in zip(moon, m0): c.set_intensity(b if ml is None else ml)
        for c, b in zip(sky, s0): c.set_intensity(b if sl is None else sl)
        yield 2.0
        T.log('variant %d %s: moon %s sky %s' % (i, v, [round(c.intensity, 3) for c in moon], [round(c.intensity, 3) for c in sky]))
        for vn, (x, y, yaw, z) in VIEWS:
            T.tp(x, y, yaw, z); yield 1.5
            for n in range(3): T.shot('%s_%d_%s_%d' % (PRE, i, vn, n)); yield 0.8
    T.log('sky after (does UDS overwrite?): %s' % [round(c.intensity, 3) for c in sky])
pt.start(scenario)
