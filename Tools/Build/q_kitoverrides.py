# Read-only: in the open level, which override materials the actors using the 8 brick kit meshes carry (counts per mesh / material).
K = {'SM_Wall_4m', 'SM_Wall_Door_4m', 'SM_Wall_Window_4m', 'SM_Wall_Lancet_4m', 'SM_Tower_Round_Crenel', 'SM_Tower_Round_Cone', 'SM_Tower_Spiral', 'SM_BellTower_Chapel'}
cnt = {}; ex = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        m = c.get_editor_property('static_mesh')
        if not m or m.get_name() not in K: continue
        ov = tuple((x.get_name() if x else None) for x in c.get_editor_property('override_materials'))
        k = (m.get_name(), ov); cnt[k] = cnt.get(k, 0) + 1; ex.setdefault(k, a.get_actor_label())
for k in sorted(cnt): log('%s overrides %s: %d (e.g. %s)' % (k[0], list(k[1]), cnt[k], ex[k]))
