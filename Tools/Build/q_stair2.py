# Read-only: nav along the lower flight, from the tower's ground floor, step by step.
import math
NS=unreal.NavigationSystemV1; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); C=(1000,-1000)
pts=[(200,-25),(230,-100),(260,-150),(290,-225),(320,-275),(0,-350),(45,-450),(90,-550),(135,-625),(180,-725),(220,-800)]
for r in (130,190):
    o=[]
    for d,z in pts:
        a=math.radians(d); p=V(C[0]+r*math.cos(a),C[1]+r*math.sin(a),z+10); pr=NS.project_point_to_navigation(w,p,None,None,V(30,30,60))
        q=NS.find_path_to_location_synchronously(w,V(988,-850,90),p)
        o.append('a%d:%s/%s'%(d,'nav' if pr else 'NONAV','ok' if q and q.is_valid() and not q.is_partial() else 'part'))
    log('r%d %s'%(r,' '.join(o)))
