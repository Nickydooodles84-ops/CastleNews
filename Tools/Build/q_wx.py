a=[a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Weather'][0]
for c in a.get_components_by_class(unreal.NiagaraComponent): log('%s'%c.get_path_name())
