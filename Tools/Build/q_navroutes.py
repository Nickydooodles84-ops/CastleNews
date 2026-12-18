# Read-only: navmesh paths through the NE spiral tower: courtyard (z 0) -> gallery landing / gallery / throne door (z 800), and
# courtyard -> tunnel -> dungeon -> cells (z -800). Each target is first snapped to the navmesh (within 120 cm across, 150 up/down);
# a route is good when valid and not partial; end = where the path stops.
NS = unreal.NavigationSystemV1; V = unreal.Vector; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
YARD = (0, -300, 10)
R = {'gallery landing': (600, -800, 800), 'gallery mid': (200, -800, 800), 'gallery west': (-300, -800, 800), 'throne room': (-300, -1300, 800),
     'stair foot': (1000, -850, 0), 'tunnel': (600, -1200, -800), 'dungeon': (0, -1400, -800), 'cells': (0, -2100, -800)}
def snap(p):
    r = NS.project_point_to_navigation(w, V(*p), None, None, V(120, 120, 150))
    return r if r and (r - V(*p)).length() < 400 and r.length() > 1 else None
s = snap(YARD); log('yard %s on nav: %s' % (YARD, [round(v) for v in s.to_tuple()] if s else None))
for k, p in R.items():
    t = snap(p)
    if not t: log('yard -> %-16s target %s: NOT ON NAVMESH' % (k, p)); continue
    q = NS.find_path_to_location_synchronously(w, s, t); pts = list(q.path_points) if q else []
    log('yard -> %-16s target %s valid=%s partial=%s len=%s end=%s' % (k, [round(v) for v in t.to_tuple()], q.is_valid() if q else None,
        q.is_partial() if q else None, round(q.get_path_length()) if pts else -1, [round(v) for v in pts[-1].to_tuple()] if pts else None))
