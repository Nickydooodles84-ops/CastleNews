# PIE: close-ups of placed wall sconces (g40_sconcetorch), from the front-side and from the side. ARGS: [prefix] [labels...] (default sl, first 2).
import pt, importlib; importlib.reload(pt)
PRE = ARGS[0] if ARGS else 'sl'; WANT = ARGS[1:]; V = unreal.Vector; ML = unreal.MathLibrary
def scenario(T):
    yield 1.5
    w = T.world(); h = T.hero()
    for z in T.all(G + '/AI/BP_Zombie_Shambler'): z.call_method('SetDormant', (True,))
    sc = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if 'Sconce' in a.get_class().get_name()]
    sc = [a for a in sc if not WANT or a.get_actor_label() in WANT][:2] if WANT else sc[:2]
    gs = unreal.get_default_object(unreal.GameplayStatics); tr = unreal.Transform()
    cam = gs.call_method('BeginDeferredActorSpawnFromClass', (w, unreal.CameraActor.static_class(), tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None)); gs.call_method('FinishSpawningActor', (cam, tr))
    cam.camera_component.set_editor_property('constrain_aspect_ratio', False); cam.camera_component.set_editor_property('field_of_view', 45.0)
    for i, a in enumerate(sc):
        st = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Stick'][0]
        c = st.get_world_location(); f = a.get_actor_forward_vector(); r = a.get_actor_right_vector()
        T.log('%s %s stick %s at %s' % (a.get_actor_label(), a.get_class().get_name(), st.static_mesh.get_name(), [round(x) for x in c.to_tuple()]))
        T.tp(c.x + f.x * 400, c.y + f.y * 400, 0, c.z - 100); yield 0.3
        for vn, off in (('front', f * 110 + r * 50 + V(0, 0, 5)), ('side', r * 110 + f * 15 + V(0, 0, 0))):
            p = c + off; cam.set_actor_location_and_rotation(p, ML.find_look_at_rotation(p, c), False, True); T.pc().set_view_target_with_blend(cam, 0.0)
            yield 0.4; T.shot('%s_%d_%s' % (PRE, i, vn)); yield 0.6
    T.pc().set_view_target_with_blend(h, 0.0); cam.destroy_actor()
pt.start(scenario)
