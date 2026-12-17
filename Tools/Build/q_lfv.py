# Query: LocalFogVolume component properties and defaults.
c=unreal.get_default_object(unreal.LocalFogVolumeComponent)
for p in sorted(n for n in dir(c) if not n.startswith('_')):
    try: v=c.get_editor_property(p); log('%s=%s'%(p,v))
    except Exception: pass
