# Read-only: navmesh paths courtyard -> stair tower -> dungeon, and whether key points are on the navmesh.
NS=unreal.NavigationSystemV1; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
log('building %s'%NS.is_navigation_being_built(w))
P=dict(yard=(0,0,0),tower_door=(790,-790,0),tower_in=(1000,-850,0),stair_mid=(1150,-850,-450),stair_foot=(850,-1100,-800),tunnel=(700,-1200,-800),dungeon=(0,-1400,-800),dungeon_w=(-450,-1700,-800),spawn6=(-300,-1200,-800),cell7=(300,-2000,-800),undercroft=(0,-1600,0),gallery=(0,-800,800))
for n,p in P.items():
    pr=NS.project_point_to_navigation(w,V(p[0],p[1],p[2]+10),None,None,V(60,60,80))
    q=NS.find_path_to_location_synchronously(w,V(0,0,10),V(p[0],p[1],p[2]+10))
    log('%-11s onnav=%s path valid=%s partial=%s len=%s end=%s'%(n,[round(v) for v in pr.to_tuple()] if pr else None,q.is_valid() if q else None,q.is_partial() if q else None,round(q.get_path_length()) if q else None,[round(v) for v in q.path_points[-1].to_tuple()] if q and len(q.path_points) else None))
q=NS.find_path_to_location_synchronously(w,V(0,-1400,-790),V(0,0,10))
log('dungeon->yard pts %s'%[tuple(round(v) for v in p.to_tuple()) for p in q.path_points] if q else None)
