# Phase 3a: materials, blend space and anim blueprint for mannequin zombies
AI=G+'/AI'; M='/Game/Characters/Mannequins/'
ph_mat('MI_PH_Shambler',(.16,.24,.13,1)); ph_mat('MI_PH_Metal',(.12,.11,.1,1),.5,0,.8); ph_mesh('SM_PH_Bucket','/Engine/BasicShapes/Cylinder')
sk=load(M+'Meshes/SK_Mannequin')
f=unreal.BlendSpaceFactory1D(); f.set_editor_property('target_skeleton',sk); bs=new_asset(AI+'/BS_Shambler',unreal.BlendSpace1D,f)
bp_=list(bs.get_editor_property('blend_parameters')); setprops(bp_[0],display_name='Speed',min=0.0,max=120.0,grid_num=4); bs.set_editor_property('blend_parameters',bp_)
ip=list(bs.get_editor_property('interpolation_param')); ip[0].set_editor_property('interpolation_time',.3); bs.set_editor_property('interpolation_param',ip)
ss=[]
for a,x,r in (('Anims/Unarmed/MM_Idle',0,.6),('Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd',40,.32),('Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd',120,.62)):
    s=unreal.BlendSample(); setprops(s,animation=load(M+a),sample_value=unreal.Vector(x,0,0),rate_scale=r); ss.append(s)
bs.set_editor_property('sample_data',ss); unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs]); EAL.save_loaded_asset(bs,False)
p=AI+'/ABP_Shambler'
if 'fresh' in ARGS and EAL.does_asset_exist(p): EAL.delete_asset(p)
f=unreal.AnimBlueprintFactory(); f.set_editor_property('target_skeleton',sk); f.set_editor_property('parent_class',unreal.AnimInstance); a=new_asset(p,unreal.AnimBlueprint,f)
vars(a,'''
Speed float 0.0
Reach float 0.0
ReachTarget float 0.0
Lean float 22.0
''')
BEL.compile_blueprint(a); BT_inv(a)
write(a,'EventGraph','''(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (bind o (Animation|TryGetPawnOwner))
  (Utilities|IsValid o
    (:"Is Valid"
      (set Speed (Math|Vector|VectorLengthXY (Transformation|GetVelocity :self o)))
      (set Reach (Math|Interpolation|FInterpTo :Current $Reach :Target $ReachTarget :DeltaTime DeltaTimeX :InterpSpeed 4.0)))))''')
g=BT.get_graph(a,'AnimGraph')
if len(BT.find_nodes(g))<4:
    P=unreal.IntPoint; inf=BT._get_node_info; N=lambda t,x,y=0: BT.create_node(g,t,P(x,y))
    def pin(n,name,out=False): return next(q for q in (inf(n).output_pins if out else inf(n).input_pins) if q.name==name).pin_id
    root=BT.find_nodes(g)[0]
    bl=N("Animation|BlendSpaces|BlendspacePlayer'BS_Shambler'",-1800); sl=N("Animation|Montage|Slot'DefaultSlot'",-1500); tc=N('Animation|ConvertSpaces|LocalToComponent',-1250)
    sp=N('Animation|SkeletalControls|Transform(Modify)Bone',-1000); hd=N('Animation|SkeletalControls|Transform(Modify)Bone',-750,0); al=N('Animation|SkeletalControls|Transform(Modify)Bone',-500); ar=N('Animation|SkeletalControls|Transform(Modify)Bone',-250); tl=N('Animation|ConvertSpaces|ComponentToLocal',-50)
    for n in (root,bl,sl,tc,sp,tl): log('%s IN %s OUT %s'%(inf(n).type_id,[q.name for q in inf(n).input_pins],[q.name for q in inf(n).output_pins]))
    def bone(n,b,space='BCS_COMPONENT_SPACE'):
        s=n.get_editor_property('node'); br=unreal.BoneReference(); br.set_editor_property('bone_name',b); s.set_editor_property('bone_to_modify',br)
        s.set_editor_property('rotation_mode',unreal.BoneModificationMode.BMM_ADDITIVE); s.set_editor_property('rotation_space',getattr(unreal.BoneControlSpace,space)); n.set_editor_property('node',s)
    bone(sp,'spine_02'); bone(hd,'neck_01'); bone(al,'upperarm_l'); bone(ar,'upperarm_r')
    ch=[bl,sl,tc,sp,hd,al,ar,tl,root]
    def poseout(n): return next(q for q in inf(n).output_pins).pin_id
    def posein(n): return next(q for q in inf(n).input_pins if 'Pose' in q.name or q.name in('Source','Result')).pin_id
    for x,y in zip(ch,ch[1:]): BT.connect_pins(poseout(x),posein(y))
    gs=N('Variables|Default|GetSpeed',-2000,150); BT.connect_pins(inf(gs).output_pins[0].pin_id,next(q for q in inf(bl).input_pins if q.name in('X','Speed')).pin_id)
    BT.set_pin_value(pin(sp,'Rotation'),'0,0,24'); BT.set_pin_value(pin(hd,'Rotation'),'0,0,-12')
    for n in (al,ar):
        gr=N('Variables|Default|GetReach',-600,200); BT.connect_pins(inf(gr).output_pins[0].pin_id,pin(n,'Alpha'))
    BT.set_pin_value(pin(al,'Rotation'),'0,0,-65'); BT.set_pin_value(pin(ar,'Rotation'),'0,0,-65')
    BT.arrange_nodes([])if 0 else None
defaults(a); unreal.get_default_object(a.generated_class()).set_editor_property('root_motion_mode',unreal.RootMotionMode.IGNORE_ROOT_MOTION)
done(a)
