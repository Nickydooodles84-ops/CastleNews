# Phase 8c: L_MainMenu, the settings rig in both levels, and the boot map. Reopens the game level at the end.
LES=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; R=lambda p,y: unreal.Rotator(roll=0,pitch=p,yaw=y)
GAME=G+'/Maps/L_Greybox_Slice'; MM=G+'/Maps/L_MainMenu'; P=G+'/Placeholder/'
dirty=[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
assert not dirty, 'unsaved level changes, not switching level: %s'%dirty
def rig():
    if not [a for a in EA.get_all_level_actors() if a.get_actor_label()=='SettingsRig']:
        a=EA.spawn_actor_from_class(load(G+'/Core/BP_SettingsRig').generated_class(),V(0,0,0)); a.set_actor_label('SettingsRig'); a.set_folder_path('Gameplay')
def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world().get_name()=='L_Greybox_Slice', world().get_name()
rig(); log('game level saved %s'%LES.save_current_level())
src={a.get_actor_label():a for a in EA.get_all_level_actors()}
def look(label):
    a=src.get(label); c=a.get_component_by_class(unreal.StaticMeshComponent) if a else None; return (c.static_mesh.get_path_name(),c.get_material(0).get_path_name()) if c else None
braz=look('Prop_Brazier_00'); ppv=src['PPV_NightExposure'].settings; log('brazier %s'%(braz,))
del src
ok=LES.load_level(MM) if EAL.does_asset_exist(MM) else LES.new_level(MM); log('menu level %s %s'%(ok,world().get_name()))
assert world().get_name()=='L_MainMenu'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
def put(n,c,loc,rot=None):
    a=have.get(n)
    if not a: a=EA.spawn_actor_from_class(c,V(*loc),rot or R(0,0)); a.set_actor_label(n); have[n]=a
    a.set_actor_location_and_rotation(V(*loc),rot or R(0,0),False,True); return a
stone=ph_mat('MI_PH_MenuStone',(.2,.18,.16,1),.9); CUBE='/Engine/BasicShapes/Cube'
def box(n,loc,sc,mesh=CUBE,mat=None): a=put(n,unreal.StaticMeshActor,loc); c=a.static_mesh_component; c.set_static_mesh(load(mesh)); c.set_material(0,mat or stone); a.set_actor_scale3d(V(*sc)); return a
box('Floor',(600,0,-10),(20,14,.2)); box('BackWall',(1300,0,250),(.4,14,5.4)); box('Ceiling',(600,0,520),(20,14,.2)); box('WallL',(600,-700,250),(20,.4,5.4)); box('WallR',(600,700,250),(20,.4,5.4))
for i,(x,y) in enumerate(((500,-420),(500,620),(900,-420),(900,620))): box('Pillar_%d'%i,(x,y,250),(.7,.7,5.2))
box('Dais',(1080,180,12),(3.4,4,.3)); box('Dais2',(1130,180,34),(2.4,3,.3))
gold=load(P+'MI_PH_Gold'); box('ThroneSeat',(1150,180,80),(.8,.9,.7),mat=gold); box('ThroneBack',(1200,180,180),(.2,1.0,2.4),mat=gold)
for i,y in enumerate((-40,400)):
    box('Brazier_%d'%i,(940,y,50),(.5,.5,1.0),braz[0] if braz else CUBE,load(braz[1]) if braz else None)
    f=put('Fire_%d'%i,unreal.NiagaraActor,(940,y,152)); f.niagara_component.set_asset(load(P+'NS_PH_Fire')); f.set_actor_scale3d(V(2.2,2.2,1.6))
    l=put('FireLight_%d'%i,unreal.PointLight,(940,y,210)); c=l.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); setprops(c,intensity_units=unreal.LightUnits.CANDELAS,intensity=14.0,attenuation_radius=1100.0,light_color=unreal.Color(r=255,g=130,b=45,a=255),cast_shadows=True,source_radius=10.0,volumetric_scattering_intensity=1.5)
f=put('Fog',unreal.ExponentialHeightFog,(0,0,0)); setprops(f.component,fog_density=.05,fog_height_falloff=.2,enable_volumetric_fog=True,volumetric_fog_distance=3000.0,volumetric_fog_extinction_scale=1.2,volumetric_fog_scattering_distribution=.35)
d=put('Dust',unreal.NiagaraActor,(700,150,180)); d.niagara_component.set_asset(load(P+'NS_PH_Dust'))
v=put('PPV_Menu',unreal.PostProcessVolume,(0,0,0)); v.set_editor_property('unbound',True); v.settings=ppv
cam=put('MenuCamera',unreal.CameraActor,(60,-120,150),R(-1,9)); cam.set_editor_property('auto_activate_for_player',unreal.AutoReceiveInput.PLAYER0); cam.camera_component.set_editor_property('constrain_aspect_ratio',False); cam.camera_component.set_editor_property('field_of_view',75.0)
s=put('Ambience',unreal.AmbientSound,(0,0,100)); setprops(s.audio_component,sound=load(G+'/Audio/SFX_PH_Amb_Throne'),allow_spatialization=False,volume_multiplier=.6)
world().get_world_settings().set_editor_property('default_game_mode',load(G+'/Core/BP_MenuGameMode').generated_class())
rig(); log('menu saved %s'%LES.save_current_level())
cam=v=f=l=s=d=c=None; have.clear()
log('back %s'%LES.load_level(GAME)); log(world().get_name())
