# King placeholder: seated gold mannequin with a crown. Mesh, Anim BP and prop all live on BP_King. Run before p6_body.
V=unreal.Vector; M='/Game/Characters/Mannequins/'; R=lambda p=0,y=0,r=0: unreal.Rotator(roll=r,pitch=p,yaw=y)
ib=load(G+'/Interact/BP_InteractBase'); vars(ib,'ExtraReach float 0.0'); defaults(ib); done(ib)
p=G+'/NPC/ABP_King'
if 'fresh' in ARGS and EAL.does_asset_exist(p): EAL.delete_asset(p)
f=unreal.AnimBlueprintFactory(); f.set_editor_property('target_skeleton',load(M+'Meshes/SK_Mannequin')); f.set_editor_property('parent_class',unreal.AnimInstance); a=new_asset(p,unreal.AnimBlueprint,f)
vars(a,'Talking bool False\nNod float 0.0\nClock float 0.0'); BEL.compile_blueprint(a); BT_inv(a)
write(a,'EventGraph','''(event EventBlueprintUpdateAnimation (DeltaTimeX)
  (set Clock (+ $Clock DeltaTimeX))
  (set Nod (Math|Interpolation|FInterpTo :Current $Nod :Target (select $Talking (+ 0.5 (* 0.5 (Math|Trig|Sin(Radians) (* $Clock 7.0)))) 0.0) :DeltaTime DeltaTimeX :InterpSpeed 8.0)))''')
g=BT.get_graph(a,'AnimGraph'); P=unreal.IntPoint; inf=BT._get_node_info; N=lambda t,x,y=0: BT.create_node(g,t,P(x,y))
POSE={'spine_01':(0,0,-6),'thigh_l':(0,-8,-86),'thigh_r':(0,8,-86),'calf_l':(0,0,84),'calf_r':(0,0,84),'upperarm_l':(0,0,-22),'upperarm_r':(0,0,-22),'lowerarm_l':(0,0,-48),'lowerarm_r':(0,0,-48),'head':(0,0,12)}
if len(BT.find_nodes(g))<4:
    def pin(n,name): return next(q for q in inf(n).input_pins if q.name==name).pin_id
    root=BT.find_nodes(g)[0]; ch=[N("Animation|Sequences|Play'MM_Idle'",-2600),N('Animation|ConvertSpaces|LocalToComponent',-2400)]
    for i,(b,r) in enumerate(POSE.items()):
        n=N('Animation|SkeletalControls|Transform(Modify)Bone',-2200+i*210); s=n.get_editor_property('node'); br=unreal.BoneReference(); br.set_editor_property('bone_name',b); s.set_editor_property('bone_to_modify',br); s.set_editor_property('rotation_mode',unreal.BoneModificationMode.BMM_ADDITIVE); s.set_editor_property('rotation_space',unreal.BoneControlSpace.BCS_COMPONENT_SPACE); n.set_editor_property('node',s)
        if b=='head': gn=N('Variables|Default|GetNod',-300,200); BT.connect_pins(inf(gn).output_pins[0].pin_id,pin(n,'Alpha'))
        ch.append(n)
    ch+=[N('Animation|ConvertSpaces|ComponentToLocal',-60),root]
    for x,y in zip(ch,ch[1:]): BT.connect_pins(inf(x).output_pins[0].pin_id,next(q for q in inf(y).input_pins if 'Pose' in q.name or q.name in('Source','Result')).pin_id)
for n in BT.find_nodes(g):
    try: b=str(n.get_editor_property('node').get_editor_property('bone_to_modify').get_editor_property('bone_name'))
    except Exception: continue
    BT.set_pin_value(next(q for q in inf(n).input_pins if q.name=='Rotation').pin_id,'%g,%g,%g'%POSE[b])
