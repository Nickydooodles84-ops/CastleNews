# Fake moonlight into the gallery, the first corridor after the throne room (user's request, 2026-12-18), the way g3_shafts lights the
# SUPERSEDED 2026-12-18: the user rejected these spots (light on the outside of the wall); moonlight is now the Moonlight directional light. Do not re-run.
# throne room and chapel: a narrow shadowed spot 500 cm outside each courtyard window (Gallery_Window_0/1/2, openings measured by
# q_winopen: 80 x 195 cm, z 880..1075, centres x -400 / 0 / 400 at y -600), all three parallel, falling about 30 degrees down onto the
# gallery floor so each window throws its own patch. The window frame casts the patch's edges.
# ARGS: [candelas] [beam], default 80 16 (300 blew the patches out to white). beam = volumetric scattering; only visible where there is volumetric fog.
import math
CD = float(ARGS[0]) if ARGS else 80.0; FOG = float(ARGS[1]) if len(ARGS) > 1 else 16.0
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
WZ, HW, HH = 978.0, 40.0, 98.0          # opening centre height, half width, half height
DROP = V(60, -320, 800 - WZ)            # window centre -> floor patch: in 320 cm, 60 cm east (slanted like a low moon), down to the floor
for i, cx in enumerate((-400, 0, 400)):
    n = 'Shaft_Gallery_%d' % i; win = V(cx, -600, WZ); d = DROP / DROP.length(); loc = win - d * 500
    rot = unreal.MathLibrary.find_look_at_rotation(loc, win); a = have.get(n)
    if not a: a = EA.spawn_actor_from_class(unreal.SpotLight, loc, rot); a.set_actor_label(n); a.set_folder_path('Atmosphere/Shafts')
    a.set_actor_location_and_rotation(loc, rot, False, True); c = a.spot_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    cone = math.degrees(math.atan(math.hypot(HW, HH) / 500)) + 1.5
    setprops(c, intensity_units=unreal.LightUnits.CANDELAS, intensity=CD, attenuation_radius=1400.0, light_color=unreal.Color(r=150, g=182, b=255, a=255),
             outer_cone_angle=cone, inner_cone_angle=cone * .6, cast_shadows=True, cast_volumetric_shadow=True, source_radius=4.0, volumetric_scattering_intensity=FOG)
    log('%s at %s aimed at window (%d, -600, %d), patch near (%d, %d, 800), cone %.1f, %d cd' % (n, [round(v) for v in loc.to_tuple()], cx, WZ, cx + 60, -920, cone, CD))
log('saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
