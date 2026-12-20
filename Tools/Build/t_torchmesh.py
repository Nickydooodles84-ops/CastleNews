# PIE: close-ups of the torch in the hero's hand (g39_torchmesh), lit, raised and out, from the side and from behind.
# Photos <prefix>_<state>_<view>. ARGS: [prefix] (default tm).
import pt, importlib; importlib.reload(pt)
PRE = ARGS[0] if ARGS else 'tm'; V = unreal.Vector; ML = unreal.MathLibrary
def scenario(T):
    yield 1.5
    h = T.hero(); w = T.world(); g = lambda o, p: o.get_editor_property(p)
    tc = T.comp(h, G + '/Player/Torch/BPC_TorchController')
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    tm = [c for c in h.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Torch'][0]
    fl = [c for c in h.get_components_by_class(unreal.NiagaraComponent) if c.get_name() == 'TorchFlame'][0]
    T.log('torch mesh %s, flame at %s, head top at %s' % (tm.static_mesh.get_name(), [round(x) for x in fl.get_world_location().to_tuple()], [round(x) for x in tm.get_socket_location('').to_tuple()]))
    T.tp(-1500, 0, 0, 100); pt.setp(tc, 'Fuel', 1.0); tc.call_method('RelightAtFire', (0.0,)); yield 1.5
    gs = unreal.get_default_object(unreal.GameplayStatics); tr = unreal.Transform()
    cam = gs.call_method('BeginDeferredActorSpawnFromClass', (w, unreal.CameraActor.static_class(), tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None)); gs.call_method('FinishSpawningActor', (cam, tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio', False); cam.camera_component.set_editor_property('field_of_view', 50.0)
    def shots(state):
        c = tm.get_world_location() + tm.get_up_vector() * 10
        for vn, off in (('side', h.get_actor_right_vector() * 110 + V(0, 0, 10)), ('front', h.get_actor_forward_vector() * 120 + h.get_actor_right_vector() * 30 + V(0, 0, 20))):
            p = c + off; cam.set_actor_location_and_rotation(p, ML.find_look_at_rotation(p, c), False, True); T.pc().set_view_target_with_blend(cam, 0.0)
            yield 0.3; T.shot('%s_%s_%s' % (PRE, state, vn)); yield 0.6
    yield from shots('lit')
    tc.call_method('StartRaise'); yield 1.0; yield from shots('raised'); tc.call_method('StopRaise'); yield 0.8
    tc.call_method('ToggleSnuff'); yield 2.0; yield from shots('out')
    T.pc().set_view_target_with_blend(h, 0.0); yield 0.3; T.shot(PRE + '_out_game'); yield 0.5
    tc.call_method('RelightAtFire', (0.0,)); yield 1.5; T.shot(PRE + '_lit_game'); yield 0.5
    cam.destroy_actor()
pt.start(scenario)
