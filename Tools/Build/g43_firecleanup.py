# Delete leftover fire actors (user, 2026-12-20): FX_Brazier_00 (Niagara-only fire stacked on Fire_Throne_00), FX_Hearth_Fire
# (overlapping Fire_Kitchen) and the stray BP_Brazier at z -4857 under the map. Saves the level.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); gone = []
for a in EA.get_all_level_actors():
    l = a.get_actor_label()
    if l in ('FX_Brazier_00', 'FX_Hearth_Fire') or (l == 'BP_Brazier' and a.get_actor_location().z < -4000):
        log('delete %s %s at %s' % (l, a.get_class().get_name(), [round(x) for x in a.get_actor_location().to_tuple()]))
        gone.append(a)
for a in gone: EA.destroy_actor(a)
log('deleted %d; level saved %s' % (len(gone), unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()))
