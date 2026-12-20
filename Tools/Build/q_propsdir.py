# (was briefly named q_props; renamed so the furniture query keeps its name)
# Read-only: every asset under /Game/Props (loaded or not, saved or not) with class, and for meshes bounds, sockets and material slots.
AR = unreal.AssetRegistryHelpers.get_asset_registry()
for d in AR.get_assets_by_path('/Game/Props', recursive=True, include_only_on_disk_assets=False):
    s = '%s %s' % (d.package_name, d.asset_class_path.asset_name)
    o = unreal.load_asset(str(d.package_name))
    if isinstance(o, unreal.StaticMesh):
        b = o.get_bounding_box(); s += ' bounds %s..%s slots %s' % ([round(x) for x in b.min.to_tuple()], [round(x) for x in b.max.to_tuple()], [(str(m.material_slot_name), m.material_interface.get_path_name() if m.material_interface else None) for m in o.static_materials])
    if isinstance(o, unreal.Texture2D): s += ' %dx%d' % (o.blueprint_get_size_x(), o.blueprint_get_size_y())
    log('PROP ' + s)
