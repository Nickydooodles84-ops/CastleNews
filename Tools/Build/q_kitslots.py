# Read-only: material slots (slot name -> assigned material path), triangle count and collision flag of greybox kit meshes. ARGS: [mesh names]
N = ARGS or ['SM_Wall_4m', 'SM_Wall_Door_4m', 'SM_Wall_Window_4m', 'SM_Wall_Lancet_4m', 'SM_Tower_Round_Crenel', 'SM_Tower_Round_Cone', 'SM_Tower_Spiral', 'SM_BellTower_Chapel']
for n in N:
    a = load(G + '/Greybox/Kit/' + n)
    log('%s tri %d flag %s: %s' % (n, a.get_num_triangles(0), a.get_editor_property('body_setup').get_editor_property('collision_trace_flag'),
        [(str(s.material_slot_name), s.material_interface.get_path_name().split('.')[0] if s.material_interface else None) for s in a.static_materials]))
