# Player camera only: sets CameraBoom/FollowCamera on the hero. Safe to re-run. ARGS: [arm length] [side offset] [fov]. Keep p1_player.py line 99-100 in step.
HERO='/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter'; h=load(HERO); arm=comp(h,unreal.SpringArmComponent,'CameraBoom'); cam=comp(h,unreal.CameraComponent,'FollowCamera')
if len(ARGS)>0: arm.set_editor_property('target_arm_length',float(ARGS[0]))
if len(ARGS)>1: arm.set_editor_property('socket_offset',unreal.Vector(0,float(ARGS[1]),0))
if len(ARGS)>2: cam.set_editor_property('field_of_view',float(ARGS[2]))
done(h); log('camera arm %.0f side %.0f fov %.0f'%(arm.target_arm_length,arm.socket_offset.y,cam.field_of_view))
