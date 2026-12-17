# Read-only: rays through the throne room's upper south wall (y -1000, z 1000..1550) at x near the new window wall's ends (-600 and -200),
# from outside (y -900) to inside (y -1100): a hit-less ray at a wall joint is a see-through slit. Also lists walls whose bounds touch x -600.
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
for x in (-605,-601,-600.5,-599.8,-599,-598,-596,-202,-200.5,-199.5,-198):
    row=[]
    for z in (1050,1150,1250,1350,1450,1550):
        h=SL.line_trace_single(w,V(x,-900,z),V(x,-1100,z),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        row.append('%d:%s'%(z,(h.to_tuple()[9].get_actor_label() if h and h.to_tuple()[9] else None) if h else 'OPEN'))
    log('x%.1f %s'%(x,' '.join(row)))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,unreal.StaticMeshActor) and a.get_actor_label().startswith(('Throne_Wall','Gallery_Wall','Tower')):
        o,e=a.get_actor_bounds(False)
        if o.z+e.z>1000 and o.z-e.z<1600 and abs(o.y+1000)<e.y+40 and o.x-e.x<-150 and o.x+e.x>-700: log('wall %s x %.1f..%.1f y %.1f..%.1f z %d..%d'%(a.get_actor_label(),o.x-e.x,o.x+e.x,o.y-e.y,o.y+e.y,o.z-e.z,o.z+e.z))
