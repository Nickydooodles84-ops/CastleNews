# Read-only: every value the difficulty pass (g34_difficulty) touches, from the class defaults and the level.
def dump(tag, o, keys):
    out = []
    for k in keys:
        try: out.append('%s=%s' % (k, round(o.get_editor_property(k), 3) if isinstance(o.get_editor_property(k), float) else o.get_editor_property(k)))
        except Exception: pass
    log('%s %s' % (tag, ' '.join(out)))
zb = load(G + '/AI/BP_Zombie_Shambler'); zd = unreal.get_default_object(zb.generated_class())
dump('ZOMBIE', zd, ('WalkSpeedA', 'WalkSpeedB', 'RunSpeedA', 'RunSpeedB', 'ChaseRange', 'SightMin', 'SightMax', 'LoseSightSeconds', 'GiveUpSeconds', 'GiveUpDistance',
                    'AttackRange', 'AttackCooldown', 'AttackDamage', 'AttackWindup', 'LungeSpeed', 'StunSeconds', 'AlertFaceSeconds', 'SearchSpeed', 'LeashRadius'))
cb = load(G + '/AI/BP_ShamblerController'); cd = unreal.get_default_object(cb.generated_class())
dump('CTRL', cd, ('NoiseAlert', 'NoiseInstantRange', 'SightAlertRate', 'AlertDecay', 'BreathWindow', 'HuntSeenRange'))
per = comp(cb, unreal.AIPerceptionComponent, 'Perception')
for s in per.get_editor_property('senses_config'):
    if isinstance(s, unreal.AISenseConfig_Sight): dump('SIGHT', s, ('sight_radius', 'lose_sight_radius', 'peripheral_vision_angle_degrees'))
    if isinstance(s, unreal.AISenseConfig_Hearing): dump('HEAR', s, ('hearing_range',))
hb = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'); hd = unreal.get_default_object(hb.generated_class())
dump('HERO', hd, ('WalkSpeed', 'RunSpeed', 'SneakSpeed'))
dump('HEROMOVE', hd.character_movement, ('max_walk_speed',))
for n, path in (('Movement', '/Player/BPC_HeroMovement'), ('Health', '/Player/BPC_HeroHealth'), ('TorchController', '/Player/Torch/BPC_TorchController')):
    try:
        b = load(G + path); o = comp(hb, b.generated_class(), n)
        dump('HERO.' + n, o, ('SneakSpeed', 'NoiseWalk', 'NoiseRun', 'NoiseLand', 'NoiseRange', 'StrideCm', 'MaxHealth', 'LimpBelow', 'WoundBelow',
                              'SightMultRaised', 'SightMultDefault', 'SightMultSnuffed', 'SightMultOut', 'LoseMultSnuffed', 'SightAlphaDefault'))
    except Exception as e: log('HERO.%s ERR %s' % (n, e))
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); apples = []; spawners = []
for a in EA.get_all_level_actors():
    cn = a.get_class().get_name()
    if 'Pickup_Apple' in cn: apples.append('%s heal=%s' % (a.get_actor_label(), a.get_editor_property('HealAmount')))
    if 'ZombieSpawner' in cn: spawners.append('%s n=%s t=%s' % (a.get_actor_label(), a.get_editor_property('Count'), a.get_editor_property('Threat')))
log('APPLES %d: %s' % (len(apples), '; '.join(apples)))
log('SPAWNERS %s' % '; '.join(spawners))
log('LEVEL %s' % unreal.EditorLevelLibrary.get_editor_world().get_name())
