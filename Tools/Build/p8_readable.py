# Locked doors get bars (p4_door), tapestries get a rod and gold trim so they read as hangings. Ends back on the menu level.
D='D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/'; ELL=unreal.EditorLoadingAndSavingUtils; LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert not ELL.get_dirty_map_packages(), 'unsaved level changes'
exec(open(D+'p4_door.py',encoding='utf8').read())
assert LES.load_level(G+'/Maps/L_Greybox_Slice')
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); have={a.get_actor_label():a for a in EA.get_all_level_actors()}; PH=G+'/Placeholder/'
gold=ph_mat('MI_PH_Gold',(.55,.34,.08,1),.6)
for t in ('Hide_Tapestry_Courtyard','Hide_Tapestry_Chapel'):
    a=have[t]; o=a.get_actor_location(); f=a.get_actor_forward_vector(); rt=a.get_actor_right_vector(); rot=a.get_actor_rotation()
    for n,side,z,out,sc,m in (('Rod',0,268,5,(.1,2.1,.1),load(PH+'MI_PH_Wood')),('TrimTop',0,250,3,(.05,1.7,.08),gold),('TrimBottom',0,14,3,(.05,1.7,.16),gold),('StripeL',-62,132,3,(.05,.07,2.2),gold),('StripeR',62,132,3,(.05,.07,2.2),gold)):
        l='Deco_%s_%s'%(t[5:],n); loc=o+f*out+rt*side+unreal.Vector(0,0,z); b=have.get(l)
        if not b: b=EA.spawn_actor_from_class(unreal.StaticMeshActor,loc,rot); b.set_actor_label(l); b.set_folder_path('Gameplay/HideSpot')
        b.set_actor_location_and_rotation(loc,rot,False,True); b.set_actor_scale3d(unreal.Vector(*sc)); c=b.static_mesh_component; c.set_static_mesh(load(PH+'SM_PH_Cube')); c.set_material(0,m); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.set_editor_property('can_ever_affect_navigation',False)
log('level saved %s'%LES.save_current_level())
exec(open(D+'compile_all.py',encoding='utf8').read())
log('menu open %s'%LES.load_level(G+'/Maps/L_MainMenu'))
