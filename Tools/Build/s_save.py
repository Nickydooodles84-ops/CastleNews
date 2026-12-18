# Saves the open level, and any other unsaved map packages, after checking it is L_Greybox_Slice. ARGS: none.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert w.get_name() == 'L_Greybox_Slice', 'open level is %s' % w.get_name()
log('dirty before %s' % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
log('saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
log('dirty after %s' % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
log('dirty content %s' % [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
