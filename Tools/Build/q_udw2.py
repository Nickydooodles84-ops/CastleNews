# Read-only: signatures of UDW dispatchers / exposure test, and the placed weather actor's live settings.
b = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather')
for n in ('Lightning Flash Started', 'Started Raining', 'Finished Raining', 'State Change - Rain', 'Test Actor for Weather Exposure', 'Start Lightning Flash'):
    try:
        g = BT.get_graph(b, n)
        for nd in BT.find_nodes(g):
            i = BT._get_node_info(nd)
            if 'FunctionEntry' in str(nd.get_class().get_name()) or 'FunctionResult' in str(nd.get_class().get_name()):
                log('%s %s out=%s in=%s' % (n, nd.get_class().get_name(), [(p.name, p.type_id) for p in i.output_pins], [(p.name, p.type_id) for p in i.input_pins]))
    except Exception as e: log('%s: %s' % (n, str(e)[:150]))
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = [a for a in EA.get_all_level_actors() if a.get_class().get_name() == 'Ultra_Dynamic_Weather_C'][0]
for k in ('Weather', 'Rain', 'ThunderAndLightning', 'RainingDispatcherThreshold', 'SpawnLightningFlashes', 'LightningFlashFrequency', 'LightningFlashLength', 'RandomWeatherVariation', 'LightningFlashDuration'):
    log('LIVE %s = %s' % (k, str(w.get_editor_property(k))[:200]))
wd = w.get_editor_property('Weather')
if wd:
    for k in ('Rain', 'ThunderAndLightning', 'Cloud Coverage', 'Fog', 'Wind Intensity'):
        try: log('PRESET %s = %s' % (k, wd.get_editor_property(k)))
        except Exception as e: log('PRESET %s ? %s' % (k, str(e)[:80]))
