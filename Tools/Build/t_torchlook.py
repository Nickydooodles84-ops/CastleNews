# PIE look test for the Snuffed tuning. Steps advance when Saved/torchstep.txt holds the next number (so screenshots line up):
# 1 cellar Default, 2 cellar Snuffed, 3 courtyard Default, 4 courtyard Snuffed, 5 end. Full fuel, zombies dormant.
# Optional ARGS: intensity-mult radius-mult flame-scale to try other Snuffed values live (nothing is saved).
import pt, importlib, os; importlib.reload(pt)
G = '/Game/CastleNews'; STEP = 'D:/UnrealProjects/CastleNews/CastleNews/Saved/torchstep.txt'
TRY = [float(a) for a in ARGS[:3]]
SPOTS = {1: ('cellar', -200, 1700, 90, -200, 0), 2: ('cellar', -200, 1700, 90, -200, 2), 3: ('courtyard', 450, -250, 90, 100, 0), 4: ('courtyard', 450, -250, 90, 100, 2)}
def scenario(T):
    open(STEP, 'w').write('0'); yield 1.0
    h = T.hero(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    lt = [c for c in h.get_components_by_class(unreal.PointLightComponent) if c.get_name() == 'TorchLight'][0]
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    if TRY:
        for k, v in zip(('LoweredIntensityMultiplier', 'LoweredRadiusMultiplier', 'LoweredFlameScale'), TRY): pt.setp(tc, k, v)
    for n in (1, 2, 3, 4):
        while open(STEP).read().strip() != str(n): yield .2
        name, x, y, yaw, z, s = SPOTS[n]
        pt.setp(tc, 'Fuel', 1.0)
        T.tp(x, y, yaw, z)
        if g(tc, 'TorchState').value == 3: tc.call_method('ToggleSnuff')
        tc.call_method('ToggleLowered') if s == 2 and g(tc, 'TorchState').value != 2 else None; tc.call_method('ToggleLowered') if s == 0 and g(tc, 'TorchState').value == 2 else None; yield 1.5
        T.log('READY %d %s state %s light %.1f lm %d cm outdoors %s' % (n, name, g(tc, 'TorchState'), lt.intensity, lt.attenuation_radius, g(tc, 'Outdoors')))
    while open(STEP).read().strip() != '5': yield .2
pt.start(scenario)
