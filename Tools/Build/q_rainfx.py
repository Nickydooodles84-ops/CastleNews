# Query: the placed FX_Rain actor's asset and state in the editor world.
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label() == 'FX_Rain':
        c = a.niagara_component; log('FX_Rain asset %s active %s auto %s loc %s' % (c.get_asset() and c.get_asset().get_path_name(), c.is_active(), c.get_editor_property('auto_activate'), a.get_actor_location().to_tuple()))
        if ARGS and ARGS[0] == 'reset': c.set_asset(load(G + '/Env/FX/NS_Rain')); c.reinitialize_system() if hasattr(c, 'reinitialize_system') else None; c.activate(True); log('reset: active %s' % c.is_active())
