# Subtle moon shafts: narrow shadowed spots outside real windows, each aimed at one point of interest. The sky and courtyard stay black.
# Tune here: CD = brightness on surfaces, FOG = strength of the visible beam.
import math
CD=float(ARGS[0]) if ARGS else 260.0; FOG=float(ARGS[1]) if len(ARGS)>1 else 16.0
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
# name, window centre, target, half height of the opening, brightness scale (the throne room is already lit by braziers)
for n,win,tgt,hh,k in (('Shaft_Throne_King',(600,-2000,1015),(0,-1968,170),55,2.5),('Shaft_Throne_Door',(600,-1200,1015),(0,-1010,130),55,2.5),('Shaft_Chapel_Altar',(2000,600,605),(2050,0,150),75,1.2),('Shaft_Chapel_HidingPlace',(1600,600,605),(1760,-560,130),75,1.2)):
    w=V(*win); d=V(*tgt)-w; d=d/d.length(); loc=w-d*500; rot=unreal.MathLibrary.find_look_at_rotation(loc,w); a=have.get(n)
    if not a: a=EA.spawn_actor_from_class(unreal.SpotLight,loc,rot); a.set_actor_label(n); a.set_folder_path('Atmosphere/Shafts')
    a.set_actor_location_and_rotation(loc,rot,False,True); c=a.spot_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); cone=math.degrees(math.atan(math.hypot(45,hh)/500))+1.5
    setprops(c,intensity_units=unreal.LightUnits.CANDELAS,intensity=CD*k,attenuation_radius=2600.0,light_color=unreal.Color(r=150,g=182,b=255,a=255),outer_cone_angle=cone,inner_cone_angle=cone*.6,cast_shadows=True,cast_volumetric_shadow=True,source_radius=4.0,volumetric_scattering_intensity=FOG*(.5 if 'Chapel' in n else 1))
    log('%s from %s cone %.1f'%(n,[round(v) for v in loc.to_tuple()],cone))
log('saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
