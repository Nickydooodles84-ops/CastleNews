# Lit dust sprite: only visible where light falls, so motes show in torchlight and moonlight, never in the dark.
m=new_asset(G+'/Placeholder/M_PH_Dust',unreal.Material,unreal.MaterialFactoryNew()); P=unreal.MaterialProperty
MEL.delete_all_material_expressions(m)
setprops(m,blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT,translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_VOLUMETRIC_NON_DIRECTIONAL,two_sided=True,used_with_niagara_sprites=True)
E=lambda c,x,y,**k:(lambda e:(setprops(e,**k),e)[1])(MEL.create_material_expression(m,getattr(unreal,'MaterialExpression'+c),x,y))
pc=E('ParticleColor',-700,0); uv=E('TextureCoordinate',-900,300); half=E('Constant2Vector',-900,400,r=.5,g=.5); di=E('Distance',-720,320); sc=E('Multiply',-560,320,const_b=2.0); om=E('OneMinus',-420,320); sa=E('Saturate',-300,320); pw=E('Multiply',-180,320)
op=E('ScalarParameter',-420,480,parameter_name='Opacity',default_value=1.0); m1=E('Multiply',-60,360); m2=E('Multiply',60,260)
C=MEL.connect_material_expressions
C(uv,'',di,'A'); C(half,'',di,'B'); C(di,'',sc,'A'); C(sc,'',om,''); C(om,'',sa,''); C(sa,'',pw,'A'); C(sa,'',pw,'B'); C(pw,'',m1,'A'); C(op,'',m1,'B'); C(m1,'',m2,'A'); C(pc,'A',m2,'B')
MEL.connect_material_property(pc,'RGB',P.MP_BASE_COLOR); MEL.connect_material_property(m2,'',P.MP_OPACITY)
MEL.recompile_material(m); log('dust mat saved %s'%EAL.save_loaded_asset(m,False))
