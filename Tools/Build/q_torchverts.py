# Read-only: /Game/Props/Torch/Torch vertex spread along Z (radius per 5 cm band), to find the head end.
m = load(ARGS[0] if ARGS else '/Game/Props/Torch/Torch')
md = unreal.StaticMeshEditorSubsystem if False else None
desc = m.get_static_mesh_description(0)
bands = {}
for i in range(desc.get_vertex_count()):
    p = desc.get_vertex_position(unreal.VertexID(i)); k = int((p.z + 100) // 5) * 5 - 100
    r = (p.x * p.x + p.y * p.y) ** .5; bands[k] = max(bands.get(k, 0), r)
log('BANDS ' + ' '.join('%d:%.1f' % (k, bands[k]) for k in sorted(bands)))
