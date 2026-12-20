# PIE: what still lights the hero with the torch Out (hold F). At a courtyard spot and a kitchen spot: Default vs Out, photos
# <prefix>_<spot>_lit / _out, the torch light and flame as they run, and every light within 600 cm of the hero that is on.
# ARGS: [prefix] (default to).
import pt, importlib; importlib.reload(pt)
PRE = ARGS[0] if ARGS else 'to'
def scenario(T):
    yield 1.5
    h = T.hero(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    lt = [c for c in h.get_components_by_class(unreal.PointLightComponent) if c.get_name() == 'TorchLight'][0]
    fl = [c for c in h.get_components_by_class(unreal.NiagaraComponent) if c.get_name() == 'TorchFlame'][0]
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    pt.setp(T.comp(h, G + '/Player/BPC_HeroHealth'), 'Invincible', True)
    tm = [c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Torch']
    if tm:
        for i, m in enumerate(tm[0].get_materials()): T.log('torch mesh material %d %s' % (i, m.get_path_name() if m else None))
    def near(tag):
        hl = h.get_actor_location(); out = []
        for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(), unreal.Actor):
            for c in a.get_components_by_class(unreal.LightComponent):
                if not c.is_visible() or c.intensity <= 0: continue
                d = (c.get_world_location() - hl).length()
                if isinstance(c, unreal.DirectionalLight) or c.get_class().get_name() == 'DirectionalLightComponent' or c.get_class().get_name() == 'SkyLightComponent' or d < 600:
                    out.append('%s.%s %.2f %s d=%d' % (a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name(), c.get_name(), c.intensity, c.get_class().get_name()[:12], d))
        T.log('%s lights on: %s' % (tag, '; '.join(out)))
    for spot, (x, y, yaw, z) in (('yard', (450, -250, 90, 100)), ('kitchen', (-1500, 0, 0, 100))):
        pt.setp(tc, 'Fuel', 1.0)
        if g(tc, 'TorchState').value == 3: tc.call_method('ToggleSnuff')
        if g(tc, 'TorchState').value == 2: tc.call_method('ToggleLowered')
        T.tp(x, y, yaw, z); yield 2.0
        T.log('%s Default: light %.1f lm visible %s, flame scale %s visible %s' % (spot, lt.intensity, lt.is_visible(), fl.relative_scale3d, fl.is_visible()))
        T.shot('%s_%s_lit' % (PRE, spot)); yield 1.0
        tc.call_method('ToggleSnuff'); yield 2.5
        T.log('%s Out: state %s light %.2f lm visible %s, flame scale %s visible %s active %s' % (spot, g(tc, 'TorchState'), lt.intensity, lt.is_visible(), fl.relative_scale3d, fl.is_visible(), fl.is_active()))
        near(spot + ' Out')
        T.shot('%s_%s_out' % (PRE, spot)); yield 1.0
    # head glow per state, and the relight rules (g37_torchout)
    def glow():
        try: return tm[0].get_materials()[1].get_scalar_parameter_value('Glow')
        except Exception as e: return 'n/a (%s)' % str(e)[:60]
    S = lambda: str(g(tc, 'TorchState')).split('.')[-1].split(':')[0]
    pt.setp(tc, 'Fuel', 1.0); tc.call_method('RelightAtFire', (0.0,)); yield 1.5
    T.log('lit at fire: state %s glow %s, head material %s' % (S(), glow(), tm[0].get_materials()[1].get_class().get_name()))
    tc.call_method('StartRaise'); yield 1.0; T.log('raised: glow %s' % glow()); tc.call_method('StopRaise'); yield 1.0
    tc.call_method('ToggleLowered'); yield 1.5; T.log('snuffed: glow %s' % glow()); tc.call_method('ToggleLowered'); yield 1.0
    tc.call_method('ToggleSnuff'); yield 2.0; T.log('hold F (put out): state %s glow %s OutByHide %s' % (S(), glow(), g(tc, 'OutByHide')))
    tc.call_method('ToggleSnuff'); yield 0.5; T.log('hold F again (should stay out): state %s' % S())
    tc.call_method('RelightAtFire', (0.0,)); yield 1.0; T.log('E at a fire: state %s glow %s' % (S(), glow()))
    pt.setp(h, 'IsHidden', True); tc.call_method('ToggleSnuff'); yield 0.5; T.log('hiding puts it out: state %s OutByHide %s' % (S(), g(tc, 'OutByHide')))
    pt.setp(h, 'IsHidden', False); tc.call_method('ToggleSnuff'); yield 1.0; T.log('leaving the hide relights: state %s glow %s' % (S(), glow()))
    pt.setp(tc, 'Fuel', 0.0); yield 2.0; T.log('burnt out: state %s glow %s' % (S(), glow()))
    tc.call_method('ToggleSnuff'); yield 0.5; T.log('hold F when burnt out: state %s' % S())
pt.start(scenario)
