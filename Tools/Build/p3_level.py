# Phase 3d: brain asset, navmesh bounds, patrols, zombies in the level
AI=G+'/AI'; V=unreal.Vector; EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
st=load(AI+'/ST_Shambler'); EAL.save_loaded_asset(st,False)
c=load(AI+'/BP_ShamblerController'); br=comp(c,unreal.StateTreeAIComponent,'Brain'); r=br.get_editor_property('state_tree_ref'); r.import_text('(StateTree="%s")'%st.get_path_name()); br.set_editor_property('state_tree_ref',r)
for k in ('start_logic_automatically','b_start_logic_automatically'):
    try: br.set_editor_property(k,False); log('auto off'); break
    except Exception as e: log(str(e)[:120])
log(br.get_editor_property('state_tree_ref').export_text()[:200]); done(c)
z=load(AI+'/BP_Zombie_Shambler'); cd=unreal.get_default_object(z.generated_class()); cd.set_editor_property('ai_controller_class',c.generated_class()); done(z); cd=unreal.get_default_object(z.generated_class()); log(cd.get_editor_property('ai_controller_class'))
acts={a.get_actor_label():a for a in EA.get_all_level_actors()}
def spawn(cl,label,loc,rot=None,folder='AI'):
    a=acts.get(label)
    if a: EA.destroy_actor(a)
    a=EA.spawn_actor_from_class(cl,loc,rot or unreal.Rotator(0,0,0)); a.set_actor_label(label); a.set_folder_path(folder); return a
nv=spawn(unreal.NavMeshBoundsVolume,'Nav_NoThroneRoom',V(0,645,150)); nv.set_actor_scale3d(V(22.6,16.1,2.5))
def PP_(a,pts):
    a.set_editor_property('Points',[V(x-pts[0][0],y-pts[0][1],0) for x,y in pts]); a.rerun_construction_scripts() if hasattr(a,'rerun_construction_scripts') else None
PATHS={'Patrol_Courtyard_A':[(-450,-650),(-780,-150),(-350,250),(150,0),(350,-650)],'Patrol_Courtyard_B':[(700,-200),(750,450),(150,750),(-250,650),(100,200)],
 'Patrol_Kitchen':[(-1850,400),(-1350,420),(-1300,-350),(-1850,-380)],'Patrol_Chapel':[(1250,0),(1850,50),(1900,-480),(1180,-500)],
 'Patrol_Cellar_A':[(-400,1300),(-420,1750),(0,1900),(100,1400)],'Patrol_Cellar_B':[(400,1400),(420,1850),(100,1650)]}
pc=load(AI+'/BP_PatrolPath').generated_class(); P={}
for n,pts in PATHS.items():
    a=spawn(pc,n,V(pts[0][0],pts[0][1],10)); PP_(a,pts); P[n]=a
    s=a.get_component_by_class(unreal.SplineComponent); log('%s %d first=%s'%(n,s.get_number_of_spline_points(),s.get_location_at_spline_point(1,unreal.SplineCoordinateSpace.WORLD).to_tuple()))
zc=load(AI+'/BP_Zombie_Shambler').generated_class()
for n,path,thr in (('Shambler_Courtyard','Patrol_Courtyard_A',0),('Shambler_Kitchen','Patrol_Kitchen',0),('Shambler_Chapel','Patrol_Chapel',0),('Shambler_Courtyard2','Patrol_Courtyard_B',1),('Shambler_Cellar','Patrol_Cellar_A',1),('Shambler_Cellar2','Patrol_Cellar_B',2)):
    x,y=PATHS[path][0]; a=spawn(zc,n,V(x,y,92)); a.set_editor_property('Patrol',P[path]); a.set_editor_property('ThreatLevel',thr); a.set_editor_property('Dormant',thr>0); a.set_editor_property('ai_controller_class',c.generated_class()); log(a.get_editor_property('ai_controller_class').get_name())
unreal.SystemLibrary.execute_console_command(None,'RebuildNavigation')
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
