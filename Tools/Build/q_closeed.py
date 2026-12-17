# Utility: close asset editors for the given asset paths; also logs NiagaraSystem emitter handle names if available.
AES = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
for p in ARGS:
    a = load(p); AES.close_all_editors_for_asset(a); log('closed editors for %s' % p)
    try: log('emitter handles %s' % [str(h.get_editor_property('name')) for h in a.get_editor_property('emitter_handles')])
    except Exception as e: log('handles: %s' % str(e)[:200])
