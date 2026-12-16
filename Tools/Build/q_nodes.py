# Query: node type ids available in a Blueprint graph that match words. ARGS: blueprint path, graph, words...
b=load(ARGS[0]); g=BT.get_graph(b,ARGS[1]); ed=unreal.BlueprintGraphEditor.get_graph_editor(g); av=list(ed.list_available_nodes([]))
for w in ARGS[2:]:
    log('%s: %s'%(w,[n for n in av if w.lower() in n.lower()][:25]))
