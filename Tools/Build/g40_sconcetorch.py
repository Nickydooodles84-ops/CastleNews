# Wall sconces get the real torch too (user, 2026-12-20). BP_Sconce's 'Stick' (SM_Torch, leaning 20 deg off the wall) becomes
# /Game/Props/Torch/Torch, placed like the hand torch in g39_torchmesh: the new mesh is centred, so the stick moves OFF (12) cm along its
# own up axis (bottom stays in the ring), and Flame and SconceLight move SHIFT (-9) cm along that axis, keeping their place over the head.
# BP_Sconce_Interior is a child and follows. Originals are kept in Saved/sconce_torch.json so re-runs do not drift. ARGS: 'old' = back.
import json, os
OLD = 'old' in ARGS; OFF, SHIFT = (0.0, 0.0) if OLD else (12.0, -9.0)
KEEP = 'D:/UnrealProjects/CastleNews/CastleNews/Saved/sconce_torch.json'
s = load(G + '/Interact/BP_Sconce')
st = comp(s, unreal.StaticMeshComponent, 'Stick'); fl = comp(s, unreal.NiagaraComponent, 'Flame'); li = comp(s, unreal.PointLightComponent, 'SconceLight')
loc = lambda c: c.get_editor_property('relative_location')
if not os.path.exists(KEEP):
    json.dump({n: list(loc(c).to_tuple()) for n, c in (('Stick', st), ('Flame', fl), ('SconceLight', li))}, open(KEEP, 'w'))
o = {k: unreal.Vector(*v) for k, v in json.load(open(KEEP)).items()}
up = unreal.MathLibrary.get_up_vector(st.get_editor_property('relative_rotation'))
log('stick was %s at %s rot %s, up %s' % (st.get_editor_property('static_mesh').get_name(), loc(st), st.get_editor_property('relative_rotation'), up))
st.set_editor_property('static_mesh', load(G + '/Player/Torch/SM_Torch' if OLD else '/Game/Props/Torch/Torch')); st.set_editor_property('override_materials', [])
st.set_editor_property('relative_location', o['Stick'] + up * OFF)
fl.set_editor_property('relative_location', o['Flame'] + up * SHIFT); li.set_editor_property('relative_location', o['SconceLight'] + up * SHIFT)
log('stick now %s at %s; flame %s light %s' % (st.get_editor_property('static_mesh').get_name(), loc(st), loc(fl), loc(li)))
done(s, load(G + '/Interact/BP_Sconce_Interior'))
# placed sconces that override these components would not follow: report any
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); odd = []
for a in EA.get_all_level_actors():
    if 'Sconce' not in a.get_class().get_name(): continue
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if c.get_name() == 'Stick' and c.static_mesh != st.get_editor_property('static_mesh'): odd.append(a.get_actor_label())
log('placed sconces not showing the new stick: %s' % odd)
