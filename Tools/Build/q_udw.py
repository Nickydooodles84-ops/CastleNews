# Read-only: Ultra Dynamic Weather's members about lightning / rain / wetness: variables (type, default), dispatchers, functions. ARGS: [words]
W = ARGS or ['lightning', 'flash', 'rain', 'wet', 'weather', 'dispatch', 'thunder', 'strike']
for path in ('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather',):
    b = load(path); cl = b.generated_class(); d = unreal.get_default_object(cl)
    names = [str(x) for x in BEL.list_member_variable_names(b, False)]
    log('%s: %d variables' % (path, len(names)))
    hit = [n for n in names if any(w in n.lower() for w in W)]
    for n in hit:
        try: v = str(d.get_editor_property(n))[:60]
        except Exception as e: v = 'n/a'
        log('VAR %-55s %s' % (n, v))
    gs = [g.get_name() for g in BT.list_graphs(b)]
    log('GRAPHS(match) ' + ' | '.join(g for g in gs if any(w in g.lower() for w in W)))
    log('GRAPHS(count) %d' % len(gs))
    # multicast delegate properties on the class
    for p in dir(d):
        if p.startswith('on_') or 'dispatch' in p.lower() or 'lightning' in p.lower(): log('PY %s' % p)
