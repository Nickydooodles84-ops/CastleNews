# PIE: foot sliding of wandering zombies. For every zombie walking at >= 85% of its MaxWalkSpeed, samples both foot bones in world space each
# frame; while a foot is planted (within 1.5 cm of its lowest height above the capsule base) it should stand still. Reports, per clip set, the
# planted foot's speed along the walking direction: + = foot skates forward (moving too fast for the clip), - = it slips backwards (too slow).
# Zombies are woken and their meshes tick every frame for the test. ARGS: [seconds] (default 40)
import pt, importlib, math; importlib.reload(pt)
DUR = float(ARGS[0]) if ARGS else 40.0; ZP = G + '/AI/BP_Zombie_Shambler'; FEET = ('CC_Base_L_Foot', 'CC_Base_R_Foot')
def scenario(T):
    yield 2.0; h = T.hero(); zs = T.all(ZP)
    pt.setp(T.comp(h, G + '/Player/BPC_HeroHealth'), 'Invincible', True); pt.setp(h, 'InSafeZone', True)
    T.tp(0, -1600, 90)
    for z in zs:
        z.call_method('SetDormant', (False,)); m = z.mesh
        m.set_editor_property('visibility_based_anim_tick_option', unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        m.set_editor_property('enable_update_rate_optimizations', False)
    T.log('zombies %d, walk speeds by variant %s' % (len(zs), sorted({(z.get_editor_property('ZombieVariant'), round(z.get_editor_property('WalkSpeed'))) for z in zs})))
    yield 1.0
    low = {}; prev = {}; out = {0: [], 1: []}; rates = {0: [], 1: []}; t0 = unreal.GameplayStatics.get_time_seconds(T.world())
    while unreal.GameplayStatics.get_time_seconds(T.world()) - t0 < DUR:
        yield 0.0
        for z in zs:
            v = z.get_velocity(); s = math.hypot(v.x, v.y); mx = z.character_movement.get_editor_property('max_walk_speed')
            m = z.mesh; base = z.get_actor_location().z; tm = unreal.GameplayStatics.get_time_seconds(z)
            for f in FEET:
                p = m.get_socket_location(f); k = (z.get_name(), f); hz = p.z - base
                low[k] = min(low.get(k, 1e9), hz); q = prev.get(k); prev[k] = (p, tm)
                if not q or tm - q[1] <= 0 or s < 3 or s < 0.85 * mx or mx > 60: continue
                if hz > low[k] + 1.5 or (q[0].z - base) > low[k] + 1.5: continue
                d = (p - q[0]) * (1.0 / (tm - q[1])); along = (d.x * v.x + d.y * v.y) / s
                vr = z.get_editor_property('ZombieVariant'); out[vr].append(along); rates[vr].append(m.get_editor_property('global_anim_rate_scale'))
    for vr in (0, 1):
        a = sorted(out[vr])
        if not a: T.log('variant %d: no planted samples' % vr); continue
        q = lambda f: a[min(len(a) - 1, int(len(a) * f))]
        T.log('variant %d (Walk%d): %d planted samples, foot speed along walk median %+.1f cm/s (20%% %+.1f, 80%% %+.1f), anim rate %.2f-%.2f'
              % (vr, vr + 1, len(a), q(0.5), q(0.2), q(0.8), min(rates[vr]), max(rates[vr])))
pt.start(scenario)
