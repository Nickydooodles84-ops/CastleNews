# No horde moans (user's request 2026-12-18): removes SFX_Zombie_HordeMoan1/2 (the group-of-zombies recording) from every ambience
# zone's random one-shots in L_Greybox_Slice and saves it, then lists anything else that still uses them. The sounds themselves stay.
# p7_level, g12_audio and g15_dungeon level put them back (Distant_Groan maps to HordeMoan1): run this after them.
AU=G+'/Audio/'; H=[load(AU+'SFX_Zombie_HordeMoan1'),load(AU+'SFX_Zombie_HordeMoan2')]; HN={h.get_path_name() for h in H}
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n=0
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice','open L_Greybox_Slice first'
for a in EA.get_all_level_actors():
    try: shots=list(a.get_editor_property('OneShots'))
    except Exception: continue
    keep=[s for s in shots if not s or s.get_path_name() not in HN]
    if len(keep)!=len(shots): a.set_editor_property('OneShots',keep); n+=len(shots)-len(keep)
    log('%s one-shots %s'%(a.get_actor_label(),[s.get_name() for s in keep if s]))
log('removed %d horde moans; level saved %s'%(n,unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()))
AR=unreal.AssetRegistryHelpers.get_asset_registry(); o=unreal.AssetRegistryDependencyOptions()
for h in H: log('%s still used by %s'%(h.get_name(),[str(p) for p in AR.get_referencers(h.get_outermost().get_name(),o)]))
log('SFX_PH_Distant_Groan is %s, used by %s'%(unreal.EditorAssetLibrary.find_asset_data(AU+'SFX_PH_Distant_Groan').asset_class_path.asset_name,[str(p) for p in AR.get_referencers(AU+'SFX_PH_Distant_Groan',o)]))
