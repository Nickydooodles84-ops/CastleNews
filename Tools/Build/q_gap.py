# Read-only: what blocks around a spot at hero height - horizontal rays in 16 directions (ARGS x y [z], default the west arcade pillar corner)
# and capsule-size free space (sphere sweeps), plus the static mesh actors within 250 cm.
import math
SL=unreal.SystemLibrary; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); TQ=unreal.TraceTypeQuery.TRACE_TYPE_QUERY1
x,y=float(ARGS[0]) if ARGS else -660.0,float(ARGS[1]) if len(ARGS)>1 else -625.0; z=float(ARGS[2]) if len(ARGS)>2 else 60.0
for d in range(0,360,22):
    r=math.radians(d); h=SL.line_trace_single(w,V(x,y,z),V(x+300*math.cos(r),y+300*math.sin(r),z),TQ,False,[],unreal.DrawDebugTrace.NONE,True)
    if h: t=h.to_tuple(); log('a%d hit %s at %d cm (%s)'%(d,t[9].get_actor_label() if t[9] else None,round((t[4]-V(x,y,z)).length()),[round(v) for v in t[4].to_tuple()]))
    else: log('a%d clear 300'%d)
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,unreal.StaticMeshActor):
        o,e=a.get_actor_bounds(False)
        if abs(o.x-x)<e.x+60 and abs(o.y-y)<e.y+60 and o.z-e.z<200 and o.z+e.z>0: log('near %s %s o=%s e=%s'%(a.get_actor_label(),a.static_mesh_component.static_mesh.get_name(),[round(v) for v in o.to_tuple()],[round(v) for v in e.to_tuple()]))
