# PIE: close-ups of the fires (g42_firevoxel): each actor whose Niagara 'Fire' (or NiagaraActor) uses NS_FireVoxel, front and side.
# Photos <prefix>_<label>_<view>. ARGS: [prefix] [labels...] (default fl, all).
import pt, importlib; importlib.reload(pt)
PRE = ARGS[0] if ARGS else 'fl'; WANT = ARGS[1:]; V = unreal.Vector; ML = unreal.MathLibrary
def scenario(T):
    yield 1.5
    w = T.world()
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    fires = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        for c in a.get_components_by_class(unreal.NiagaraComponent):
            s = c.get_asset()
            if s and s.get_name() == 'NS_FireVoxel' and 'Throwable' not in a.get_class().get_name() and (not WANT or a.get_actor_label() in WANT):
                fires.append((a, c))
    gs = unreal.get_default_object(unreal.GameplayStatics); tr = unreal.Transform()
    cam = gs.call_method('BeginDeferredActorSpawnFromClass', (w, unreal.CameraActor.static_class(), tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None)); gs.call_method('FinishSpawningActor', (cam, tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio', False); cam.camera_component.set_editor_property('field_of_view', 50.0)
    for a, fc in fires:
        c = fc.get_world_location() + V(0, 0, 25); f = a.get_actor_forward_vector(); r = a.get_actor_right_vector()
        T.log('%s %s fire at %s scale %s' % (a.get_actor_label(), a.get_class().get_name(), [round(x) for x in c.to_tuple()], [round(x, 2) for x in fc.get_world_scale().to_tuple()]))
        T.tp(c.x + f.x * 350, c.y + f.y * 350, 0, c.z - 60); yield 0.5
        for vn, off in (('front', f * 230 + V(0, 0, 40)), ('side', r * 230 + f * 60 + V(0, 0, 30))):
            p = c + off; cam.set_actor_location_and_rotation(p, ML.find_look_at_rotation(p, c), False, True); T.pc().set_view_target_with_blend(cam, 0.0)
            yield 0.5; T.shot('%s_%s_%s' % (PRE, a.get_actor_label(), vn)); yield 0.6
    cam.destroy_actor()
pt.start(scenario)
