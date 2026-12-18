# Zombie character: ABP_Zombie (Idle/Walk/Run state machine, two clip variants each, play rate matched to ground speed) and BP_Zombie_Shambler switched from the mannequin to SK_Zombie.
# Run g8_import first. Needs the CNGraphTools editor plugin (Plugins/CNGraphTools) to add states and transitions. Re-runnable.
# ARGS: [wander speed] [chase speed]  (default 150 350)
WANDER=float(ARGS[0]) if ARGS else 150.0; CHASE=float(ARGS[1]) if len(ARGS)>1 else 350.0
ZD='/Game/Characters/Zombie'; AD=ZD+'/Animations/'; P=ZD+'/ABP_Zombie'; Z=G+'/AI/BP_Zombie_Shambler'
GL=getattr(unreal,'CNGraphLibrary',None); assert GL,'CNGraphTools plugin is not loaded: restart the editor'
Pt=unreal.IntPoint; inf=BT._get_node_info
def pin(n,name,out=False):
    ps=inf(n).output_pins if out else inf(n).input_pins
    p=next((q for q in ps if q.name==name),None); assert p,'%s has no pin %s (has %s)'%(inf(n).type_id,name,[q.name for q in ps]); return p.pin_id
def poseout(n): return next(q for q in inf(n).output_pins).pin_id
def posein(n): return next(q for q in inf(n).input_pins if 'Pose' in q.name or q.name in ('Source','Result')).pin_id
def mk(g,tid,p):
    # BT.create_node fails inside state and transition graphs: its node cache casts the graph's outer to Blueprint, and there it is the state node.
    ed=unreal.BlueprintGraphEditor.get_graph_editor(g); av=list(ed.list_available_nodes([]))
    m=next((n for n in av if n.lower()==tid.lower()),None)
    assert m,'no node %s here; similar: %s'%(tid,[n for n in av if tid.rsplit('|',1)[-1].lower()[:8] in n.lower()][:12])
    n=ed.create_node_from_name(m,unreal.Vector2D(p.x,p.y),[],None); assert n,'could not create '+m; n.set_node_pos(p); return n
def wipe(g,keep=lambda n:False):
    for n in BT.find_nodes(g):
        if not keep(n): BT.delete_node(n)
# ---- ABP_Zombie -------------------------------------------------------
sk=load(ZD+'/Meshes/SK_Zombie_Skeleton')
f=unreal.AnimBlueprintFactory(); f.set_editor_property('target_skeleton',sk); f.set_editor_property('parent_class',unreal.AnimInstance); a=new_asset(P,unreal.AnimBlueprint,f)
vars(a,'''
Speed float 0.0
Variant int 0
WalkRate float 1.0   # Speed / the clip's authored ground speed: Walk1 27, Walk2 40 (new walks 2026-12-18), Run1 170, Run2 115 cm/s (literals below; ABP variable defaults do not stick)
RunRate float 1.0
''')
BEL.compile_blueprint(a); BT_inv(a)
wipe(BT.get_graph(a,'EventGraph')); BT_inv(a)
write(a,'EventGraph','''(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (bind o (Animation|TryGetPawnOwner))
  (Utilities|IsValid o
    (:"Is Valid"
      (set Speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self o)))
      (set WalkRate (Math|Float|Clamp(Float) :Value (/ $Speed (select (== $Variant 0) 27.0 40.0)) :Min 0.75 :Max 1.5))
      (set RunRate (Math|Float|Clamp(Float) :Value (/ $Speed (select (== $Variant 0) 170.0 115.0)) :Min 0.75 :Max 1.5))
      (Class|SkeletalMeshComponent|SetGlobalAnimRateScale :self (Animation|GetOwningComponent) :GlobalAnimRateScale (select (< $Speed 3.0) 1.0 (select (> $Speed 55.0) $RunRate $WalkRate))))))''')
# Play rate: Python cannot show a sequence player's hidden PlayRate pin, so the whole mesh's GlobalAnimRateScale follows the ground
# speed instead (idle and stopped = 1.0; walk/run = speed / the clip's authored speed, 0.75-1.5) and the feet stay planted.
g=BT.get_graph(a,'AnimGraph'); isroot=lambda n: inf(n).type_id=='Misc.|OutputPose'
wipe(g,isroot); BT_inv(a); root=next(n for n in BT.find_nodes(g) if isroot(n))
sm=BT.create_node(g,'Animation|StateMachines|StateMachine',Pt(-700,0)); sl=BT.create_node(g,"Animation|Montage|Slot'DefaultSlot'",Pt(-350,0))
smg=GL.get_state_machine_graph(sm); smg.rename('Locomotion')
BT.connect_pins(poseout(sm),posein(sl)); BT.connect_pins(poseout(sl),posein(root))
CLIPS=dict(Idle=('Idle1','Idle2'),Walk=('Walk1','Walk2'),Run=('Run1','Run2')); st={}
for i,(name,cl) in enumerate(CLIPS.items()):
    s=GL.add_state(smg,name,300+i*350,0); assert s,'state '+name; st[name]=s; sg=GL.get_bound_graph(s); BT_inv(a)
    res=next(n for n in BT.find_nodes(sg))
    bl=mk(sg,'Animation|Blends|BlendPosesbyint',Pt(-350,0))
    poses=[q.pin_id for q in inf(bl).input_pins if q.name.startswith('BlendPose')]
    while len(poses)<2: BT.add_node_pin(bl); poses=[q.pin_id for q in inf(bl).input_pins if q.name.startswith('BlendPose')]
    for k,c in enumerate(cl):
        sp=mk(sg,"Animation|Sequences|Play'A_Zombie_%s'"%c,Pt(-750,k*180)); BT.connect_pins(poseout(sp),poses[k])
    gv=mk(sg,'Variables|Default|GetVariant',Pt(-650,-120)); BT.connect_pins(inf(gv).output_pins[0].pin_id,pin(bl,'ActiveChildIndex'))
    BT.connect_pins(poseout(bl),posein(res))
    if i==0: log('blend pins %s'%[q.name for q in inf(bl).input_pins])
