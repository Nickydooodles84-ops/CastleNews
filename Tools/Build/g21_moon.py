# Moon back (user's request 2026-12-18): turns the moonlight (DirectionalLight, set up by g7_sky) and the night sky sphere (stars + moon)
# back on after g11_dark switched them off, at ARGS[0] lux (default 0.1). Sky light and window shafts stay off. Saves L_Greybox_Slice.
# g11_dark switches them off again: run this after it.
LUX=float(ARGS[0]) if ARGS else 0.1
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice','open L_Greybox_Slice first'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
for n in ('DirectionalLight','SkySphere_Night'):
    a=have[n]; a.set_editor_property('hidden',False)
    for c in a.get_components_by_class(unreal.SceneComponent): c.set_editor_property('visible',True)
d=have['DirectionalLight'].light_component; d.set_editor_property('affects_world',True); d.set_editor_property('intensity',LUX)
s=have['SkySphere_Night'].static_mesh_component
log('moon %.3f lux affects_world %s colour %s rot %s; sky sphere visible %s collision %s'%(d.intensity,d.get_editor_property('affects_world'),d.get_editor_property('light_color'),have['DirectionalLight'].get_actor_rotation(),s.is_visible(),s.get_collision_enabled()))
log('level saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
