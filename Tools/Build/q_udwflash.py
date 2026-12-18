# Read-only: how Ultra Dynamic Weather turns its settings into the lightning flash spawn period (tooltips + the graphs that set it).
b = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather')
for n in ('LightningFlashFrequency', 'LightningFlashTimingRandomization', 'ThunderAndLightning', 'ObscuredLightningSpawnRate', 'Weather'):
    try: log('TIP %s: %s' % (n, BEL.get_blueprint_variable_tooltip(b, n) if hasattr(BEL, 'get_blueprint_variable_tooltip') else '?'))
    except Exception as e: log('TIP %s: %s' % (n, e))
for g in BT.list_graphs(b):
    try: s = BT.read_graph_dsl(b, g.get_name())
    except Exception: continue
    if 'LightningFlashSpawnPeriod' in s and 'set' in s.lower():
        i = s.find('LightningFlashSpawnPeriod'); log('GRAPH %s:\n%s' % (g.get_name(), s[max(0, i - 1500):i + 400]))
