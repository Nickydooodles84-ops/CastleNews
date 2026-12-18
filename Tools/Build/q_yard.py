# Read-only: what stands in the courtyard (x/y -1000..1000, below z 400): label, class, folder, bounds; every placed BP_Throwable with its
# look and noise settings; candidate meshes for new throwable variants; the placeholder materials and the audio. ARGS: none.
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sorted(EA.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    o, e = a.get_actor_bounds(False)
    if -1100 < o.x < 1100 and -1100 < o.y < 1100 and o.z - e.z < 400 and max(e.x, e.y) < 900:
        log('YARD %-28s %-26s %-22s c(%d,%d,%d) e(%d,%d,%d)' % (a.get_actor_label(), a.get_class().get_name(), a.get_folder_path(), o.x, o.y, o.z, e.x, e.y, e.z))
for a in EA.get_all_level_actors():
    if a.get_class().get_name() == 'BP_Throwable_C':
        m = [c for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == 'Mesh'][0]; l = a.get_actor_location()
        log('THROW %-18s (%d,%d,%d) %s %s scale %s breaks %s lure %s prompt %r break %s land %s' % (a.get_actor_label(), l.x, l.y, l.z, m.static_mesh.get_name() if m.static_mesh else None,
            m.get_material(0).get_name() if m.get_material(0) else None, [round(v, 2) for v in m.relative_scale3d.to_tuple()], a.get_editor_property('Breaks'), a.get_editor_property('LureRange'),
            str(a.get_editor_property('Prompt')), (a.get_editor_property('BreakSound') or unreal.Object()).get_name(), (a.get_editor_property('LandSound') or unreal.Object()).get_name()))
for p in EAL.list_assets('/Game', True, False):
    n = p.split('.')[-1].lower()
    if any(k in n for k in ('barrel', 'pot', 'bottle', 'jug', 'rock', 'stone', 'turnip', 'apple', 'cabbage', 'mug', 'cup', 'bucket', 'crate', 'sack', 'skull', 'brick')) and '/UltraDynamicSky' not in p:
        d = EAL.find_asset_data(p)
        if str(d.asset_class_path.asset_name) == 'StaticMesh': log('MESH %s' % p.split('.')[0])
log('MATS %s' % [p.split('.')[-1] for p in EAL.list_assets(G + '/Placeholder', False, False) if '.MI_' in p])
log('AUDIO %s' % [p.split('.')[-1] for p in EAL.list_assets(G + '/Audio', True, False) if p.split('.')[-1].startswith('SFX')])
