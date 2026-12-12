# Editor viewport photo: ARGS x y z tx ty tz name
a=[float(x) for x in ARGS[:6]]; L=unreal.Vector(*a[:3]); Tg=unreal.Vector(*a[3:]); unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(L,unreal.MathLibrary.find_look_at_rotation(L,Tg)); unreal.AutomationLibrary.take_high_res_screenshot(1280,720,ARGS[6]+'.png')
