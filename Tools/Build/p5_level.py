# Game mode, game instance, checkpoints and zombie start spots in the level.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; R=lambda y: unreal.Rotator(roll=0,pitch=0,yaw=y); CO=G+'/Core/'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}; sub=lambda a,n:[c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()==n][0]
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); w.get_world_settings().set_editor_property('default_game_mode',load(CO+'BP_CastleGameMode').generated_class())
for l,loc,yaw,safe,ext in (('Throne',(0,-1600,0),90,True,(585,585,200)),('Kitchen',(-1160,0,0),180,False,None),('Chapel',(1160,0,0),0,False,None),('Cellar',(0,1160,0),90,False,None)):
    n='Checkpoint_'+l; a=have.get(n)
    if not a: a=EA.spawn_actor_from_class(load(CO+'BP_Checkpoint').generated_class(),V(*loc),R(yaw)); a.set_actor_label(n); a.set_folder_path('Gameplay/Checkpoint')
    a.set_actor_location_and_rotation(V(*loc),R(yaw),False,True); a.set_editor_property('CheckpointId',l); a.set_editor_property('SafeZone',safe)
    z=sub(a,'Zone')
    if ext: z.set_box_extent(V(*ext)); sub(a,'Candle').set_visibility(False); sub(a,'RespawnPoint').set_world_location(V(-120,-1250,96),False,True); a.set_editor_property('RearmSeconds',2.0)
    else: z.set_box_extent(V(90,120,150))
# zombies start away from the doorways you respawn at
for n,x,y in (('Shambler_Chapel',1900,-480),('Shambler_Cellar',0,1900),('Shambler_Cellar2',420,1850)): have[n].set_actor_location(V(x,y,92),False,True)
s=unreal.get_default_object(unreal.GameMapsSettings)
try: s.set_editor_property('game_instance_class',unreal.SoftClassPath(CO+'BP_CastleGameInstance.BP_CastleGameInstance_C')); log('gi '+str(s.get_editor_property('game_instance_class')))
except Exception as e: log('GI ERR '+str(e)[:300])
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
