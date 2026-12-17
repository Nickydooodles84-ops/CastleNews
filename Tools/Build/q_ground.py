# Read-only: what is under a few points outside and around the castle (first hits straight down from 3000).
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
pts=[(-2600,-2600),(1500,-1500),(0,-2500),(1200,-700),(800,-1200),(-800,-1500),(2600,0),(0,2600),(-2600,0),(1000,-1000),(1150,-850),(700,-1100)]
for x,y in pts:
    o=[]; top=3000.0
    for i in range(6):
        h=SL.line_trace_single(w,V(x,y,top),V(x,y,-3000),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
        if not h: break
        t=h.to_tuple(); o.append('%d:%s'%(t[4].z,t[9].get_actor_label() if t[9] else None)); top=t[4].z-5
    log('%s %s'%((x,y),o))
