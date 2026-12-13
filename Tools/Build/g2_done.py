# Compile check, report anything unsaved, reopen the menu level.
exec(open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/compile_all.py',encoding='utf8').read())
U=unreal.EditorLoadingAndSavingUtils; log('unsaved maps %s content %s'%([p.get_name() for p in U.get_dirty_map_packages()],[p.get_name() for p in U.get_dirty_content_packages()]))
if not U.get_dirty_map_packages(): log('menu open %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(G+'/Maps/L_MainMenu'))
