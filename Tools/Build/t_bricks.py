# PIE photos of the brick kit (update 18 Dec d): for each named actor, from both faces (walls) or from the yard side (towers), one unlit
# shot (texture orientation / stretch) and one lit by a strong point light above-left of the camera (raised vs dented stones).
# Saved/Screenshots/WindowsEditor/br_<actor>_<side>_<unlit|lit>.png  ARGS: [actor labels]
import pt, importlib, math; importlib.reload(pt)
V = unreal.Vector; R = unreal.Rotator
NAMES = ARGS or ['SM_Wall_4m_000', 'Throne_Door_Gallery', 'Throne_Lancet_E_0', 'Stair_Tower_Spiral']
def spawn(T, cls, loc, rot):
    gs = unreal.get_default_object(unreal.GameplayStatics); tr = unreal.Transform(location=loc, rotation=rot)
    a = gs.call_method('BeginDeferredActorSpawnFromClass', (T.world(), cls.static_class(), tr, unreal.SpawnActorCollisionHandlingMethod.ALWAYS_SPAWN, None))
    gs.call_method('FinishSpawningActor', (a, tr)); a.set_actor_location_and_rotation(loc, rot, False, True); return a
def look(f, t): return unreal.MathLibrary.find_look_at_rotation(f, t)
def scenario(T):
    yield 2.0; h = T.hero(); h.set_actor_hidden_in_game(True)
    by = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(), unreal.StaticMeshActor)}
    cam = spawn(T, unreal.CameraActor, V(0, 0, 300), R()); cam.camera_component.set_editor_property('constrain_aspect_ratio', False)
    cam.camera_component.set_editor_property('field_of_view', 60.0)
    lt = spawn(T, unreal.PointLight, V(0, 0, 300), R()); lc = lt.point_light_component
    lc.set_editor_property('intensity_units', unreal.LightUnits.LUMENS); lc.set_intensity(20000.0); lc.set_attenuation_radius(2500.0); lc.set_cast_shadows(True)
    T.pc().set_view_target_with_blend(cam, 0.0)
    for n in NAMES:
        a = by.get(n)
        if not a: T.log('%s: not found' % n); continue
        o, e = a.get_actor_bounds(False); m = a.static_mesh_component.static_mesh.get_name()
        if 'Tower' in m or 'Bell' in m:
            d = V(-o.x, -o.y, 0); d = d * (1.0 / max(d.length(), 1)); D = max(e.x, e.y) + 1100
            views = [('yard', V(o.x, o.y, 1900) + d * D, V(o.x, o.y, 1300))]
        else:
            nrm = a.get_actor_right_vector(); D = 380 if 'Door' in m or 'Lancet' in m else 520; tz = o.z + (0.85 * e.z if 'Door' in m else 0)
            views = [(s, V(o.x, o.y, tz) + nrm * (D * k) + V(0, 0, -40), V(o.x, o.y, tz)) for s, k in (('a', 1), ('b', -1))]
        T.log('%s mesh %s centre %s extent %s' % (n, m, [round(x) for x in o.to_tuple()], [round(x) for x in e.to_tuple()]))
        for side, p, tgt in views:
            r = look(p, tgt); cam.set_actor_location_and_rotation(p, r, False, True)
            fwd = (tgt - p); fwd = fwd * (1.0 / fwd.length()); left = V(fwd.y, -fwd.x, 0)
            lt.set_actor_location(p + left * 250 + V(0, 0, 300) + fwd * 100, False, True)
            yield 0.4; T.cmd('viewmode unlit'); yield 0.6; T.shot('br_%s_%s_unlit' % (n, side)); yield 0.8
            T.cmd('viewmode lit'); yield 0.6; T.shot('br_%s_%s_lit' % (n, side)); yield 0.8
    T.pc().set_view_target_with_blend(h, 0.0); h.set_actor_hidden_in_game(False)
pt.start(scenario)
