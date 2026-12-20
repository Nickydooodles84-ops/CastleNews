# Read-only: node type ids in a Blueprint graph whose id contains every ARGS word (case-insensitive). ARGS: <bp path> <graph> words...
b = load(ARGS[0]); g = BT.get_graph(b, ARGS[1]); ws = [w.lower() for w in ARGS[2:]]
hits = [str(t) for t in BT.find_node_types(g, ws[0]) if all(w in str(t).lower() for w in ws)]
log('TYPES %d: %s' % (len(hits), hits[:40]))
