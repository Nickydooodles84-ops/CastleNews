# ARGS: w h. Sets the PIE new-window size and reports the old one (so it can be put back).
s=unreal.load_object(None,'/Script/UnrealEd.Default__LevelEditorPlaySettings'); log('was %s %s'%(s.get_editor_property('NewWindowWidth'),s.get_editor_property('NewWindowHeight'))); s.set_editor_property('NewWindowWidth',int(ARGS[0])); s.set_editor_property('NewWindowHeight',int(ARGS[1]))
