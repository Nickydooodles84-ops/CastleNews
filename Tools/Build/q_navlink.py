# Read-only: navmesh paths between neighbouring points from the stair foot to the dungeon; finds where the navmesh stops connecting.
NS=unreal.NavigationSystemV1; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
pts=[(1000,-850,0),(1150,-850,-450),(900,-1050,-790),(850,-1100,-790),(820,-1130,-790),(805,-1140,-790),(790,-1150,-790),(760,-1170,-790),(700,-1200,-790),(600,-1200,-790),(300,-1250,-790),(0,-1400,-790)]
for a,b in zip(pts,pts[1:]):
    q=NS.find_path_to_location_synchronously(w,V(*a),V(*b))
    log('%s -> %s valid=%s partial=%s end=%s'%(a,b,q.is_valid() if q else None,q.is_partial() if q else None,[round(v) for v in q.path_points[-1].to_tuple()] if q and len(q.path_points) else None))
