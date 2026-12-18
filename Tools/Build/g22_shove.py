# Shove a bit stronger (user, 2026-12-18): knockback +23%, range +8.6%; cone, cooldown, stun length and the hero's lunge unchanged.
# All shove tuning now sits on BPC_Interaction (and its copy on the hero): ShoveRange, ShoveCone, ShovePush, ShoveLift, ShoveCooldown.
# ShoveLift is new: the 130 cm/s upward part of the push was typed into ShoveOne's graph; ShoveOne is rewritten to read it.
# The zombie's stun length stays on BP_Zombie_Shambler (StunSeconds 1.5); the hero's 220 cm/s lunge (stand-in for the missing shove
# animation) stays in the Shove graph.
# ARGS: [push] [lift] [range], default 530 160 190 (was 430 130 175).
PUSH = float(ARGS[0]) if len(ARGS) > 0 else 530.0; LIFT = float(ARGS[1]) if len(ARGS) > 1 else 160.0; RANGE = float(ARGS[2]) if len(ARGS) > 2 else 190.0
Z = G + '/AI/BP_Zombie_Shambler'; ic = load(G + '/Player/BPC_Interaction'); h = load('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
vars(ic, 'ShoveLift float 130.0')
errs = funcs(ic, '''=== ShoveOne | Zed:%(Z)s Fwd:Vector
  (bind to (- (Transformation|GetActorLocation :self Zed) (Transformation|GetActorLocation :self $Hero)))
  (bind dir (Math|Vector|Normalize (* to (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 0.0))))
  (if (and (and (not (Class|BPZombieShambler|GetDormant :self Zed)) (< (Math|Vector|VectorLengthXY to) $ShoveRange)) (> (Math|Vector|DotProduct dir Fwd) $ShoveCone))
    (set ShovesLanded (+ $ShovesLanded 1))
    (Class|BPZombieShambler|Stun :self Zed :Push (+ (* dir $ShovePush) (Math|Vector|MakeVector :X 0.0 :Y 0.0 :Z $ShoveLift))))
''' % dict(Z=Z))
for e in errs: log('ERR ' + e)
BEL.compile_blueprint(ic)
d = unreal.get_default_object(ic.generated_class()); hc = comp(h, ic.generated_class(), 'Interaction')
for o, what in ((d, 'BPC_Interaction'), (hc, 'hero Interaction')):
    old = {k: o.get_editor_property(k) for k in ('ShoveRange', 'ShovePush', 'ShoveLift', 'ShoveCone', 'ShoveCooldown')}
    o.set_editor_property('ShovePush', PUSH); o.set_editor_property('ShoveLift', LIFT); o.set_editor_property('ShoveRange', RANGE)
    log('%s %s -> push %.0f lift %.0f range %.0f (cone %.2f, cooldown %.1f kept)' % (what, old, PUSH, LIFT, RANGE, o.get_editor_property('ShoveCone'), o.get_editor_property('ShoveCooldown')))
done(ic, h)
log('zombie StunSeconds %.1f (kept)' % unreal.get_default_object(load(Z).generated_class()).get_editor_property('StunSeconds'))
