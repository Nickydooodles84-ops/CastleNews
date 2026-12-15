# Night sky: procedural stars and a moon on a sky sphere, and the DirectionalLight back on as dim blue moonlight from where the moon is drawn.
# ARGS: [moon lux] [moon elevation deg] [moon yaw]. Open L_Greybox_Slice first. Re-running p7_level switches the moon off again: run this after it.
LUX=float(ARGS[0]) if ARGS else 0.01; ELEV=float(ARGS[1]) if len(ARGS)>1 else 52.0; YAW=float(ARGS[2]) if len(ARGS)>2 else 160.0
EA=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); V=unreal.Vector; P=unreal.MaterialProperty
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name()=='L_Greybox_Slice'
have={a.get_actor_label():a for a in EA.get_all_level_actors()}
D=G+'/Env'; MP=D+'/M_NightSky'
# Stars sit in a 3D grid of cells; a hashed few cells hold one jittered point, drawn as a soft dot that twinkles. Moon = disc with blotchy maria and a halo.
CODE=r'''
float3 d = normalize(-Dir);
float3 p = d * StarDensity;
float3 c = floor(p);
float h1 = frac(sin(dot(c, float3(12.9898, 78.233, 37.719))) * 43758.5453);
float h2 = frac(sin(dot(c, float3(39.346, 11.135, 83.155))) * 24634.6345);
float h3 = frac(sin(dot(c, float3(73.156, 52.235, 9.151))) * 63415.2357);
float3 o = (float3(h1, h2, h3) - 0.5) * 0.5;
float dist = length(frac(p) - 0.5 - o);
float star = (h1 < StarAmount) ? smoothstep(0.22, 0.0, dist) * (0.25 + 0.75 * h2 * h2) : 0.0;
star *= 0.7 + 0.3 * sin(Time * (1.5 + h3 * 3.0) + h2 * 40.0);
float3 starCol = lerp(float3(0.75, 0.85, 1.0), float3(1.0, 0.92, 0.8), h3);
float3 m = normalize(MoonDir);
float md = dot(d, m);
float ang = acos(clamp(md, -1.0, 1.0));
float rad = radians(MoonSize);
float disc = smoothstep(rad, rad * 0.93, ang);
float3 t1 = normalize(cross(m, float3(0, 0, 1)));
float3 t2 = cross(t1, m);
float2 q = float2(dot(d, t1), dot(d, t2)) / rad;
float maria = 0.5 + 0.5 * sin(q.x * 5.1 + 1.3) * sin(q.y * 4.3 - 0.7) + 0.25 * sin(q.x * 11.0 + q.y * 9.0);
float shade = lerp(1.0, 0.68, saturate(maria - 0.35));
float halo = pow(saturate(md), 3000.0) * 0.25 + pow(saturate(md), 200.0) * 0.03 + pow(saturate(md), 12.0) * 0.03;
float up = saturate(d.z);
float3 sky = lerp(HorizonCol, ZenithCol, sqrt(up));
float above = saturate(d.z * 6.0 + 0.15);
return sky + star * StarBright * above * starCol * (1.0 - disc) + MoonCol * MoonBright * (disc * shade + halo) * above;
'''
SC=dict(StarDensity=170.0,StarAmount=0.07,StarBright=2.0,MoonSize=2.6,MoonBright=0.6)
VC=dict(ZenithCol=(0.0018,0.0028,0.0075),HorizonCol=(0.008,0.011,0.022),MoonCol=(0.85,0.9,1.0))
def moon_dir(): return unreal.MathLibrary.get_forward_vector(unreal.Rotator(roll=0,pitch=ELEV,yaw=YAW))
if not EAL.does_asset_exist(MP):
    m=new_asset(MP,unreal.Material,unreal.MaterialFactoryNew())
else: m=load(MP)
MEL.delete_all_material_expressions(m)
setprops(m,shading_model=unreal.MaterialShadingModel.MSM_UNLIT,two_sided=True,is_sky=True)
cu=MEL.create_material_expression(m,unreal.MaterialExpressionCustom,-400,0)
names=['Dir','Time']+list(SC)+['MoonDir']+list(VC)
ins=[]
for n in names: ci=unreal.CustomInput(); ci.set_editor_property('input_name',n); ins.append(ci)
setprops(cu,code=CODE,output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3,description='NightSky',inputs=ins)
MEL.connect_material_expressions(MEL.create_material_expression(m,unreal.MaterialExpressionCameraVectorWS,-800,-300),'',cu,'Dir')
MEL.connect_material_expressions(MEL.create_material_expression(m,unreal.MaterialExpressionTime,-800,-200),'',cu,'Time')
y=-100
for n,v in SC.items():
    e=MEL.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-800,y); setprops(e,parameter_name=n,default_value=v); MEL.connect_material_expressions(e,'',cu,n); y+=100
md=moon_dir()
for n,v in [('MoonDir',(md.x,md.y,md.z))]+list(VC.items()):
    e=MEL.create_material_expression(m,unreal.MaterialExpressionVectorParameter,-800,y); setprops(e,parameter_name=n,default_value=unreal.LinearColor(v[0],v[1],v[2],1)); MEL.connect_material_expressions(e,'',cu,n); y+=150
MEL.connect_material_property(cu,'',P.MP_EMISSIVE_COLOR)
MEL.recompile_material(m); EAL.save_loaded_asset(m,False); log('material %s'%MP)
# the sphere: 1 km radius, no collision, no shadows, not part of Lumen's scene
s=have.get('SkySphere_Night')
if not s: s=EA.spawn_actor_from_class(unreal.StaticMeshActor,V(0,0,0)); s.set_actor_label('SkySphere_Night'); s.set_folder_path('Atmosphere/Sky')
s.set_actor_location(V(0,0,0),False,True); s.set_actor_scale3d(V(2000,2000,2000))
c=s.static_mesh_component; c.set_static_mesh(load('/Engine/BasicShapes/Sphere')); c.set_material(0,m)
# the profile, not set_collision_enabled: that one is not saved with the level, and a BlockAll sphere pushes the hero onto the roof
c.set_collision_profile_name("NoCollision"); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); s.set_actor_enable_collision(False)
log("sphere collision %s %s"%(c.get_collision_profile_name(),c.get_collision_enabled()))
setprops(c,cast_shadow=False,affect_distance_field_lighting=False,affect_dynamic_indirect_lighting=False,can_ever_affect_navigation=False)
for k in ('visible_in_ray_tracing','visible_in_reflection_captures'):
    try: c.set_editor_property(k,False)
    except Exception as e: log('sphere %s: %s'%(k,str(e)[:80]))
# moon: light travels opposite to where the moon is drawn
d=have['DirectionalLight']; d.set_actor_rotation(unreal.Rotator(roll=0,pitch=-ELEV,yaw=YAW+180),True)
for x in d.get_components_by_class(unreal.SceneComponent): x.set_editor_property('visible',True)
d.set_editor_property('hidden',False); lc=d.light_component
setprops(lc,affects_world=True,intensity=LUX,light_color=unreal.Color(r=150,g=175,b=255,a=255),volumetric_scattering_intensity=0.6,cast_shadows=True)
for k,v in (('atmosphere_sun_light',False),('use_temperature',False)):
    try: lc.set_editor_property(k,v)
    except Exception as e: log('moon %s: %s'%(k,str(e)[:80]))
log('moon %.2f lux, elevation %.0f, yaw %.0f; sky shows the moon at %s'%(LUX,ELEV,YAW,[round(v,3) for v in md.to_tuple()]))
log('saved %s'%unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
