EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in EA.get_all_level_actors():
    n=a.get_actor_label(); c=a.get_class().get_name(); l=a.get_actor_location(); o,e=a.get_actor_bounds(False)
    if n.startswith(('Door_','ZombieSpawn_0','Sconce_','Nav','PlayerStart','Spawner_','Ramp_','Ambience_','HideSpot_0','Weather','PPV','Cam_','Checkpoint_')) or c in('NavMeshBoundsVolume','NavModifierVolume','PostProcessVolume') or (e.x>2500 or e.y>2500):
        log('%s %s loc %s ext %s folder %s'%(n,c,[round(v) for v in l.to_tuple()],[round(v) for v in e.to_tuple()],a.get_folder_path()))
m=load(G+'/Greybox/Kit/SM_Wall_4m'); log('wall mats %s'%[(str(s.material_slot_name),s.material_interface.get_path_name() if s.material_interface else None) for s in m.static_materials])
