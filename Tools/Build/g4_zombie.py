# Third courtyard Shambler, awake from the start. Sweeps east and south, opposite Shambler_Courtyard (north-west). Re-runnable.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector; AI=G+'/AI/'
W=lambda: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if W().get_name()!='L_Greybox_Slice':
    assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'unsaved level changes'; LES.load_level(G+'/Maps/L_Greybox_Slice')
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
def put(k,n,loc):
    a=have.get(n)
    if not a: a=EA.spawn_actor_from_class(load(AI+k).generated_class(),V(*loc)); a.set_actor_label(n); a.set_folder_path('AI')
    a.set_actor_location(V(*loc),False,True); return a
pts=[(570,600),(830,200),(600,-250),(120,150),(-330,450),(100,500)]; x0,y0=pts[0]
p=put('BP_PatrolPath','Patrol_Courtyard_C',(x0,y0,10)); p.set_editor_property('Points',[V(x-x0,y-y0,0) for x,y in pts])
z=put('BP_Zombie_Shambler','Shambler_Courtyard3',(x0,y0,92)); ref=have['Shambler_Courtyard']
for k,v in dict(Patrol=p,ThreatLevel=0,Dormant=False,ai_controller_class=ref.get_editor_property('ai_controller_class')).items(): z.set_editor_property(k,v)
s=p.get_component_by_class(unreal.SplineComponent)
for i in range(s.get_number_of_spline_points()):
    q=s.get_location_at_spline_point(i,unreal.SplineCoordinateSpace.WORLD); r=unreal.NavigationSystemV1.project_point_to_navigation(W(),q,None,None,V(30,30,60)); log('%s on nav %s'%([round(v) for v in q.to_tuple()],bool(r)))
log('saved %s'%LES.save_current_level())
