# Greybox v2: moves markers and gameplay to the new layout. Run after any of p3_level, p4_level, p5_level, p7_level, p8_readable (they hold v1 positions).
import json
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); V=unreal.Vector; R=lambda y: unreal.Rotator(roll=0,pitch=0,yaw=y)
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}; CZ=-300
def at(n,x=None,y=None,z=None):
    a=have[n]; p=a.get_actor_location(); q=V(p.x if x is None else x,p.y if y is None else y,p.z if z is None else z)
    if (q-p).length()>.5: a.set_actor_location(q,False,True); log('%s %s -> %s'%(n,[round(v) for v in p.to_tuple()],[round(v) for v in q.to_tuple()]))
# markers. PlayerStart stays beside the carpet: its layout spot (0,-1200) would start the hero against the banquet table
for m in json.load(open('E:/BLEM/CastleNews/EXPORT/Greybox/layout.json'))['markers']:
    if m['name']!='PlayerStart': at(m['name'],*m['location_cm'])
# the cellar is 3 m down
at('Door_Cellar',z=CZ); at('Checkpoint_Cellar',z=CZ); at('Ambience_Cellar',z=CZ); at('Cam_Cellar',z=200+CZ); at('PL_Accent_CellarGrate',z=370+CZ); at('Item_Shoe',z=6+CZ)
at('Shambler_Cellar',z=92+CZ); at('Shambler_Cellar2',380,1850,92+CZ); at('Throw_Bone_08',z=16+CZ); at('Throw_Pot_09',500,1810,16+CZ)
at('Hide_Cupboard_Cellar',-530,1395,CZ)                # was inside the new barrel stack
at('Item_Candle',z=142); at('PL_Accent_Altar',z=200)   # altar is on a step
# pieces that the new props or the stairwell now cover
at('Hide_Table_Courtyard',400,900,0); at('Hide_Cupboard_Kitchen',-1480,525,0); at('Throw_Pot_04',-1110,-400); at('Throw_Pot_07',1950,-530)
dx=1760-have['Hide_Tapestry_Chapel'].get_actor_location().x; at('Hide_Tapestry_Chapel',1760)
for n,a in have.items():
    if n.startswith('Deco_Tapestry_Chapel') and abs(dx)>.5: at(n,a.get_actor_location().x+dx)
PATHS={'Patrol_Courtyard_B':(0,[(700,-200),(750,450),(540,620),(100,480),(-250,450),(100,150)]),'Patrol_Chapel':(0,[(1900,-480),(1740,-300),(1740,0),(1250,0),(1740,60),(1740,430)]),
 'Patrol_Cellar_A':(CZ,[(-300,1250),(-270,1780),(0,1900),(100,1400)]),'Patrol_Cellar_B':(CZ,[(380,1400),(380,1850),(100,1650)])}
for n,(z,pts) in PATHS.items():
    a=have[n]; a.set_actor_location(V(pts[0][0],pts[0][1],z+10),False,True); a.set_editor_property('Points',[V(x-pts[0][0],y-pts[0][1],0) for x,y in pts])
    s=a.get_component_by_class(unreal.SplineComponent); log('%s %s'%(n,[tuple(round(v) for v in s.get_location_at_spline_point(i,unreal.SplineCoordinateSpace.WORLD).to_tuple()) for i in range(s.get_number_of_spline_points())]))
# the courtyard's sound zone has to reach down the stairwell (component edit last: moving variables re-runs construction)
b=have['Ambience_Courtyard'].get_component_by_class(unreal.BoxComponent); b.set_editor_property('relative_location',V(0,0,240)); b.set_editor_property('box_extent',V(940,940,580))
# Invisible ramp along the step edges. Only characters and the navmesh see it: the steps rise 50 cm over two treads, which Recast rejects (limit 35)
import math
y0,z0,y1,z1=604.0,0.0,952.0,-300.0; ln=math.hypot(y1-y0,z1-z0); up=V(0,(z0-z1)/ln,(y1-y0)/ln); mid=V(0,(y0+y1)/2,(z0+z1)/2)-up*10
a=have.get('Ramp_CellarStairs')
if not a: a=EA.spawn_actor_from_class(unreal.StaticMeshActor,mid); a.set_actor_label('Ramp_CellarStairs'); a.set_folder_path('AI')
a.set_actor_location_and_rotation(mid,unreal.Rotator(roll=0,pitch=-math.degrees(math.atan2(z0-z1,y1-y0)),yaw=90),False,True); a.set_actor_scale3d(V(ln/100,3.84,.2)); c=a.static_mesh_component; c.set_static_mesh(load(G+'/Placeholder/SM_PH_Cube'))
c.set_collision_profile_name('Custom'); c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS); c.set_collision_object_type(unreal.CollisionChannel.ECC_WORLD_STATIC); c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE); c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN,unreal.CollisionResponseType.ECR_BLOCK)
c.set_editor_property('can_ever_affect_navigation',True); c.set_editor_property('visible',False); c.set_editor_property('cast_shadow',False); a.set_editor_property('hidden',True)
log('ramp forward %s up %s'%(a.get_actor_forward_vector().to_tuple(),a.get_actor_up_vector().to_tuple()))
# navmesh: -350 to 400. Every floor is below 60 cm, so going higher would only bake the tops of walls and the kitchen roof
n=have['Nav_NoThroneRoom']; n.set_actor_location(V(0,645,25),False,True); n.set_actor_scale3d(V(22.6,16.1,3.75))   # only takes effect after a level reload: run g2_nav next
exec(open('D:/UnrealProjects/CastleNews/CastleNews/Tools/Build/cam_layout.py',encoding='utf8').read().replace("unreal.log('CL7 ' + s)","print('CN| '+str(s))"))
unreal.SystemLibrary.execute_console_command(None,'RebuildNavigation'); print('CN| nav rebuild asked'); print('CN| saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
