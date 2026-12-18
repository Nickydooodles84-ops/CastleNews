# Read-only: a Blueprint's variables (with defaults), components, graphs, and the DSL of the named graphs.
# ARGS: <blueprint path> [graph ...]   ('all' prints every graph)
b = load(ARGS[0]); d = unreal.get_default_object(b.generated_class())
vs = [str(x) for x in BEL.list_member_variable_names(b, False)]
out = []
for v in vs:
    try: val = d.get_editor_property(v)
    except Exception: val = '?'
    s = str(val); out.append('%s=%s' % (v, s[:60]))
log('VARS ' + ' | '.join(out))
gs = [g.get_name() for g in BT.list_graphs(b)]
log('GRAPHS ' + ' '.join(gs))
want = gs if ARGS[1:] == ['all'] else ARGS[1:]
for n in want:
    try: log('--- %s\n%s' % (n, BT.read_graph_dsl(BT.get_graph(b, n))))
    except Exception as e: log('--- %s FAILED %s' % (n, e))
