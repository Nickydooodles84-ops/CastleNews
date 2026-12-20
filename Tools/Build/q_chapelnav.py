# Query (read-only, 20 Dec 2026): chapel walkability after the pew re-spacing, and reachability of every Pickups/* actor.
# Chapel: navmesh path lengths along the centre aisle, both side aisles, and through every row gap on both sides (a straight path
# = the gap is open), plus a hero-capsule sweep through each gap. Pickups: path from the room's entry point to the navmesh spot
# nearest the item; upstairs (throne room, gallery) has no navmesh by design, so those get the capsule check only.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector
W = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
NS = unreal.NavigationSystemV1
hero = unreal.get_default_object(load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter').generated_class())
cap = hero.get_editor_property('capsule_component'); CR = cap.get_editor_property('capsule_radius'); CH = cap.get_editor_property('capsule_half_height')
nav = [a for a in EA.get_all_level_actors() if isinstance(a, unreal.RecastNavMesh)][0]
log('hero capsule r %.0f hh %.0f; nav agent r %s' % (CR, CH, nav.get_editor_property('agent_radius')))
def path(a, b):
    p = NS.find_path_to_location_synchronously(W, a, b)
    if not p or not p.path_points: return None, False
    pts = list(p.path_points); L = sum((pts[i + 1] - pts[i]).length() for i in range(len(pts) - 1))
    end_ok = (pts[-1] - b).length() < 60 and not p.is_partial()
    return L, end_ok
def sweep(a, b):
    h = unreal.SystemLibrary.capsule_trace_single(W, a, b, CR, CH, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    if h is None: return None
    t = h.to_tuple(); return (t[9].get_actor_label() if t[0] and t[9] else None)
Z = 20; ZC = CH + 2
def leg(name, a, b):
    L, ok = path(V(a[0], a[1], Z), V(b[0], b[1], Z)); straight = math.dist(a, b)
    s = sweep(V(a[0], a[1], ZC), V(b[0], b[1], ZC))
    log('CHAPEL %-26s %s -> %s  path %s (straight %.0f) %s  capsule %s' % (name, a, b, '%.0f' % L if L else 'NONE', straight,
        'OK' if ok and L and L < straight * 1.15 else ('DETOUR' if ok else 'BLOCKED'), 'clear' if not s else 'hits ' + s))
import math
leg('centre aisle', (1080, 0), (1800, 0))
for sy in (1, -1):
    side = 'S' if sy > 0 else 'N'
    leg('side aisle ' + side, (1080, 515 * sy), (1820, 515 * sy))
    leg('back cross aisle ' + side, (1090, 0), (1090, 515 * sy))
    for gx, nm in ((1322, 'rows 0-1'), (1587, 'rows 1-2'), (1800, 'row 2-altar step')):
        leg('gap %s %s' % (nm, side), (gx, 0), (gx, 515 * sy))
# pickups
ENTRY = {'Courtyard': (0, 0, 20), 'Kitchen': (-1100, 0, 20), 'Chapel': (1100, 0, 20), 'Cellar': (0, 1100, -280), 'Dungeon': (0, -1250, -780)}
for a in EA.get_all_level_actors():
    f = str(a.get_folder_path())
    if not f.startswith('Pickups/'): continue
    room = f.split('/')[1]; l = a.get_actor_location()
    if room in ENTRY:
        pr = NS.project_point_to_navigation(W, l, None, None, V(120, 120, 250))
        if pr is None: log('PICK %-28s %s NOT NEAR NAVMESH' % (a.get_actor_label(), room)); continue
        L, ok = path(V(*ENTRY[room]), pr)
        log('PICK %-28s %s item (%.0f,%.0f,%.0f) nav spot %.0f cm away, path %s %s' % (a.get_actor_label(), room, l.x, l.y, l.z, (V(pr.x, pr.y, l.z) - l).length(), '%.0f' % L if L else 'NONE', 'OK' if ok else 'FAIL'))
    else:
        # no navmesh upstairs: is there room for the hero to stand next to it (capsule overlap at the 4 sides, 70 cm out)?
        free = []
        for dx, dy in ((70, 0), (-70, 0), (0, 70), (0, -70)):
            c = V(l.x + dx, l.y + dy, 800 + CH + 5)
            h = unreal.SystemLibrary.capsule_overlap_actors(W, c, CR, CH, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [])
            h = h[1] if isinstance(h, tuple) else h; h = [x for x in list(h or []) if not isinstance(x, unreal.Volume) and 'Pickup' not in x.get_actor_label() and 'Throw' not in x.get_actor_label()]
            if not h: free.append((dx, dy))
        log('PICK %-28s %s item (%.0f,%.0f,%.0f) upstairs (no navmesh by design): hero can stand beside it on %d of 4 sides' % (a.get_actor_label(), room, l.x, l.y, l.z, len(free)))
