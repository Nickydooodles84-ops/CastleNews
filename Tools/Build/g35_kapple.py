# 20 Dec 2026: Pickup_Kitchen_Apple_1 sat on the butcher block, whose top has its own navmesh island (not linked to the floor).
# Move it to the floor just off the block's nearest side that has a pathable floor spot, then check the path from the kitchen door.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = unreal.EditorLevelLibrary.get_editor_world()
NAV = unreal.NavigationSystemV1
acts = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
ap = acts['Pickup_Kitchen_Apple_1']; p = ap.get_actor_location()
blk = None; best = 1e9
for a in acts.values():
    if a is ap or not isinstance(a, unreal.StaticMeshActor): continue
    o, e = a.get_actor_bounds(False)
    if abs(o.x - p.x) <= e.x + 5 and abs(o.y - p.y) <= e.y + 5 and o.z + e.z < p.z + 10 and o.z + e.z > 40:
        d = (o.x - p.x) ** 2 + (o.y - p.y) ** 2
        if d < best: best, blk = d, a
o, e = blk.get_actor_bounds(False); log('block %s %s ext (%.0f,%.0f,%.0f) top %.0f' % (blk.get_actor_label(), '(%.0f,%.0f,%.0f)' % (o.x, o.y, o.z), e.x, e.y, e.z, o.z + e.z))
start = unreal.Vector(-1160, 0, 0)  # kitchen checkpoint spot, ground floor
cands = [unreal.Vector(o.x + e.x + 30, p.y, 0), unreal.Vector(o.x - e.x - 30, p.y, 0), unreal.Vector(p.x, o.y - e.y - 30, 0), unreal.Vector(p.x, o.y + e.y + 30, 0)]
cands.sort(key=lambda c: (c.x - p.x) ** 2 + (c.y - p.y) ** 2)
for c in cands:
    hit = unreal.SystemLibrary.line_trace_single(W, c + unreal.Vector(0, 0, 150), c - unreal.Vector(0, 0, 100), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [ap], unreal.DrawDebugTrace.NONE, True)
    if not hit: continue
    hp = hit.to_tuple()[4]
    if hp.z > 20: log('  cand (%.0f,%.0f) lands on z %.0f, skip' % (c.x, c.y, hp.z)); continue
    q = NAV.project_point_to_navigation(W, hp, None, None, unreal.Vector(30, 30, 80))
    path = NAV.find_path_to_location_synchronously(W, start, q) if q else None
    ok = path and path.path_points and (path.path_points[-1] - q).length() < 30 and not path.is_partial()
    log('  cand (%.0f,%.0f,%.0f) nav %s path %s' % (hp.x, hp.y, hp.z, 'yes' if q else 'no', 'OK' if ok else 'FAIL'))
    if ok:
        ap.set_actor_location(hp + unreal.Vector(0, 0, 10), False, False); log('moved Pickup_Kitchen_Apple_1 -> (%.0f,%.0f,%.0f)' % (hp.x, hp.y, hp.z + 10)); break