done(a)
k=load(G+'/NPC/BP_King'); b=comp(k,unreal.SkeletalMeshComponent,'Body','Root'); setprops(b,skeletal_mesh_asset=load(M+'Meshes/SKM_Manny_Simple'),relative_location=V(0,0,-40),relative_rotation=R(0,-90,0)); b.set_anim_instance_class(a.generated_class()); b.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
for i in (0,1): b.set_material(i,load(G+'/Placeholder/MI_PH_King'))
gold=load(G+'/Placeholder/MI_PH_Gold'); ph_mesh('SM_PH_Cone','/Engine/BasicShapes/Cone')
import math
cr=comp(k,unreal.StaticMeshComponent,'Crown','Body'); setprops(cr,static_mesh=load(G+'/Placeholder/SM_PH_Cylinder'),attach_socket_name='head') if False else setprops(cr,static_mesh=load(G+'/Placeholder/SM_PH_Cylinder')); setprops(cr,relative_scale3d=V(.2,.2,.07)); cr.set_material(0,gold); cr.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
for i in range(6):
    t=comp(k,unreal.StaticMeshComponent,'CrownSpike%d'%i,'Crown'); an=i*math.pi/3; setprops(t,static_mesh=load(G+'/Placeholder/SM_PH_Cone'),relative_location=V(42*math.cos(an),42*math.sin(an),110),relative_scale3d=V(.22,.22,1.3)); t.set_material(0,gold); t.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
BEL.compile_blueprint(k); BT_inv(k)
write(k,'UserConstructionScript','''(fn ConstructionScript ()
  (Transformation|AttachComponentToComponent :self $Crown :Parent $Body :SocketName "head" :LocationRule "KeepRelative" :RotationRule "KeepRelative" :ScaleRule "KeepRelative"))''')
setprops(cr,relative_location=V(19,1,0),relative_rotation=R(-90,0,0))
log(funcs(k,'''
=== SetTalking | On:bool
  (bind an (Utilities|Casting|CastToABP_King :Object (Components|SkeletalMesh|GetAnimInstance :self $Body))
    (:then (Class|ABPKing|SetTalking :self an :Talking On)))
'''))
d=unreal.get_default_object(k.generated_class()); d.set_editor_property('ExtraReach',160.0)
gl=comp(k,unreal.StaticMeshComponent,'Glint'); setprops(gl,relative_location=V(55,0,95)); done(k)
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
for y in ():
    hit=unreal.SystemLibrary.line_trace_single(w,V(0,y,290),V(0,y,0),unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],unreal.DrawDebugTrace.NONE,True); log('%d %s'%(y,hit.to_tuple()[4].z if hit else None))
q=[x for x in EA.get_all_level_actors() if x.get_actor_label()=='King']
q=q[0] if q else EA.spawn_actor_from_class(k.generated_class(),V(0,-1968,60),R(0,90)); q.set_actor_label('King'); q.set_folder_path('NPC'); q.set_actor_location_and_rotation(V(0,-1968,60),R(0,90),False,True)
for n,loc,sc in (('Prop_Throne_Seat_PH',(0,-1965,82),(1.0,.55,.44)),('Prop_Throne_ArmL_PH',(-58,-1962,112),(.16,.6,1.04)),('Prop_Throne_ArmR_PH',(58,-1962,112),(.16,.6,1.04))):
    t=[x for x in EA.get_all_level_actors() if x.get_actor_label()==n]; t=t[0] if t else EA.spawn_actor_from_class(unreal.StaticMeshActor,V(*loc)); t.set_actor_label(n); t.set_folder_path('NPC'); t.set_actor_location(V(*loc),False,True); t.set_actor_scale3d(V(*sc)); t.static_mesh_component.set_static_mesh(load(G+'/Placeholder/SM_PH_Cube')); t.static_mesh_component.set_material(0,load(G+'/Placeholder/MI_PH_Wood'))
for x in EA.get_all_level_actors():
    if x.get_actor_label()=='Item_Goose': x.set_editor_property('PickSound',load(G+'/Audio/SFX_PH_Goose_Honk')); x.set_editor_property('PickNoise',.5)
log(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
