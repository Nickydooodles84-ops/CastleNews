# Read-only: every node in an anim blueprint graph (class, title, pins and links), incl. nested state machines. ARGS: <abp path> [graph]
b = load(ARGS[0]); gname = ARGS[1] if len(ARGS) > 1 else 'AnimGraph'
def dump(g, depth=0):
    for n in BT.find_nodes(g):
        i = BT._get_node_info(n); pad = '  ' * depth
        links = []
        for p in i.output_pins:
            for c in p.connected_pins: links.append('%s->%s' % (p.name, c.node.get_node_title() if hasattr(c.node, 'get_node_title') else c.node))
        log('%s%s | %s | in %s | %s' % (pad, n.get_class().get_name(), str(n.get_node_title()).replace('\n', ' / '), [p.name for p in i.input_pins][:8], links[:6]))
        try:
            for sub in n.get_editor_property('bound_graph') and [n.get_editor_property('bound_graph')] or []: dump(sub, depth + 1)
        except Exception: pass
dump(BT.get_graph(b, gname))
