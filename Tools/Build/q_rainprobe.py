# Query: can Python reach the Niagara toolset functions; which level is open; courtyard wall heights; engine emitter templates.
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); log('level %s' % w.get_name())
T = getattr(unreal, 'NiagaraToolset_System', None); log('toolset %s %s' % (T, [x for x in dir(T) if not x.startswith('_')][:80] if T else ''))
for s in ('NiagaraExt_ModuleLocationRef', 'NiagaraExt_EmitterRef', 'NiagaraExt_StackInputRef', 'NiagaraExt_ModuleRef', 'NiagaraExt_RendererRef'):
    c = getattr(unreal, s, None); log('%s %s' % (s, [x for x in dir(c) if not x.startswith('_')][:40] if c else None))
AR = unreal.AssetRegistryHelpers.get_asset_registry()
log('templates %s' % sorted(str(a.package_name) for a in AR.get_assets_by_path('/Niagara/DefaultAssets/Templates/Emitters', True)))
log('systems %s' % sorted(str(a.package_name) for a in AR.get_assets_by_path('/Niagara/DefaultAssets/Templates/Systems', True))[:40])
