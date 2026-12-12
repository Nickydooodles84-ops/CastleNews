# Phase 4a: interactable base + children (shells), interaction component, inputs. Bodies are in p4_body.py (run after this).
I=G+'/Interact/'; HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; SM='/Script/Engine.StaticMeshComponent'
glow=ph_mat('MI_PH_Glint',(1.0,.72,.3,1),.5,9.0); ph_mat('MI_PH_Wood',(.16,.09,.045,1),.8); ph_mat('MI_PH_Pot',(.3,.13,.07,1),.7); ph_mat('MI_PH_Bone',(.55,.5,.38,1),.7); ph_mat('MI_PH_Cloth',(.25,.02,.03,1),.95); ph_mat('MI_PH_Black',(.004,.004,.004,1),1.0); ph_mat('MI_PH_Goose',(.75,.75,.7,1),.8); ph_mat('MI_PH_Aim',(1.0,.5,.15,1),.5,3.0)
cube=ph_mesh('SM_PH_Cube','/Engine/BasicShapes/Cube'); sph=ph_mesh('SM_PH_Sphere','/Engine/BasicShapes/Sphere'); cyl=ph_mesh('SM_PH_Cylinder','/Engine/BasicShapes/Cylinder')
b=load(I+'BP_InteractBase'); vars(b,'Enabled bool True\nNeedsHands bool False\nExtraReach float 0.0')
comp(b,unreal.SceneComponent,'Root'); comp(b,unreal.StaticMeshComponent,'Mesh','Root'); g=comp(b,unreal.StaticMeshComponent,'Glint','Root')
setprops(g,static_mesh=sph,relative_scale3d=unreal.Vector(.035,.035,.035),cast_shadow=False,visible=False); g.set_material(0,glow); g.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
defaults(b); log(funcs(b,'''
=== SetGlint | On:bool
  (Rendering|SetVisibility :self $Glint :bNewVisibility On)
'''));
# interface functions on the base: default behaviour, children override
for n,body in (('CanInteract','(fn CanInteract (Who)\n (return $Enabled))'),('Interact','(fn Interact (Who)\n (return false))')):
    try: write(b,n,body)
    except Exception as e: log('FAIL %s %s'%(n,e))
done(b)
c=bp(G+'/Player/BPC_Interaction','/Script/Engine.ActorComponent')
kids={'BP_TaskItem':'ItemId string "Goose"\nTaken bool False','BP_HideSpot':'ShowsSlats bool True\nOccupied bool False','BP_Throwable':'Thrown bool False\nNoiseRange float 1400.0\nNoiseLoudness float 1.0\nBreakSound /Script/Engine.SoundBase','BP_Door':'DoorId string "Kitchen"\nLocked bool False\nIsOpen bool False\nZombieProof bool False\nOpenYaw float 95.0\nCurYaw float 0.0\nTargetYaw float 0.0\nDoorSpeed float 170.0\nDoorNoise float 0.3\nZombieWait float 0.0\nZombieOpenSeconds float 1.6'}
for k,v in kids.items():
    x=bp(I+k,I+'BP_InteractBase'); vars(x,v); defaults(x)
    for f in ('Interact',)+(('CanInteract',) if k=='BP_Throwable' else ()):
        if f not in [str(q.get_name()) for q in BT.list_graphs(x)]:
            try: log('override %s.%s %s'%(k,f,BEL.add_function_override(x,f)))
            except Exception as e: log('override ERR %s'%e)
    BT_inv(x); done(x); log('%s graphs %s'%(k,[str(q.get_name()) for q in BT.list_graphs(x)]))
h=load(HERO); m=comp(h,c.generated_class(),'Interaction'); a=comp(h,unreal.StaticMeshComponent,'AimMarker')
setprops(a,static_mesh=cyl,relative_scale3d=unreal.Vector(.5,.5,.02),cast_shadow=False,visible=False,absolute_location=True,absolute_rotation=True,absolute_scale=True); a.set_material(0,load(G+'/Placeholder/MI_PH_Aim')); a.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); done(h)
for n in ('IA_Interact','IA_Shove','IA_Throw'): ia(n)
mapkeys(add=[('IA_Interact','E'),('IA_Interact','Gamepad_FaceButton_Bottom'),('IA_Shove','Q'),('IA_Shove','Gamepad_FaceButton_Left'),('IA_Throw','LeftMouseButton'),('IA_Throw','Gamepad_RightTrigger'),('IA_Jump','Gamepad_DPad_Up')],remove=[('IA_Jump','Gamepad_FaceButton_Bottom')])
find(h,'EventGraph','Equal(Object','AttachComponentToComponent','GetLocalRotation','MakeRotator','SetActorRotation','BreakRotator')
