# PIE test for g28_torch3. Logs per torch state: light lumens / radius / flame scale, the state broadcast (LastState follows TorchState),
# ABP_Hero layer alphas and weights, a zombie's sight range and lose-target time; then the lightning boost while Snuffed (forced flash and
# waiting for a real one) and heavy rain: Raised in the courtyard (should drop) and indoors (should stay). Start PIE, run, read with wait.sh.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield 1.5
    h = T.hero(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    lt = [c for c in h.get_components_by_class(unreal.PointLightComponent) if c.get_name() == 'TorchLight'][0]
    fl = [c for c in h.get_components_by_class(unreal.NiagaraComponent) if c.get_name() == 'TorchFlame'][0]
    ai = h.get_editor_property('mesh').get_anim_instance()
    zs = T.all(G + '/AI/BP_Zombie_Shambler')
    for z in zs: z.call_method('SetDormant', (True,))
    ctrl = zs[0].get_controller()
    def fresh():   # full fuel, lit, Default (the torch burns out in a minute)
        pt.setp(tc, 'Fuel', 1.0)
        if g(tc, 'TorchState').value == 3: tc.call_method('ToggleSnuff')
        if g(tc, 'TorchState').value == 2: tc.call_method('ToggleLowered')
    def st(tag):
        T.log('%-24s state %-8s last %-8s light %6.1f lm %4d cm flame %.2f | ABP raiseA %.2f snuffA %.2f w %.2f/%.2f | zombie sight %4d cm lose %.1f s' % (
            tag, str(g(tc, 'TorchState')).split('.')[-1][:8], str(g(tc, 'LastState')).split('.')[-1][:8], lt.intensity, lt.attenuation_radius, fl.relative_scale3d.z,
            g(ai, 'RaiseAlpha'), g(ai, 'SnuffAlpha'), g(ai, 'RaiseWeight'), g(ai, 'SnuffWeight'), ctrl.call_method('SightRange'), ctrl.call_method('LoseSeconds')))
    T.log('weather hooked %s' % g(tc, 'HaveWeather'))
    T.tp(0, -1300, 90, 900); fresh(); yield 1.0              # throne room, indoors
    st('Default')
    tc.call_method('StartRaise'); yield .1; st('Raised +0.1 s'); yield .4; st('Raised +0.5 s')
    tc.call_method('StopRaise'); yield .6; st('Default again')
    tc.call_method('ToggleLowered'); yield .1; st('Snuffed +0.1 s'); yield .6; st('Snuffed +0.7 s')
    # lightning while Snuffed: forced, then sampled
    tc.call_method('OnLightningFlash'); yield .1; st('forced flash +0.1 s'); yield .5; st('forced flash +0.6 s'); yield 1.0; st('forced flash +1.6 s')
    seen = 0; peak = lt.intensity; f0 = g(tc, 'FlashUntil')
    for i in range(150):   # up to 15 s for a real UDW flash
        yield .1; peak = max(peak, lt.intensity)
        if g(tc, 'FlashUntil') != f0: seen += 1; f0 = g(tc, 'FlashUntil')
    T.log('real lightning flashes caught in 15 s: %d, peak torch light %.1f lm' % (seen, peak))
    tc.call_method('ToggleLowered'); yield .6; st('back to Default')
    # Snuffed outdoors (open-sky glow), then rain: Raised outdoors in the courtyard, then indoors
    fresh(); T.tp(450, -250, 90, 100); yield .6; tc.call_method('ToggleLowered'); yield 1.0; st('courtyard Snuffed')
    tc.call_method('ToggleLowered'); yield .8
    tc.call_method('StartRaise'); yield .05; st('courtyard raise +0.05')
    yield .6; st('courtyard raise +0.65'); T.log('rain %.1f exposure %.2f outdoors %s' % (g(tc, 'RainNow'), g(tc, 'RainExposure'), g(tc, 'Outdoors')))
    tc.call_method('StopRaise'); yield .3
    T.tp(0, -1300, 90, 900); fresh(); yield 1.0
    tc.call_method('StartRaise'); yield .6; st('indoors raise +0.6'); T.log('rain %.1f exposure %.2f' % (g(tc, 'RainNow'), g(tc, 'RainExposure')))
    tc.call_method('StopRaise'); yield .4
    T.held.clear()
pt.start(scenario)
