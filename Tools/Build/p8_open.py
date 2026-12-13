# Open the main menu level in the editor, so Play starts at the menu, and make it the level the editor starts with.
s=unreal.get_default_object(unreal.GameMapsSettings); s.set_editor_property('editor_startup_map',unreal.SoftObjectPath(G+'/Maps/L_MainMenu.L_MainMenu'))
assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(), 'unsaved level changes'
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(G+'/Maps/L_MainMenu'))
