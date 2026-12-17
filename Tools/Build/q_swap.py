# Query: after g12_audio, what sits at each swapped placeholder path (redirector or nothing), what the Generated copy is, and which
# sounds the zombie, hero torch, fireplace and ambience zones now use.
AR = unreal.AssetRegistryHelpers.get_asset_registry(); AU = G + '/Audio/'
for k, real in AUDIO_REAL.items():
    ds = AR.get_assets_by_package_name(AU + 'SFX_PH_' + k)
    gs = AR.get_assets_by_package_name(AU + 'Generated/SFX_PH_' + k)
    log('%s: at old path %s | generated %s' % (k, [str(d.asset_class_path.asset_name) for d in ds], [str(d.asset_class_path.asset_name) for d in gs]))
zd = unreal.get_default_object(load(G + '/AI/BP_Zombie_Shambler').generated_class())
log('zombie %s' % {n: (zd.get_editor_property(n).get_name() if zd.get_editor_property(n) else None) for n in ('SndUnaware', 'SndSuspicious', 'SndHunting', 'SndAttack', 'SndStunned')})
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); log('hero TorchLoop %s' % comp(hb, unreal.AudioComponent, 'TorchLoop').get_editor_property('sound').get_name())
log('fireplace %s' % comp(load(G + '/Interact/BP_Fireplace'), unreal.AudioComponent, 'Crackle').get_editor_property('sound').get_name())
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_actor_label().startswith('Ambience_'): log('%s loop %s' % (a.get_actor_label(), a.get_editor_property('LoopSound').get_name()))
