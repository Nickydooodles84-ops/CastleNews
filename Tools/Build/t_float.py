# Logs the hero's height and movement mode for a few seconds, and what the sky sphere collides with. Start PIE first.
import pt, importlib; importlib.reload(pt)
def scenario(T):
    yield .5
    for a in unreal.GameplayStatics.get_all_actors_of_class(T.world(),unreal.StaticMeshActor):
        if a.get_actor_label()=='SkySphere_Night' or 'SkySphere' in a.get_name():
            c=a.static_mesh_component; T.log('sky %s coll=%s profile=%s pawn=%s'%(a.get_name(),c.get_collision_enabled(),c.get_collision_profile_name(),c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN)))
    for i in range(12):
        h=T.hero(); m=h.get_component_by_class(unreal.CharacterMovementComponent); l=h.get_actor_location()
        T.log('t=%.1f hero %s mode=%s vel=%s'%(i*.5,[round(v) for v in l.to_tuple()],m.movement_mode,[round(v) for v in m.velocity.to_tuple()]))
        yield .5
pt.start(scenario)
