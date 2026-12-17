# Utility in PIE: run console commands in the game world. ARGS: commands joined with ';' (spaces as '_').
for c in ' '.join(ARGS).split(';'):
    c = c.strip().replace('_', ' ')
    if c: unreal.SystemLibrary.execute_console_command(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(), c); log('ran ' + c)
