# Read-only: ASCII map of the navmesh around a point (ARGS cx cy z half step, default the NE tower's bottom doorway). '#' = navmesh within 6 cm
# horizontally (height digit when it differs from the floor: 1 = 10 cm up), '.' = none. Rows go from +y (top) to -y.
NS=unreal.NavigationSystemV1; V=unreal.Vector; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
cx,cy,z,hf,st=[float(v) for v in ARGS] if ARGS else [800.0,-1150.0,-800.0,160.0,10.0]
log('map centre (%d,%d) z%d, x from %d to %d left to right, y from %d (top) to %d'%(cx,cy,z,cx-hf,cx+hf,cy+hf,cy-hf))
yy=cy+hf
while yy>=cy-hf:
    row=''; xx=cx-hf
    while xx<=cx+hf:
        p=NS.project_point_to_navigation(w,V(xx,yy,z+10),None,None,V(6,6,60))
        if not p: row+='.'
        else:
            dz=round((p.z-z)/10.0); row+='#' if dz<=1 else str(min(dz,9))
        xx+=st
    log('%5d %s'%(yy,row)); yy-=st
