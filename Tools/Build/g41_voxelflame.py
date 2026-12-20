# Voxel torch flame (user, 2026-12-20: "more voxel like"). NS_TorchFlameVoxel is a copy of NS_TorchFlame (made through the Niagara
# toolset) whose Flame/Core/Embers/Smoke emitters draw /Engine/BasicShapes/Cube with M_VoxelFire (g41_voxelmat) instead of sprites:
# cube size = 0.05-0.10 (flame) x Engine.Owner.Scale.z, so the torch states still scale it, shrinking in four steps over life.
# This script saves it and points the hand torch (TorchFlame) and the sconces (BP_Sconce Flame) at it. ARGS: 'old' = back to NS_TorchFlame.
NEW = G + '/Player/Torch/' + ('NS_TorchFlame' if 'old' in ARGS else 'NS_TorchFlameVoxel')
ns = load(NEW); log('save %s %s' % (NEW, EAL.save_loaded_asset(ns, False)))
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); s = load(G + '/Interact/BP_Sconce')
for bp, name in ((hb, 'TorchFlame'), (s, 'Flame')):
    c = comp(bp, unreal.NiagaraComponent, name); log('%s.%s was %s' % (bp.get_name(), name, c.get_editor_property('asset').get_name()))
    c.set_editor_property('asset', ns)
done(hb, s, load(G + '/Interact/BP_Sconce_Interior'))
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); odd = []
for a in EA.get_all_level_actors():
    if 'Sconce' not in a.get_class().get_name(): continue
    for c in a.get_components_by_class(unreal.NiagaraComponent):
        if c.get_name() == 'Flame' and c.get_asset() != ns: odd.append(a.get_actor_label())
log('placed sconces not on the new flame: %s' % odd)
