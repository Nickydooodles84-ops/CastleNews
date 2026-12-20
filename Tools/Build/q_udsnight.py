# Read-only: Ultra_Dynamic_Sky variables about night / moon / sky light / exposure, with the placed actor's values.
b = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky')
names = [str(n) for n in BEL.list_member_variable_names(b, False)]
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
u = [a for a in EA.get_all_level_actors() if a.get_class().get_name().startswith('Ultra_Dynamic_Sky')][0]
keys = [k for k in (ARGS or ['Night', 'Moon', 'SkyLight', 'Sky Light', 'Exposure', 'Brightness', 'Lux', 'Ambient', 'Star'])]
for n in names:
    if any(k.lower() in n.lower() for k in keys):
        try: v = u.get_editor_property(n)
        except Exception as e: v = 'ERR'
        if isinstance(v, (float, int, bool, str)) or v == 'ERR': log('UDS %s = %s' % (n, v))
