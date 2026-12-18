# Read-only: the DSL of ONE named Ultra Dynamic Weather graph. Never loop read_graph_dsl over all its graphs: that hard-crashed the editor
# (2026-12-18). ARGS: <graph name>
b = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather')
log(BT.read_graph_dsl(BT.get_graph(b, ' '.join(ARGS))))
