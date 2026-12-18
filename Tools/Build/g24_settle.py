# Fix (user, 2026-12-18): a thrown item that does not break (rock, turnip, rags, goblet) once fell through the courtyard floor. Found while
# testing: after landing, the round ones rolled on at throw speed until a wall (4 m and more), and the actor (with its glint and anything
# attached to it) stayed at the throw point while the mesh flew off on its own.
# Now, once a non-breaking item lands, BP_Throwable:
#  - stops blocking pawns (hero and zombies walk through it: nothing can shove or squash it into the floor),
#  - gets heavy damping (linear 4, angular 8) so it skids to a stop within a metre or two instead of rolling across the yard,
#  - checks every 0.25 s and, once it has been still (under 3 cm/s) twice in a row or after 4 s at the latest, turns its physics off and
#    moves the actor to where the item lies (mesh re-attached), so it is solid scenery again and its glint and fire stay with it.
# (Each throwable is still good for one throw: picking it up sets Enabled false for good, as p4_body designed it.)
# Launch (any throw) puts back pawn blocking and the default damping (0.01 / 0) and drops the check, so a flying item still hits zombies.
# Rewrites Impact (as g18_lure builds it, plus the above), Launch (as p4_body builds it, plus the above) and adds Settle. Re-run this after
# g18_lure, g14_throwtable bp or p4_body. ARGS: none.
th = load(G + '/Interact/BP_Throwable'); ATT = '/Game/CastleNews/Audio/ATT_PH_Prop.ATT_PH_Prop'
vars(th, 'StillTicks int 0\nSettleTicks int 0'); defaults(th)
# ---- Impact: exactly as g18_lure makes it, then the landing branch gains the lines below
src = open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/g14_throwtable.py', encoding='utf8').read()
imp = '=== Impact' + src.split('=== Impact')[1].split("\n'''")[0]
old = '(AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness $NoiseLoudness :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange $NoiseRange :Tag "Noise")'
assert old in imp, 'Impact noise line not found'
imp = imp.replace(old, '(AI|Perception|ReportNoiseEvent :NoiseLocation loc :Loudness (/ (select $Breaks $LureRange (* $LureRange 0.5)) 700.0) :Instigator (Game|GetPlayerCharacter :PlayerIndex 0) :MaxRange (select $Breaks $LureRange (* $LureRange 0.5)) :Tag "NoiseLure")')
imp = imp.replace('ATT', ATT)
land = '(Audio|PlaySoundatLocation :Sound $LandSound :Location loc :AttenuationSettings "%s")' % ATT
assert imp.count(land) == 1, 'landing sound line not found'
imp = imp.replace(land, land + '''
        (Collision|SetCollisionResponsetoChannel :self $Mesh :Channel "ECC_Pawn" :NewResponse "ECR_Ignore")
        (Physics|SetLinearDamping :self $Mesh :InDamping 4.0)
        (Physics|SetAngularDamping :self $Mesh :InDamping 8.0)
        (set StillTicks 0)
        (set SettleTicks 0)
        (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Settle" :Time 0.25 :bLooping true)''')
errs = funcs(th, imp + '''
=== Settle
  (set SettleTicks (+ $SettleTicks 1))
  (set StillTicks (select (< (Math|Vector|VectorLength (Physics|GetPhysicsLinearVelocity :self $Mesh)) 3.0) (+ $StillTicks 1) 0))
  (if (or (>= $StillTicks 2) (>= $SettleTicks 16))
    (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Settle")
    (Physics|SetSimulatePhysics :self $Mesh :bSimulate false)
    (bind wl (Transformation|GetWorldLocation :self $Mesh))
    (bind wr (Transformation|GetWorldRotation :self $Mesh))
    (Transformation|SetActorLocation :NewLocation wl :bTeleport true)
    (Transformation|AttachComponentToComponent :self $Mesh :Parent $Root :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
    (Transformation|SetWorldLocationAndRotation :self $Mesh :NewLocation wl :NewRotation wr :bTeleport true))
=== Launch | From:Vector Velocity:Vector
  (Utilities|Time|ClearTimerbyFunctionName :Object self :FunctionName "Settle")
  (Transformation|DetachFromActor :LocationRule "KeepWorld" :RotationRule "KeepWorld" :ScaleRule "KeepWorld")
  (Transformation|SetActorLocation :NewLocation From :bTeleport true)
  (set Thrown true)
  (Collision|SetCollisionEnabled :self $Mesh :NewType "QueryAndPhysics")
  (Collision|SetCollisionResponsetoChannel :self $Mesh :Channel "ECC_Pawn" :NewResponse "ECR_Block")
  (Physics|SetLinearDamping :self $Mesh :InDamping 0.01)
  (Physics|SetAngularDamping :self $Mesh :InDamping 0.0)
  (Physics|SetNotifyRigidBodyCollision :self $Mesh :bNewNotifyRigidBodyCollision true)
  (Physics|SetSimulatePhysics :self $Mesh :bSimulate true)
  (Physics|SetPhysicsLinearVelocity :self $Mesh :NewVel Velocity)
''')
for e in errs: log('ERR ' + e)
BEL.compile_blueprint(th); log('BP_Throwable errors %d' % len(errs)); done(th)
