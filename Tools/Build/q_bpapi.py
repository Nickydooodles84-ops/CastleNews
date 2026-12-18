# Read-only: BlueprintTools / BlueprintEditorLibrary / unreal names to do with dispatchers (delegates) and widget creation. ARGS: none.
log('BT: %s' % [m for m in dir(BT) if any(k in m.lower() for k in ('dispatch', 'delegate', 'event', 'member'))])
log('BEL: %s' % [m for m in dir(BEL) if any(k in m.lower() for k in ('dispatch', 'delegate', 'event', 'member', 'variable'))])
log('unreal: %s' % [m for m in dir(unreal) if 'dispatcher' in m.lower() or ('delegate' in m.lower() and 'blueprint' in m.lower())])
g = BT.get_graph(load(G + '/Player/BPC_HeroHealth'), 'TakeHit')
for f in ('Call ', 'Bind Event', 'Assign', 'CreateWidget', 'Create Widget', 'AddtoViewport', 'Add to Viewport', 'SetPercent', 'Create Event', 'Dispatch'):
    log('[%s] %s' % (f, '  ;  '.join(BT.find_node_types(g, f)[:10])))
