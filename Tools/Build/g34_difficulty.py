# Harder, a notch (user, 2026-12-19: "perhaps too easy"; chose chases, getting spotted, taking hits and healing, about +20-30% each).
# Class defaults only (zombies are spawned at runtime from the CDO) plus the level's apples. Read back with q_difficulty.
# ARGS: 'old' = put every value back to what it was before this pass (and does not bring deleted apples back: use git for that).
OLD = 'old' in ARGS
CONE = next((float(a[5:]) for a in ARGS if a.startswith('cone=')), 72.0)   # sight half-angle, degrees (was 60)
def pick(new, old): return old if OLD else new
# ---- chases -------------------------------------------------------------
# Hero runs at 200. Run clip speeds stay 170 / 115 in ABP_Zombie, so play rate = 1.24 / 1.43 (clamp 0.75-1.5): no clamp, slight stretch.
Z = dict(RunSpeedA=pick(210.0, 170.0),        # set 0 now outruns the hero
         RunSpeedB=pick(165.0, 115.0),        # set 1 still slower than the hero's run, faster than its walk
         LoseSightSeconds=pick(5.5, 4.0),     # hunting keeps going this long unseen (x0.5 while Snuffed/Out)
         GiveUpSeconds=pick(12.0, 9.0),       # suspicious: searching the last known spot
         GiveUpDistance=pick(1900.0, 1500.0),
         ChaseRange=pick(750.0, 600.0),       # seen within this = hunt and run
# ---- taking hits --------------------------------------------------------
         AttackDamage=pick(25.0, 20.0),       # 4 bites from full (was 5)
         AttackCooldown=pick(2.0, 2.5),
         AttackRange=pick(135.0, 120.0),
         SightMax=pick(1050.0, 900.0))
zb = load(G + '/AI/BP_Zombie_Shambler'); zd = unreal.get_default_object(zb.generated_class())
for k, v in Z.items(): log('zombie %s %s -> %s' % (k, zd.get_editor_property(k), v)); zd.set_editor_property(k, v)
# RunSpeed / HuntSpeed are copied from RunSpeedA/B by ApplyVariant at BeginPlay; set the CDO copies too so the editor reads right
zd.set_editor_property('RunSpeed', Z['RunSpeedA']); zd.set_editor_property('HuntSpeed', Z['RunSpeedA'])
done(zb)
# ---- getting spotted ----------------------------------------------------
cb = load(G + '/AI/BP_ShamblerController'); per = comp(cb, unreal.AIPerceptionComponent, 'Perception')
for s in per.get_editor_property('senses_config'):
    if isinstance(s, unreal.AISenseConfig_Sight):
        log('sight radius %s lose %s half-angle %s' % (s.sight_radius, s.lose_sight_radius, s.peripheral_vision_angle_degrees))
        setprops(s, sight_radius=pick(1050.0, 900.0), lose_sight_radius=pick(1250.0, 1100.0), peripheral_vision_angle_degrees=pick(CONE, 60.0))
done(cb)
# Torch sight = lerp(SightMin 150, SightMax, SightAlphaDefault) x state mult: Default 600 -> 780, Raised 900 -> 1050 (capped by perception),
# Snuffed 300 -> 390, Out 150 -> 195.
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
tb = load(G + '/Player/Torch/BPC_TorchController'); mb = load(G + '/Player/BPC_HeroMovement')
for o, what in ((unreal.get_default_object(tb.generated_class()), 'TorchController CDO'), (comp(hb, tb.generated_class(), 'TorchController'), 'hero TorchController')):
    log('%s SightAlphaDefault %s' % (what, o.get_editor_property('SightAlphaDefault'))); o.set_editor_property('SightAlphaDefault', pick(0.7, 0.6))
# Walking is heard about 400 cm away (was 300); running and sneaking unchanged.
for o, what in ((unreal.get_default_object(mb.generated_class()), 'Movement CDO'), (comp(hb, mb.generated_class(), 'Movement'), 'hero Movement')):
    log('%s NoiseWalk %s' % (what, o.get_editor_property('NoiseWalk'))); o.set_editor_property('NoiseWalk', pick(0.33, 0.25))
done(tb, mb, hb)
# ---- healing ------------------------------------------------------------
ab = None; EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); gone = []
DROP = ('Apple_Kitchen_Barrel', 'Apple_Yard_Crate3', 'Apple_Cellar_Corner')   # keep one per area: kitchen table, yard crate 0, cellar barrels, gallery, dungeon
for a in EA.get_all_level_actors():
    if 'Pickup_Apple' not in a.get_class().get_name(): continue
    ab = a.get_class()
    if a.get_actor_label() in DROP and not OLD: gone.append(a); continue
    a.set_editor_property('HealAmount', pick(15.0, 25.0))
if ab: unreal.get_default_object(ab).set_editor_property('HealAmount', pick(15.0, 25.0)); done(load(ab.get_path_name().rsplit('.', 1)[0]))
log('apples removed %s' % [a.get_actor_label() for a in gone]); EA.destroy_actors(gone)
log('level saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
