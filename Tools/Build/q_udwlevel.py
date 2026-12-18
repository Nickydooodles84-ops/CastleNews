# Read-only: the placed Ultra Dynamic Weather actor's lightning / thunder / weather settings (level values vs class defaults). ARGS: [words]
W = ARGS or ['lightning', 'thunder', 'flash', 'strike', 'weather', 'cloud', 'storm', 'random']
b = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather'); cl = b.generated_class(); d = unreal.get_default_object(cl)
names = [str(x) for x in BEL.list_member_variable_names(b, False)]
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class() != cl: continue
    log('actor %s' % a.get_actor_label())
    for n in names:
        if not any(w in n.lower() for w in W): continue
        try: v = str(a.get_editor_property(n))[:70]; dv = str(d.get_editor_property(n))[:40]
        except Exception: continue
        log('  %-50s %s%s' % (n, v, '' if v[:40] == dv else '   (default %s)' % dv))
