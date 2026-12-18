# More thunder and lightning: Ultra_Dynamic_Weather (level actor). Every 60/LightningFlashFrequency s (±randomization) it attempts a flash
# (GlobalLightningInternal) with a random threshold of 5-10, and the flash only fires if Thunder/Lightning is above it: so Thunder/Lightning
# 10 = every attempt flashes, 6 = one in five (6 a minute at 28; that is why it looked weaker), below 5 = none. Thunder/Lightning also sets
# how bright and close strikes are and how loud the thunder is. Measured with t_flashcount: 28 at 10 -> 31 flashes a minute.
# Needs L_Greybox_Slice open (g_openslice). ARGS: [frequency] [intensity] (defaults 28 and 10; were 14 and the preset's 2.2).
F = float(ARGS[0]) if ARGS else 28.0; I = float(ARGS[1]) if len(ARGS) > 1 else 10.0
cl = load('/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather').generated_class()
n = 0
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class() != cl: continue
    n += 1
    old = a.get_editor_property('LightningFlashFrequency'); a.modify(); a.set_editor_property('LightningFlashFrequency', F)
    tl = a.get_editor_property('ThunderAndLightning')
    log('%s: LightningFlashFrequency %.0f -> %.0f' % (a.get_actor_label(), old, F))
    oi = a.get_editor_property('ThunderAndLightning'); a.set_editor_property('ThunderAndLightningManualOverride', True); a.set_editor_property('ThunderAndLightning', I)
    log('  ThunderAndLightning %.2f -> %.1f (manual override on)' % (oi, I))
assert n, "no Ultra_Dynamic_Weather in the open level (open L_Greybox_Slice: g_openslice)"
log("saved %s" % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
