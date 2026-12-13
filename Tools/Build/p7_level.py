# Phase 7b: lighting, fog, fire/embers and ambience zones in the level. Safe to re-run: actors are found by label.
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; R=lambda p,y: unreal.Rotator(roll=0,pitch=p,yaw=y); A=lambda n: load(G+'/Audio/SFX_PH_'+n)
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
def put(name,c,loc,rot=None,folder='Atmosphere'):
    a=have.get(name)
    if not a: a=EA.spawn_actor_from_class(c,V(*loc),rot or R(0,0)); a.set_actor_label(name); a.set_folder_path(folder); have[name]=a
    a.set_actor_location_and_rotation(V(*loc),rot or R(0,0),False,True); return a
# moon: comes in low through the chapel windows (+X wall) and rakes across the courtyard
d=have['DirectionalLight']; d.set_actor_rotation(R(-32,160),True); setprops(d.light_component,intensity=1.8,volumetric_scattering_intensity=5.0)
setprops(have['SkyLight'].light_component,intensity=1.6)
f=have['ExponentialHeightFog']; f.set_actor_location(V(0,0,0),False,True); setprops(f.component,fog_density=.05,fog_height_falloff=.2,enable_volumetric_fog=True,volumetric_fog_distance=3500.0,volumetric_fog_extinction_scale=1.2,volumetric_fog_scattering_distribution=.35)
p=have['PPV_NightExposure']; s=p.settings; setprops(s,override_vignette_intensity=True,vignette_intensity=.5,override_auto_exposure_max_brightness=True,auto_exposure_max_brightness=3.0); p.settings=s
# faint landmarks so a room still reads with the torch out: name, location, candelas, radius, colour, shadows
for n,loc,cd,rad,col,sh in (('PL_Accent_Hearth',(-2000,0,75),16.0,1100,(255,95,30),True),('PL_Accent_Altar',(1990,70,170),4.0,800,(255,160,80),False),('PL_Accent_CellarGrate',(0,1600,370),11.0,950,(120,170,190),False),('PL_Accent_KitchenDoor',(-940,160,230),2.5,500,(255,140,60),False)):
    a=put(n,unreal.PointLight,loc,folder='Atmosphere/Lights'); c=a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE)
    setprops(c,intensity_units=unreal.LightUnits.CANDELAS,intensity=cd,attenuation_radius=float(rad),light_color=unreal.Color(r=col[0],g=col[1],b=col[2],a=255),cast_shadows=sh,source_radius=10.0,volumetric_scattering_intensity=1.5)
def fx(n,asset,loc,sc):
    a=put(n,unreal.NiagaraActor,loc,folder='Atmosphere/FX'); a.niagara_component.set_asset(load(G+'/Placeholder/'+asset)); a.set_actor_scale3d(V(*sc))
for i in ('00','01','10','11'): o=have['Prop_Brazier_'+i].get_actor_bounds(False)[0]; fx('FX_Brazier_'+i,'NS_PH_Fire',(o.x,o.y,118),(2.2,2.2,1.6))
fx('FX_Hearth_Embers','NS_PH_Embers',(-2020,0,40),(2,4,1.4)); fx('FX_Hearth_Fire','NS_PH_Fire',(-2030,0,18),(1.6,2.4,.7))
# ambience zones stop short of the doorways so two never overlap. surface 0 stone, 1 wood, 2 dirt
z=load(G+'/Core/BP_AmbienceZone').generated_class()
for n,loc,ext,loop,vol,surf,shots,lo,hi,sv in (
    ('Courtyard',(0,0),940,'Amb_Courtyard',.55,2,('Distant_Groan','Creak'),9,22,.55),
    ('Throne',(0,-1600),540,'Amb_Throne',.45,1,(),0,0,0),
    ('Kitchen',(-1600,0),540,'Amb_Kitchen',.55,0,('Creak','Drip','Distant_Groan'),7,18,.5),
    ('Chapel',(1600,0),540,'Amb_Chapel',.6,0,('Distant_Groan','Creak'),8,20,.6),
    ('Cellar',(0,1600),540,'Amb_Cellar',.6,0,('Drip','Drip','Distant_Groan'),4,11,.6)):
    a=put('Ambience_'+n,z,(loc[0],loc[1],0),folder='Atmosphere/Audio')
    for k,v in dict(LoopSound=A(loop),LoopVolume=vol,Surface=surf,OneShots=[A(x) for x in shots],ShotMin=float(lo),ShotMax=float(hi),ShotVolume=sv).items(): a.set_editor_property(k,v)
    # after the variables: setting those re-runs construction, which resets component edits
    b=a.get_component_by_class(unreal.BoxComponent); b.set_editor_property('relative_location',V(0,0,400)); b.set_editor_property('box_extent',V(ext,ext,420)); log('%s ext %s'%(n,a.get_component_by_class(unreal.BoxComponent).get_editor_property('box_extent').to_tuple()))
# Pitch black outside, and the torch does the lighting (user's call after Checkpoint B). Moon, sky, room accents and the hearth fire are
# switched off rather than deleted. Only the throne room braziers stay lit. Set DARK=False to get the moonlit version back.
DARK=True
def lit(a,on):
    for c in a.get_components_by_class(unreal.SceneComponent): c.set_editor_property('visible',on)
    a.set_editor_property('hidden',not on)
for n in ('DirectionalLight','SkyLight','SkyAtmosphere','PL_Accent_Hearth','PL_Accent_Altar','PL_Accent_CellarGrate','PL_Accent_KitchenDoor','FX_Hearth_Embers','FX_Hearth_Fire'): lit(have[n],not DARK)
for n in ('DirectionalLight','SkyLight'): have[n].light_component.set_editor_property('affects_world',not DARK)
# the fog has a faint blue colour of its own that shows as sky; black keeps the fog but only where light hits it
if DARK:
    for k in ('fog_inscattering_luminance','directional_inscattering_luminance','sky_atmosphere_ambient_contribution_color_scale'):
        try: f.component.set_editor_property(k,unreal.LinearColor(0,0,0,1)); log('fog %s black'%k)
        except Exception as e: log('fog %s: %s'%(k,str(e)[:120]))
log('level saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
