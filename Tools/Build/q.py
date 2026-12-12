EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector
for a in EA.get_all_level_actors():
    if a.get_actor_label()=='Checkpoint_Throne': c=[c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()=='RespawnPoint'][0]; c.set_world_location(V(-300,-1200,96),False,True); log(c.get_world_location().to_tuple())
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
for n,t in (('DA_Task_1_Goose','Reward: the chapel key, and slower-burning pitch.'),('DA_Task_2_Candle','[PLACEHOLDER] Reward: the cellar key.'),('DA_Task_3_LeftShoe',"[PLACEHOLDER] Reward: the King's gratitude.")): a=load(G+'/Tasks/'+n); a.set_editor_property('Reward',t); log(EAL.save_loaded_asset(a,False))
