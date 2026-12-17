# Seals the ground under the throne tower and NE stair tower: placeholder earth (SM_PH_Cube, GB_Earth) as a closed box round the dungeon, the
# tunnel and the stair tower's foot - a floor slab, four sides and ground-level caps outside the castle footprint (the castle floats in the
# void, so without caps the sky shows through the tower foot's openings). Caps stop 300 cm from the tower centre (its inner wall face), so the
# stairwell stays open. Everything sits below z -2, under or inside the ground floors (bottoms at -20), so nothing is coplanar.
# No collision change (they block), no navigation. Folder Greybox/Earth. Safe to re-run (it replaces Earth_* actors). Open L_Greybox_Slice.
import math
EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V = unreal.Vector
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'L_Greybox_Slice'
MP = G + '/Greybox/Materials/GB_Earth'
if not EAL.does_asset_exist(MP):
    ph_mat('GB_Earth', (.045, .036, .028, 1), .97); EAL.rename_asset(G + '/Placeholder/GB_Earth', MP)
mat = load(MP); cube = load(G + '/Placeholder/SM_PH_Cube'); b = cube.get_bounding_box(); log('cube %s..%s' % (b.min.to_tuple(), b.max.to_tuple()))
old = [a for a in EA.get_all_level_actors() if a.get_actor_label().startswith('Earth_')]; EA.destroy_actors(old); old = None
X0, X1, Y0, Y1, ZB, ZT = -700.0, 1400.0, -2300.0, -600.0, -1000.0, -22.0; T = 60.0   # inner box of the shell and wall thickness
CX, CY, RI = 1000.0, -1000.0, 300.0                                                    # stair tower centre, inner wall radius
boxes = [('Floor', X0 - T, X1 + T, Y0 - T, Y1 + T, ZB, -840.0),                         # stair foot is at -825, room floors' undersides at -820
         ('Side_W', X0 - T, X0, Y0 - T, Y1 + T, ZB, ZT), ('Side_E', X1, X1 + T, Y0 - T, Y1 + T, ZB, ZT),
         ('Side_N', X0, X1, Y0 - T, Y0, ZB, ZT), ('Side_S', X0, X1, Y1, Y1 + T, ZB, ZT)]
CT, CB = -2.0, -22.0                                                                    # caps: top just below the ground
boxes += [('Cap_N', X0, X1, Y0, -2225.0, CB, CT), ('Cap_W', X0, -625.0, -2225.0, -1000.0, CB, CT), ('Cap_E1', 625.0, X1, -2225.0, CY - 330, CB, CT),
          ('Cap_E2', CX + 330, X1, CY - 330, Y1, CB, CT), ('Cap_E3', 625.0, CX - 330, CY - 330, CY, CB, CT), ('Cap_E4', CX, CX + 330, CY + 330, Y1, CB, CT)]
# round the tower, the three quarters outside the courtyard: 30 cm strips from the tower's inner face out to its outer square (330)
for q, (sx, sy) in (('NW', (-1, -1)), ('NE', (1, -1)), ('SE', (1, 1))):
    for i in range(11):
        lo, hi = i * 30.0, min(330.0, (i + 1) * 30.0); y0 = math.sqrt(max(0.0, RI * RI - lo * lo))   # nearest corner (lo, y0) is on the inner face
        if y0 >= 330: continue
        xs = sorted((CX + sx * lo, CX + sx * hi)); ys = sorted((CY + sy * y0, CY + sy * 330.0))
        if sy > 0: ys[1] = min(ys[1], Y1)
        boxes.append(('Cap_T%s%02d' % (q, i), xs[0], xs[1], ys[0], ys[1], CB, CT))
for n, x0, x1, y0, y1, z0, z1 in boxes:
    c = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); a = EA.spawn_actor_from_class(unreal.StaticMeshActor, c); a.set_actor_label('Earth_' + n, False); a.set_folder_path('Greybox/Earth')
    m = a.static_mesh_component; m.set_static_mesh(cube); a.set_actor_scale3d(V((x1 - x0) / 100, (y1 - y0) / 100, (z1 - z0) / 100)); m.set_material(0, mat)
    m.set_editor_property('can_ever_affect_navigation', False)
log('earth boxes %d' % len(boxes))
o = [a for a in EA.get_all_level_actors() if a.get_actor_label() == 'Earth_Floor'][0].get_actor_bounds(False); log('floor bounds %s %s' % (o[0].to_tuple(), o[1].to_tuple()))
log('saved %s' % unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
