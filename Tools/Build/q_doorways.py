# Read-only (L_Greybox_Slice open, nav built): every SM_Wall_Door_4m doorway - a navmesh path straight through it (150 cm each side of
# the wall, at the opening's centre) and a hero-sized capsule sweep through the opening (radius 42, half height 96, Visibility channel,
# complex collision). Also the clear height measured in the opening. Hero capsule size is read from BP_ThirdPersonCharacter if possible.
import math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); N = unreal.NavigationSystemV1; V = unreal.Vector; SL = unreal.SystemLibrary
TQ = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
try:
    cap = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')).get_editor_property('capsule_component')
    R, HH = cap.get_unscaled_capsule_radius(), cap.get_unscaled_capsule_half_height()
except Exception as e: R, HH = 42.0, 96.0
log('hero capsule r %.0f half height %.0f' % (R, HH))
ALL = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
IGN = [d for d in ALL if d.get_actor_label().startswith('Door_')]   # the swinging door actors in the openings
bad = 0; n = 0
for a in ALL:
    if not isinstance(a, unreal.StaticMeshActor): continue
    m = a.static_mesh_component.static_mesh
    if not m or m.get_name() != 'SM_Wall_Door_4m': continue
    n += 1; t = a.get_actor_transform(); s = a.get_actor_scale3d()
    c = t.transform_location(V(200, 0, 0)); fwd = t.transform_direction(V(0, 1, 0)); fwd = fwd * (1.0 / max(fwd.length(), 1e-3))
    A = c + fwd * 150 + V(0, 0, 20); B = c - fwd * 150 + V(0, 0, 20)
    # clear height: trace up from the floor in the opening
    up = SL.line_trace_single(w, c + V(0, 0, 5), c + V(0, 0, 500), TQ, False, IGN, unreal.DrawDebugTrace.NONE, True)
    h = (up.to_tuple()[4].z - c.z) if up else -1
    pa = N.project_point_to_navigation(w, A, None, None, V(50, 50, 250)); pb = N.project_point_to_navigation(w, B, None, None, V(50, 50, 250))
    p = N.find_path_to_location_synchronously(w, A, B); ok = bool(p and p.is_valid() and not p.is_partial())
    plen = sum((q2 - q1).length() for q1, q2 in zip(list(p.path_points), list(p.path_points)[1:])) if ok else -1
    sw = SL.capsule_trace_single(w, A + V(0, 0, HH + 2), B + V(0, 0, HH + 2), R, HH, TQ, False, IGN, unreal.DrawDebugTrace.NONE, True)
    blocked = sw.to_tuple()[9].get_actor_label() if sw and sw.to_tuple()[9] else None
    if not ok: log('     ends on navmesh: %s / %s  (A %s, B %s)' % (pa is not None and pa.length() > 0, pb is not None and pb.length() > 0, A, B))
    good = ok and plen < 420 and not blocked
    bad += 0 if good else 1
    log('%-4s %-30s clear %4.0f cm  nav %s (%4.0f cm)  capsule %s  scale (%.2f %.2f %.2f)' % ('OK' if good else 'FAIL', a.get_actor_label()[:30], h, 'through' if ok else 'NO PATH', plen, 'blocked by ' + blocked if blocked else 'clear', s.x, s.y, s.z))
log('%d doorways, %d failed' % (n, bad))
