# Read-only: collision profile and object type of the throwable's Mesh and of the zombie's and hero's body meshes and capsules.
for p, cls in ((G + '/Interact/BP_Throwable', unreal.StaticMeshComponent), (G + '/AI/BP_Zombie_Shambler', unreal.PrimitiveComponent), ('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter', unreal.PrimitiveComponent)):
    d = unreal.get_default_object(load(p).generated_class())
    for c in d.get_components_by_class(cls):
        log('%s.%s profile %s type %s enabled %s' % (p.rsplit('/', 1)[1], c.get_name(), c.get_collision_profile_name(), c.get_collision_object_type(), c.get_collision_enabled()))
ths = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == 'Throw_Yard_Rock_01'][0]
m = [c for c in ths.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh'][0]
log('placed rock Mesh profile %s type %s; vis %s pawn %s' % (m.get_collision_profile_name(), m.get_collision_object_type(), m.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY), m.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)))
