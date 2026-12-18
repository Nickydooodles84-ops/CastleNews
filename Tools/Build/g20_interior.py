# Throne room too bright (user, 2026-12-18). Measured first with q_thronebright in PIE (game view at the spawn, exposure locked at 1.5 by
# PPV_NightExposure): the four braziers are ~85% of the light there, PL_Brazier_00 (1.6 m from the spawn) alone about half; hero torch and
# the sky's exposure override make no difference; there are no sconces inside the throne room.
# ARGS: any of
#   sconce      - BP_Sconce_Interior: child of BP_Sconce (same flame, interaction and refill) whose SconceLight is set by its own instance-editable
#                 LightLumens / LightRadius (defaults 2 lm, 300 cm; the outdoor/corridor BP_Sconce stays 5 lm / 400 cm). Places nothing.
#   swap=A,B    - replaces these placed Sconce_* actors with BP_Sconce_Interior (same label, transform and FillTo), saves the level.
#   brazier[=lm/cm] - dimmer throne-room braziers: every PL_Brazier_* to lm / cm (default 250 / 600; now 1500 / 840). Saves the level.
#                 Applied 2026-12-18 at the default 250 / 600 (user confirmed).
DO = {a.split('=')[0]: (a.split('=')[1] if '=' in a else '') for a in ARGS} or {'sconce': ''}
LM, R = 2.0, 300.0
P = G + '/Interact/BP_Sconce_Interior'
if 'sconce' in DO:
    b = bp(P, G + '/Interact/BP_Sconce'); vars(b, 'LightLumens float %s\nLightRadius float %s' % (LM, R))
    write(b, 'UserConstructionScript', '''(fn ConstructionScript ()
  (Rendering|Components|Light|SetIntensity :self $SconceLight :NewIntensity $LightLumens)
  (Rendering|Lighting|SetAttenuationRadius :self $SconceLight :NewRadius $LightRadius))''')
    BEL.compile_blueprint(b); d = unreal.get_default_object(b.generated_class())
    for k, v in (('LightLumens', LM), ('LightRadius', R)): d.set_editor_property(k, v)
    done(b); log('BP_Sconce_Interior: LightLumens %.1f lm, LightRadius %d cm' % (d.get_editor_property('LightLumens'), d.get_editor_property('LightRadius')))
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if 'swap' in DO or 'brazier' in DO:
    assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
    have = {a.get_actor_label(): a for a in EA.get_all_level_actors()}
if 'swap' in DO:
    cl = load(P).generated_class()
    for n in [n for n in DO['swap'].split(',') if n]:
        a = have[n]; t = a.get_actor_transform(); fill = a.get_editor_property('FillTo'); folder = a.get_folder_path()
        EA.destroy_actor(a); s = EA.spawn_actor_from_class(cl, t.translation, t.rotation.rotator()); s.set_actor_label(n); s.set_folder_path(str(folder)); s.set_editor_property('FillTo', fill)
        log('%s -> BP_Sconce_Interior at %s, FillTo %.2f' % (n, [round(v) for v in t.translation.to_tuple()], fill))
if 'brazier' in DO:
    v = (DO['brazier'] or '250/600').split('/')
    for n, a in sorted(have.items()):
        if n.startswith('PL_Brazier_'):
            c = a.light_component; log('%s %.0f lm r %d -> %s lm r %s' % (n, c.intensity, c.attenuation_radius, v[0], v[1]))
            c.set_editor_property('intensity', float(v[0])); c.set_editor_property('attenuation_radius', float(v[1]))
if 'swap' in DO or 'brazier' in DO: log('level saved %s' % LES.save_current_level())
