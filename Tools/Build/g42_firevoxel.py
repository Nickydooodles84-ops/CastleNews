# Every other fire goes voxel too (user, 2026-12-20). Made with the Niagara toolset (no script rebuilds them):
#   Interact/NS_FireVoxel   = copy of NS_TorchFlameVoxel before its torch-only tweaks: cubes sized by Engine.Owner.Scale.z (the
#                             fireplaces scale their Fire component up to 2.2/2.2/1.6), same colours, stepped shrink and redden.
#   Interact/NS_EmbersVoxel = NS_PH_Embers with cube embers (0.015-0.03 x owner scale z), stepped shrink and redden.
# This saves them and swaps: BP_Fireplace and BP_Brazier Fire/Embers, BP_Throwable Fire (burning thrown things), and the level's plain
# Niagara actors that used NS_PH_Fire / NS_PH_Embers (FX_Brazier_00, FX_Hearth_Fire, FX_Hearth_Embers). Saves the level.
# ARGS: 'old' = back to NS_PH_Fire / NS_PH_Embers (and NS_TorchFlame on BP_Throwable).
OLD = 'old' in ARGS
FIRE = load(G + ('/Placeholder/NS_PH_Fire' if OLD else '/Interact/NS_FireVoxel'))
EMB = load(G + ('/Placeholder/NS_PH_Embers' if OLD else '/Interact/NS_EmbersVoxel'))
THROW = load(G + ('/Player/Torch/NS_TorchFlame' if OLD else '/Interact/NS_FireVoxel'))
for s in (FIRE, EMB): log('save %s %s' % (s.get_name(), EAL.save_loaded_asset(s, False)))
OLDS = ('NS_PH_Fire', 'NS_PH_Embers', 'NS_FireVoxel', 'NS_EmbersVoxel')
pick = lambda name: EMB if 'Ember' in name else FIRE
bps = []
for path, names in (('/Interact/BP_Fireplace', ('Fire', 'Embers')), ('/Interact/BP_Brazier', ('Fire', 'Embers')), ('/Interact/BP_Throwable', ('Fire',))):
    bp = load(G + path); bps.append(bp)
    for n in names:
        c = comp(bp, unreal.NiagaraComponent, n); new = THROW if 'Throwable' in path else pick(n)
        log('%s.%s %s -> %s' % (bp.get_name(), n, c.get_editor_property('asset').get_name(), new.get_name())); c.set_editor_property('asset', new)
done(*bps)
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); left = []
for a in EA.get_all_level_actors():
    for c in a.get_components_by_class(unreal.NiagaraComponent):
        s = c.get_asset()
        if not s or s.get_name() not in OLDS: continue
        want = pick(s.get_name())
        if s != want:
            if isinstance(a, unreal.NiagaraActor):
                c.set_asset(want); log('level %s -> %s' % (a.get_actor_label(), want.get_name()))
            else: left.append('%s.%s=%s' % (a.get_actor_label(), c.get_name(), s.get_name()))
log('instances still on the other system: %s' % left)
log('level saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