assert GL.set_entry_state(smg,st['Idle'])
for x,y,op,v in (('Idle','Walk','>',3.0),('Walk','Idle','<',2.0),('Walk','Run','>',60.0),('Run','Walk','<',50.0)):
    t=GL.add_transition(st[x],st[y],0.2); assert t,'%s->%s'%(x,y); tg=GL.get_bound_graph(t); BT_inv(a)
    res=next(n for n in BT.find_nodes(tg) if 'Result' in inf(n).type_id or 'Result' in n.get_class().get_name())
    gs=mk(tg,'Variables|Default|GetSpeed',Pt(-500,0)); c=mk(tg,'Utilities|Operators|%s'%('Greater(>)' if op=='>' else 'Less(<)'),Pt(-250,0))
    BT.connect_pins(inf(gs).output_pins[0].pin_id,pin(c,'A')); BT.set_pin_value(pin(c,'B'),str(v))
    BT.connect_pins(pin(c,'ReturnValue',True),next(q for q in inf(res).input_pins if q.type_id!='Exec').pin_id)
    log('%s -> %s when Speed %s %g, blend %.2fs'%(x,y,op,v,t.get_editor_property('crossfade_duration')))
log('states %s'%[n.get_class().get_name() for n in GL.get_graph_nodes(smg)])
unreal.get_default_object(a.generated_class()).set_editor_property('root_motion_mode',unreal.RootMotionMode.IGNORE_ROOT_MOTION)
ok=done(a)
# ---- BP_Zombie_Shambler -----------------------------------------------
z=load(Z)
vars(z,'ZombieVariant int -1   # 0 or 1 picks the clip set; -1 = random at BeginPlay')
errs=funcs(z,'''
=== ApplyVariant
  (if (== $ZombieVariant -1)
    (set ZombieVariant (Math|Random|RandomIntegerinRange :Min 0 :Max 1)))
  (bind an (Utilities|Casting|CastToABP_Zombie :Object (Components|SkeletalMesh|GetAnimInstance :self (Variables|Character|GetMesh)))
    (:then (Class|ABPZombie|SetVariant :self an :Variant $ZombieVariant)))
=== EventGraph
(event EventBeginPlay
  (call ApplyVariant))
''')
defaults(z); cd=unreal.get_default_object(z.generated_class())
me=cd.mesh; setprops(me,skeletal_mesh_asset=load(ZD+'/Meshes/SK_Zombie'),relative_location=unreal.Vector(0,0,-cd.capsule_component.get_editor_property('capsule_half_height')),relative_rotation=unreal.Rotator(roll=0,pitch=0,yaw=-90))
me.set_editor_property('override_materials',[]); me.set_anim_instance_class(a.generated_class())
# the mannequin attack/stun clips cannot play on this skeleton; the bucket hat sat on the mannequin's head bone
for k in ('AnimAttack','AnimStun'): cd.set_editor_property(k,None)
b=comp(z,unreal.StaticMeshComponent,'PropBucket','Mesh'); setprops(b,visible=False,hidden_in_game=True)
for k,v in dict(PatrolSpeed=WANDER,SearchSpeed=WANDER,HuntSpeed=CHASE).items(): cd.set_editor_property(k,v)
cd.character_movement.set_editor_property('max_walk_speed',WANDER)
log('errs %s'%errs); ok=done(z) and ok and not errs
# ---- placed zombies: keep transforms, drop old per-instance values ------
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); zc=z.generated_class(); cd=unreal.get_default_object(zc)
for x in EA.get_all_level_actors():
    if x.get_class()!=zc: continue
    m=x.get_component_by_class(unreal.SkeletalMeshComponent)
    setprops(m,skeletal_mesh_asset=cd.mesh.get_editor_property('skeletal_mesh_asset'),relative_location=cd.mesh.get_editor_property('relative_location'),relative_rotation=cd.mesh.get_editor_property('relative_rotation'),override_materials=[])
    m.set_anim_instance_class(a.generated_class())
    for k in ('PatrolSpeed','SearchSpeed','HuntSpeed','AnimAttack','AnimStun','ZombieVariant'): x.set_editor_property(k,cd.get_editor_property(k))
    log('%s mesh %s anim %s speeds %s/%s variant %d'%(x.get_actor_label(),m.get_editor_property('skeletal_mesh_asset').get_name(),m.get_editor_property('anim_class').get_name(),x.get_editor_property('PatrolSpeed'),x.get_editor_property('HuntSpeed'),x.get_editor_property('ZombieVariant')))
log('level saved %s, all ok %s'%(LES.save_current_level(),ok))
