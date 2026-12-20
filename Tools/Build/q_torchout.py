# Read-only: BPC_TorchController's graphs (names, or the DSL of the ones named in ARGS) and the hero's torch-related components.
t = load(G + '/Player/Torch/BPC_TorchController')
names = [str(g.get_name()) for g in BT.list_graphs(t)] if hasattr(BT, 'list_graphs') else []
if not names:
    names = [str(g.get_name()) for g in list(t.get_editor_property('function_graphs')) + list(t.get_editor_property('ubergraph_pages'))]
log('GRAPHS ' + ' '.join(names))
for n in ARGS:
    if n.startswith('@'): continue
    try:
        for l in BT.read_graph_dsl(BT.get_graph(t, n)).split('\n'): log('%s| %s' % (n, l))
    except Exception as e: log('%s ERR %s' % (n, e))
if '@hero' in ARGS:
    hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); SDS = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); L = unreal.SubobjectDataBlueprintFunctionLibrary
    for hd in SDS.k2_gather_subobject_data_for_blueprint(hb):
        o = L.get_object(L.get_data(hd))
        if o is None: continue
        s = '%s %s' % (o.get_name(), o.get_class().get_name())
        for k in ('intensity', 'attenuation_radius', 'visible', 'hidden_in_game', 'asset', 'static_mesh', 'attach_socket_name'):
            try: s += ' %s=%s' % (k, str(o.get_editor_property(k))[:70])
            except Exception: pass
        if isinstance(o, (unreal.LightComponent, unreal.NiagaraComponent, unreal.StaticMeshComponent, unreal.AudioComponent)): log('HERO ' + s)
